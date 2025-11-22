#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.config.unified_loader

统一配置加载器，自动识别单请求和链式请求。
"""

import hashlib
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union

from models.configs import ChainConfig, ChainStepConfig, RequestConfig

logger = logging.getLogger(__name__)


class UnifiedConfigLoader:
    """统一配置加载器，根据 JSON 中是否有 steps 字段自动识别类型"""

    def __init__(self, config_folder: str = "requests"):
        self.config_folder = Path(config_folder)
        self.config_folder.mkdir(parents=True, exist_ok=True)
        
        # 分别存储两种类型的配置
        self.request_configs: Dict[str, RequestConfig] = {}
        self.chain_configs: Dict[str, ChainConfig] = {}
        self.file_hashes: Dict[str, str] = {}

    def load_config(self, file_path: Path) -> Optional[Union[RequestConfig, ChainConfig]]:
        """
        加载单个 JSON 配置文件，自动识别类型
        
        Returns:
            RequestConfig 或 ChainConfig，识别失败返回 None
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if "name" not in data:
                logger.error(f"配置文件 {file_path.name} 缺少必需字段 (name)")
                return None

            # 根据是否有 steps 字段判断类型
            if "steps" in data and isinstance(data["steps"], list):
                # 链式请求
                return self._load_chain_config(file_path, data)
            else:
                # 单请求
                return self._load_request_config(file_path, data)

        except json.JSONDecodeError as e:
            logger.error(f"✗ JSON解析错误 {file_path.name}: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ 加载配置失败 {file_path.name}: {e}")
            return None

    def _load_request_config(self, file_path: Path, data: dict) -> Optional[RequestConfig]:
        """加载单请求配置"""
        try:
            if "url" not in data:
                logger.error(f"单请求配置 {file_path.name} 缺少必需字段 (url)")
                return None

            # 处理 auth 字段
            if "auth" in data and data["auth"]:
                if isinstance(data["auth"], list) and len(data["auth"]) == 2:
                    data["auth"] = tuple(data["auth"])

            config = RequestConfig(**data)
            logger.info(f"✓ 加载单请求配置: {config.name} ({file_path.name})")
            return config

        except Exception as e:
            logger.error(f"✗ 加载单请求配置失败 {file_path.name}: {e}")
            return None

    def _load_chain_config(self, file_path: Path, data: dict) -> Optional[ChainConfig]:
        """加载链式请求配置"""
        try:
            # 解析步骤
            steps: List[ChainStepConfig] = []
            for step_data in data.get("steps", []):
                if "name" not in step_data or "request" not in step_data:
                    logger.error(f"步骤缺少必需字段 (name/request)")
                    continue

                # 处理请求配置中的 auth 字段
                request_data = step_data["request"]
                if "auth" in request_data and request_data["auth"]:
                    if isinstance(request_data["auth"], list) and len(request_data["auth"]) == 2:
                        request_data["auth"] = tuple(request_data["auth"])

                request_config = RequestConfig(**request_data)
                step_config = ChainStepConfig(
                    name=step_data["name"],
                    request=request_config,
                    extract=step_data.get("extract", {}),
                    enabled=step_data.get("enabled", True),
                )
                steps.append(step_config)

            chain_config = ChainConfig(
                name=data["name"],
                steps=steps,
                enabled=data.get("enabled", True),
                continue_on_failure=data.get("continue_on_failure", False),
                description=data.get("description"),
            )

            logger.info(f"✓ 加载链式请求配置: {chain_config.name} ({len(steps)} 步骤, {file_path.name})")
            return chain_config

        except Exception as e:
            logger.error(f"✗ 加载链式请求配置失败 {file_path.name}: {e}")
            return None

    def scan_configs(self) -> Dict[str, int]:
        """
        扫描配置文件夹，增量加载配置
        
        Returns:
            统计信息字典
        """
        new_request_count = 0
        new_chain_count = 0
        updated_request_count = 0
        updated_chain_count = 0

        json_files = list(self.config_folder.glob("*.json"))

        if not json_files:
            logger.warning(f"未找到JSON配置文件: {self.config_folder}")
            return {"new_requests": 0, "new_chains": 0, "updated_requests": 0, "updated_chains": 0}

        current_files = set()
        for file_path in json_files:
            current_files.add(file_path.name)

            try:
                file_hash = self._calculate_file_hash(file_path)
            except Exception as e:
                logger.error(f"读取文件失败 {file_path.name}: {e}")
                continue

            # 检查是否是新文件或已修改
            is_new = file_path.name not in self.file_hashes
            is_modified = not is_new and self.file_hashes[file_path.name] != file_hash

            if is_new or is_modified:
                config = self.load_config(file_path)
                if config:
                    if isinstance(config, RequestConfig):
                        self.request_configs[config.name] = config
                        if is_new:
                            new_request_count += 1
                        else:
                            updated_request_count += 1
                            logger.info(f"↻ 单请求配置已更新: {config.name}")
                    elif isinstance(config, ChainConfig):
                        self.chain_configs[config.name] = config
                        if is_new:
                            new_chain_count += 1
                        else:
                            updated_chain_count += 1
                            logger.info(f"↻ 链式请求配置已更新: {config.name}")
                    
                    self.file_hashes[file_path.name] = file_hash

        # 移除已删除的文件对应的配置
        removed_files = set(self.file_hashes.keys()) - current_files
        for file_name in removed_files:
            # 从两个字典中查找并删除
            for name in list(self.request_configs.keys()):
                if file_name.replace(".json", "") in name:
                    del self.request_configs[name]
                    logger.info(f"✗ 单请求配置已移除: {name}")
                    
            for name in list(self.chain_configs.keys()):
                if file_name.replace(".json", "") in name:
                    del self.chain_configs[name]
                    logger.info(f"✗ 链式请求配置已移除: {name}")

            del self.file_hashes[file_name]

        if new_request_count > 0 or new_chain_count > 0 or updated_request_count > 0 or updated_chain_count > 0:
            logger.info(
                f"配置扫描完成: "
                f"新增单请求 {new_request_count}, 新增链式 {new_chain_count}, "
                f"更新单请求 {updated_request_count}, 更新链式 {updated_chain_count}, "
                f"总计: 单请求 {len(self.request_configs)}, 链式 {len(self.chain_configs)}"
            )

        return {
            "new_requests": new_request_count,
            "new_chains": new_chain_count,
            "updated_requests": updated_request_count,
            "updated_chains": updated_chain_count,
        }

    @staticmethod
    def _calculate_file_hash(file_path: Path) -> str:
        """计算文件哈希值"""
        with open(file_path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
