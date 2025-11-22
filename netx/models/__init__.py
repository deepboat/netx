#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.models

数据模型层，定义请求配置、结果、链式请求等核心数据结构。
"""

from .configs import ChainConfig, ChainStepConfig, RequestConfig
from .results import ChainResult, RequestResult, StepResult

__all__ = [
    "RequestConfig",
    "ChainStepConfig",
    "ChainConfig",
    "RequestResult",
    "StepResult",
    "ChainResult",
]
