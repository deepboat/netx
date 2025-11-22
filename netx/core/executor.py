#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.core.executor

请求执行器与链式执行器，负责实际的 HTTP 请求与依赖链编排。
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional

import aiohttp

from models.configs import ChainConfig, ChainStepConfig, RequestConfig
from models.results import ChainResult, RequestResult, StepResult

from .extractor import JSONPathExtractor

logger = logging.getLogger(__name__)


class RequestExecutor:
    """单个请求执行器，负责发送 HTTP 请求并处理重试"""

    def __init__(self, session: aiohttp.ClientSession):
        self.session = session

    async def execute(self, config: RequestConfig, context: Optional[Dict[str, Any]] = None) -> RequestResult:
        """
        执行单个请求
        
        Args:
            config: 请求配置
            context: 上下文变量，用于模板替换（如将 {user_id} 替换为实际值）
        
        Returns:
            请求结果
        """
        req_logger = logging.getLogger(f"Request-{config.name}")
        start_time = time.time()
        retry_count = 0

        req_logger.info(f"🚀 开始请求: {config.method} {config.url}")

        # 应用上下文变量替换
        url = self._apply_context(config.url, context)
        headers = self._apply_context_dict(config.headers, context)
        params = self._apply_context_dict(config.params, context)
        json_data = self._apply_context_dict(config.json_data, context)
        data = self._apply_context_dict(config.data, context)

        for attempt in range(config.max_retries + 1):
            try:
                request_kwargs = {
                    "method": config.method,
                    "url": url,
                    "headers": headers,
                    "params": params,
                    "timeout": aiohttp.ClientTimeout(total=config.timeout),
                    "ssl": config.verify_ssl,
                    "allow_redirects": config.allow_redirects,
                }

                if config.auth:
                    request_kwargs["auth"] = aiohttp.BasicAuth(config.auth[0], config.auth[1])

                if config.cookies:
                    request_kwargs["cookies"] = config.cookies

                if json_data:
                    request_kwargs["json"] = json_data
                elif data:
                    request_kwargs["data"] = data

                async with self.session.request(**request_kwargs) as response:
                    response_time = time.time() - start_time

                    try:
                        response_data = await response.json()
                    except Exception:
                        response_data = await response.text()

                    response_headers = dict(response.headers)
                    response_cookies = {cookie.key: cookie.value for cookie in response.cookies.values()}

                    if response.status < 400:
                        req_logger.info(
                            f"✓ 请求成功 | 状态码: {response.status} | "
                            f"耗时: {response_time:.2f}s | 重试: {retry_count}次"
                        )
                        return RequestResult(
                            config_name=config.name,
                            success=True,
                            status_code=response.status,
                            data=response_data,
                            headers=response_headers,
                            cookies=response_cookies,
                            response_time=response_time,
                            url=str(response.url),
                            retry_count=retry_count,
                        )
                    else:
                        if attempt < config.max_retries:
                            retry_count += 1
                            req_logger.warning(
                                f"⚠ HTTP错误 {response.status} | "
                                f"第 {attempt + 1}/{config.max_retries} 次重试 | "
                                f"{config.retry_delay}秒后重试..."
                            )
                            await asyncio.sleep(config.retry_delay)
                            continue
                        else:
                            req_logger.error(
                                f"✗ 请求失败 | 状态码: {response.status} | "
                                f"耗时: {response_time:.2f}s | 重试: {retry_count}次"
                            )
                            return RequestResult(
                                config_name=config.name,
                                success=False,
                                status_code=response.status,
                                error=f"HTTP {response.status}: {response_data}",
                                response_time=response_time,
                                url=str(response.url),
                                retry_count=retry_count,
                            )

            except asyncio.TimeoutError:
                if attempt < config.max_retries:
                    retry_count += 1
                    req_logger.warning(
                        f"⏱ 请求超时 (>{config.timeout}s) | "
                        f"第 {attempt + 1}/{config.max_retries} 次重试 | "
                        f"{config.retry_delay}秒后重试..."
                    )
                    await asyncio.sleep(config.retry_delay)
                    continue
                else:
                    response_time = time.time() - start_time
                    req_logger.error(f"✗ 请求超时 | 超过 {config.timeout}s | 耗时: {response_time:.2f}s | 重试: {retry_count}次")
                    return RequestResult(
                        config_name=config.name,
                        success=False,
                        error=f"请求超时 (>{config.timeout}s)",
                        response_time=response_time,
                        retry_count=retry_count,
                    )

            except Exception as e:
                if attempt < config.max_retries:
                    retry_count += 1
                    req_logger.warning(
                        f"⚠ 请求异常: {str(e)[:100]} | "
                        f"第 {attempt + 1}/{config.max_retries} 次重试 | "
                        f"{config.retry_delay}秒后重试..."
                    )
                    await asyncio.sleep(config.retry_delay)
                    continue
                else:
                    response_time = time.time() - start_time
                    req_logger.error(f"✗ 请求异常: {str(e)[:200]} | 耗时: {response_time:.2f}s | 重试: {retry_count}次")
                    return RequestResult(
                        config_name=config.name,
                        success=False,
                        error=str(e),
                        response_time=response_time,
                        retry_count=retry_count,
                    )

        return RequestResult(
            config_name=config.name,
            success=False,
            error="重试次数已达上限",
            retry_count=retry_count,
        )

    @staticmethod
    def _apply_context(value: Optional[str], context: Optional[Dict[str, Any]]) -> Optional[str]:
        """将上下文变量应用到字符串中"""
        if not value or not context:
            return value
        try:
            return value.format(**context)
        except (KeyError, ValueError) as e:
            logger.warning(f"应用上下文变量失败: {e}")
            return value

    @staticmethod
    def _apply_context_dict(data: Optional[Dict], context: Optional[Dict[str, Any]]) -> Optional[Dict]:
        """递归应用上下文变量到字典"""
        if not data or not context:
            return data
        try:
            result = {}
            for key, value in data.items():
                if isinstance(value, str):
                    result[key] = RequestExecutor._apply_context(value, context)
                elif isinstance(value, dict):
                    result[key] = RequestExecutor._apply_context_dict(value, context)
                elif isinstance(value, list):
                    result[key] = [
                        RequestExecutor._apply_context(v, context) if isinstance(v, str) else v for v in value
                    ]
                else:
                    result[key] = value
            return result
        except Exception as e:
            logger.warning(f"应用上下文变量到字典失败: {e}")
            return data


