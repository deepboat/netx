#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.models.configs

定义 netx 工具使用的请求与链路配置模型。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class RequestConfig:
    """单个 HTTP 请求配置"""

    name: str
    url: str
    method: str = "GET"
    enabled: bool = True
    headers: Optional[Dict[str, Any]] = None
    params: Optional[Dict[str, Any]] = None
    json_data: Optional[Dict[str, Any]] = None
    data: Optional[Dict[str, Any]] = None
    cookies: Optional[Dict[str, Any]] = None
    auth: Optional[Tuple[str, str]] = None
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    verify_ssl: bool = True
    allow_redirects: bool = True

    def __post_init__(self) -> None:
        if self.headers is None:
            self.headers = {}
        if self.params is None:
            self.params = {}


@dataclass
class ChainStepConfig:
    """链式请求中的单个步骤配置
    
    Attributes:
        name: 步骤名称
        request: 该步骤的请求配置
        extract: 从响应中提取的字段映射，格式为 {"变量名": "JSONPath表达式"}
        enabled: 是否启用该步骤
    """

    name: str
    request: RequestConfig
    extract: Dict[str, str] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class ChainConfig:
    """复杂 JSON 请求链配置
    
    Attributes:
        name: 链名称
        steps: 步骤列表，按顺序执行
        enabled: 是否启用该链
        continue_on_failure: 某步骤失败时是否继续执行后续步骤
        description: 链的描述信息
    """

    name: str
    steps: List[ChainStepConfig] = field(default_factory=list)
    enabled: bool = True
    continue_on_failure: bool = False
    description: Optional[str] = None
