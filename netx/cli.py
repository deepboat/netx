#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""netx.cli

命令行入口，提供简单的运行模式。
"""

import asyncio
import logging
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from manager import NetxManager

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - [%(name)s] %(message)s")
logger = logging.getLogger(__name__)


async def main():
    """主函数"""
    manager = NetxManager(
        config_folder="requests",
        result_folder="results",
        auto_cleanup=True,
        cleanup_days=7,
    )

    try:
        results = await manager.execute_all()

        # 打印摘要
        print("\n" + "=" * 80)
        print("📊 执行摘要")
        print("=" * 80)
        print(f"单请求: {len(results['requests'])} 个")
        print(f"链式请求: {len(results['chains'])} 个")
        print("=" * 80)

    finally:
        await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
