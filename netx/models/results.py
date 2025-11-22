#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.models.results

定义请求结果与链式执行结果的数据模型。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class RequestResult:
    """单个请求的执行结果"""

    config_name: str
    success: bool
    status_code: Optional[int] = None
    data: Optional[Any] = None
    error: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    cookies: Optional[Dict[str, str]] = None
    response_time: float = 0.0
    url: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    retry_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典，对大数据进行摘要处理"""
        result = asdict(self)
        if self.data and isinstance(self.data, (str, bytes)):
            if len(str(self.data)) > 1000:
                result["data"] = f"<数据过大，长度: {len(str(self.data))}>"
        return result


@dataclass
class StepResult:
    """链式请求中单个步骤的执行结果"""

    step_name: str
    request_result: RequestResult
    extracted_vars: Dict[str, Any] = field(default_factory=dict)
    skipped: bool = False
    skip_reason: Optional[str] = None


@dataclass
class ChainResult:
    """链式请求的完整执行结果"""

    chain_name: str
    success: bool
    steps: List[StepResult] = field(default_factory=list)
    total_time: float = 0.0
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "chain_name": self.chain_name,
            "success": self.success,
            "steps": [
                {
                    "step_name": s.step_name,
                    "success": s.request_result.success,
                    "status_code": s.request_result.status_code,
                    "extracted_vars": s.extracted_vars,
                    "skipped": s.skipped,
                    "skip_reason": s.skip_reason,
                    "response_time": s.request_result.response_time,
                }
                for s in self.steps
            ],
            "total_time": self.total_time,
            "error": self.error,
            "timestamp": self.timestamp,
        }
