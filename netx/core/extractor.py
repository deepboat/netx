#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.core.extractor

从 JSON 响应中提取字段的工具，支持 JSONPath 表达式。
"""

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class JSONPathExtractor:
    """JSONPath 提取器，支持简单路径与嵌套取值"""

    @staticmethod
    def extract(data: Any, path: str) -> Optional[Any]:
        """
        从 JSON 数据中提取指定路径的值
        
        Args:
            data: JSON 数据（字典或列表）
            path: 提取路径，支持点号分隔（如 "data.user.id"）和数组索引（如 "items[0].name"）
        
        Returns:
            提取到的值，如果路径不存在则返回 None
        
        Examples:
            >>> data = {"data": {"user": {"id": 123, "name": "Alice"}}}
            >>> JSONPathExtractor.extract(data, "data.user.id")
            123
            >>> data = {"items": [{"name": "A"}, {"name": "B"}]}
            >>> JSONPathExtractor.extract(data, "items[0].name")
            'A'
        """
        if not isinstance(data, (dict, list)):
            logger.warning(f"数据类型不支持提取: {type(data)}")
            return None

        try:
            # 简单实现：支持点号分隔和数组索引
            current = data
            parts = path.replace("[", ".").replace("]", "").split(".")
            
            for part in parts:
                if not part:
                    continue
                    
                if isinstance(current, dict):
                    current = current.get(part)
                elif isinstance(current, list):
                    try:
                        index = int(part)
                        current = current[index] if 0 <= index < len(current) else None
                    except (ValueError, IndexError):
                        logger.warning(f"无效的数组索引: {part}")
                        return None
                else:
                    logger.warning(f"无法继续提取路径: {part}")
                    return None
                
                if current is None:
                    return None
            
            return current
            
        except Exception as e:
            logger.error(f"提取路径 '{path}' 时出错: {e}")
            return None

    @staticmethod
    def extract_multiple(data: Any, paths: Dict[str, str]) -> Dict[str, Any]:
        """
        批量提取多个路径的值
        
        Args:
            data: JSON 数据
            paths: 变量名到路径的映射，如 {"user_id": "data.user.id", "token": "data.token"}
        
        Returns:
            变量名到提取值的映射
        """
        result = {}
        for var_name, path in paths.items():
            value = JSONPathExtractor.extract(data, path)
            if value is not None:
                result[var_name] = value
                logger.debug(f"提取变量 '{var_name}' = {value}")
            else:
                logger.warning(f"未能提取变量 '{var_name}'，路径: {path}")
        return result
