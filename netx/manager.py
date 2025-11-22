#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.manager

统一的请求管理器，整合单请求与链式请求的执行。
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import aiohttp

from config.unified_loader import UnifiedConfigLoader
from core.executor import ChainExecutor, RequestExecutor
from models.results import ChainResult, RequestResult

logger = logging.getLogger(__name__)


class NetxManager:
    """Netx 统一管理器，支持单请求与链式请求"""

    def __init__(
        self,
        config_folder: str = "requests",
        result_folder: str = "results",
        auto_cleanup: bool = True,
        cleanup_days: int = 7,
    ):
        """
        初始化管理器
        
        Args:
            config_folder: 配置文件夹（统一存放单请求和链式请求）
            result_folder: 结果保存文件夹
            auto_cleanup: 是否自动清理旧结果
            cleanup_days: 清理多少天前的结果
        """
        self.config_loader = UnifiedConfigLoader(config_folder)
        self.result_folder = Path(result_folder)
        self.result_folder.mkdir(parents=True, exist_ok=True)

        self.auto_cleanup = auto_cleanup
        self.cleanup_days = cleanup_days

        self.session: Optional[aiohttp.ClientSession] = None
        self.request_executor: Optional[RequestExecutor] = None
        self.chain_executor: Optional[ChainExecutor] = None

        logger.info("Netx 管理器初始化完成")
        logger.info(f"配置目录: {self.config_loader.config_folder.absolute()}")
        logger.info(f"结果保存目录: {self.result_folder.absolute()}")

    async def _ensure_session(self):
        """确保 session 已创建"""
        if self.session is None:
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=30)
            self.session = aiohttp.ClientSession(connector=connector)
            self.request_executor = RequestExecutor(self.session)
            self.chain_executor = ChainExecutor(self.session)

    async def execute_requests(self) -> List[RequestResult]:
        """执行所有启用的单请求"""
        await self._ensure_session()

        enabled_configs = [c for c in self.config_loader.request_configs.values() if c.enabled]

        if not enabled_configs:
            logger.warning("没有启用的单请求配置")
            return []

        logger.info("=" * 80)
        logger.info(f"📋 准备执行 {len(enabled_configs)} 个单请求")
        logger.info("=" * 80)

        tasks = [self.request_executor.execute(config) for config in enabled_configs]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                config = enabled_configs[i]
                logger.error(f"✗ [{config.name}] 任务异常: {str(result)}")
                processed_results.append(
                    RequestResult(config_name=config.name, success=False, error=f"任务异常: {str(result)}")
                )
            else:
                processed_results.append(result)

        success_count = sum(1 for r in processed_results if r.success)
        logger.info("=" * 80)
        logger.info(f"✓ 成功: {success_count} | ✗ 失败: {len(processed_results) - success_count}")
        logger.info("=" * 80)

        self._save_request_results(processed_results)
        return processed_results

    async def execute_chains(self) -> List[ChainResult]:
        """执行所有启用的链式请求"""
        await self._ensure_session()

        enabled_configs = [c for c in self.config_loader.chain_configs.values() if c.enabled]

        if not enabled_configs:
            logger.warning("没有启用的链式请求配置")
            return []

        logger.info("=" * 80)
        logger.info(f"🔗 准备执行 {len(enabled_configs)} 个链式请求")
        logger.info("=" * 80)

        results = []
        for config in enabled_configs:
            result = await self.chain_executor.execute(config)
            results.append(result)

        success_count = sum(1 for r in results if r.success)
        logger.info("=" * 80)
        logger.info(f"✓ 成功: {success_count} | ✗ 失败: {len(results) - success_count}")
        logger.info("=" * 80)

        self._save_chain_results(results)
        return results

    async def execute_all(self) -> Dict[str, List]:
        """执行所有配置（单请求 + 链式请求）"""
        logger.info("🚀 开始执行所有配置")

        # 扫描配置
        self.config_loader.scan_configs()

        # 执行
        request_results = await self.execute_requests()
        chain_results = await self.execute_chains()

        # 自动清理
        if self.auto_cleanup:
            self.cleanup_old_results()

        return {"requests": request_results, "chains": chain_results}

    def _save_request_results(self, results: List[RequestResult]):
        """保存单请求结果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = self.result_folder / f"requests_{timestamp}.json"

        try:
            results_data = [result.to_dict() for result in results]
            with open(result_file, "w", encoding="utf-8") as f:
                json.dump(results_data, f, ensure_ascii=False, indent=2)
            logger.info(f"💾 单请求结果已保存: {result_file.name}")
        except Exception as e:
            logger.error(f"✗ 保存单请求结果失败: {e}")

    def _save_chain_results(self, results: List[ChainResult]):
        """保存链式请求结果"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = self.result_folder / f"chains_{timestamp}.json"

        try:
            results_data = [result.to_dict() for result in results]
            with open(result_file, "w", encoding="utf-8") as f:
                json.dump(results_data, f, ensure_ascii=False, indent=2)
            logger.info(f"💾 链式请求结果已保存: {result_file.name}")
        except Exception as e:
            logger.error(f"✗ 保存链式请求结果失败: {e}")

    def cleanup_old_results(self, days: int = None) -> int:
        """清理旧结果文件"""
        if days is None:
            days = self.cleanup_days

        cutoff_time = datetime.now() - timedelta(days=days)
        deleted_count = 0

        logger.info(f"🧹 开始清理 {days} 天前的结果文件")

        try:
            for file_path in self.result_folder.iterdir():
                if not file_path.is_file():
                    continue

                file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)

                if file_mtime < cutoff_time:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception as e:
                        logger.error(f"✗ 删除文件失败 {file_path.name}: {e}")

            if deleted_count > 0:
                logger.info(f"✓ 清理完成: 删除 {deleted_count} 个文件")
            else:
                logger.info("✓ 清理完成: 没有需要删除的文件")

        except Exception as e:
            logger.error(f"✗ 清理过程出错: {e}")

        return deleted_count

    async def close(self):
        """关闭管理器"""
        if self.session:
            await self.session.close()
            logger.info("🔌 Session已关闭")