class ChainExecutor:
    """链式请求执行器，按顺序执行多个有依赖关系的请求"""

    def __init__(self, session: aiohttp.ClientSession):
        self.session = session
        self.request_executor = RequestExecutor(session)
        self.extractor = JSONPathExtractor()

    async def execute(self, chain_config: ChainConfig) -> ChainResult:
        """
        执行链式请求
        
        Args:
            chain_config: 链配置
        
        Returns:
            链执行结果
        """
        chain_logger = logging.getLogger(f"Chain-{chain_config.name}")
        chain_logger.info(f"🔗 开始执行链: {chain_config.name}")

        start_time = time.time()
        context: Dict[str, Any] = {}
        step_results: List[StepResult] = []
        chain_success = True
        chain_error: Optional[str] = None

        for i, step_config in enumerate(chain_config.steps, 1):
            if not step_config.enabled:
                chain_logger.info(f"⏭ 跳过步骤 {i}/{len(chain_config.steps)}: {step_config.name} (已禁用)")
                step_results.append(
                    StepResult(
                        step_name=step_config.name,
                        request_result=RequestResult(
                            config_name=step_config.name, success=False, error="步骤已禁用"
                        ),
                        skipped=True,
                        skip_reason="步骤已禁用",
                    )
                )
                continue

            chain_logger.info(f"▶ 执行步骤 {i}/{len(chain_config.steps)}: {step_config.name}")

            # 执行请求
            request_result = await self.request_executor.execute(step_config.request, context)

            # 提取变量
            extracted_vars = {}
            if request_result.success and step_config.extract:
                if isinstance(request_result.data, dict):
                    extracted_vars = self.extractor.extract_multiple(request_result.data, step_config.extract)
                    context.update(extracted_vars)
                    chain_logger.info(f"📦 提取变量: {list(extracted_vars.keys())}")
                else:
                    chain_logger.warning(f"⚠ 响应数据不是字典，无法提取变量")

            step_results.append(
                StepResult(
                    step_name=step_config.name, request_result=request_result, extracted_vars=extracted_vars
                )
            )

            # 处理失败
            if not request_result.success:
                chain_logger.error(f"✗ 步骤失败: {step_config.name}")
                if not chain_config.continue_on_failure:
                    chain_success = False
                    chain_error = f"步骤 '{step_config.name}' 失败: {request_result.error}"
                    chain_logger.error(f"🛑 链中断: {chain_error}")
                    break
                else:
                    chain_logger.warning(f"⚠ 步骤失败但继续执行")

        total_time = time.time() - start_time

        if chain_success and not chain_error:
            chain_logger.info(f"✓ 链执行成功 | 总耗时: {total_time:.2f}s")
        else:
            chain_logger.error(f"✗ 链执行失败 | 总耗时: {total_time:.2f}s")

        return ChainResult(
            chain_name=chain_config.name,
            success=chain_success and chain_error is None,
            steps=step_results,
            total_time=total_time,
            error=chain_error,
        )
