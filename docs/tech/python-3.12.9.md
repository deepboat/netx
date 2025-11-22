# Python 3.12.9 技术备忘

- **实际安装版本**：Python 3.12.9（`python --version`）
- **发布日期参考**：2024 Q4（根据官方发行节奏）

## 版本特性概述
1. CPython 3.12 系列带来更快的解释器启动速度与持续优化的低层字节码执行。
2. 更细粒度的 GIL 调度改善了异步 I/O 与多线程下的响应性。
3. 标准库在 `asyncio`, `typing`, `pathlib` 等模块上补齐了许多长期缺失的便捷 API。

## 已知问题
1. 第三方 C 扩展若未针对 3.12 ABI 重新编译，可能出现导入失败，需要确保依赖包已更新。
2. Windows 平台上若混用旧版 `pip`，可能遇到 `LoadLibrary` 失败，需配套使用 pip 24+。
3. Python 3.12 对已弃用语法（如 `distutils`）更为严格，旧项目需要替换为 `setuptools` / `packaging`。

## 最佳实践
1. 默认开启 `PYTHONUTF8=1` 或在 `io` 打开文件时显式声明编码，以避免跨平台编码差异。
2. 使用 `venv`/`pipx` 隔离依赖，避免全局环境污染，并在 `requirements.txt` 中锁定次版本。
3. 异步代码配合 `asyncio.Runner` 或 `asyncio.TaskGroup`，以发挥 3.12 新增语法优势并减少泄露。

## API 变化
1. `typing` 中 `TypeAliasType`、`Never`、`Required/NotRequired` 已稳定，可用于精确描述 JSON schema。
2. `asyncio` 新增 `timeout()` 上下文管理器，替代旧的 `wait_for` 模式，异常语义更清晰。
3. 多数旧式 `distutils` 接口彻底移除，所有构建脚本应切换至 `setuptools` 或 `pyproject.toml`。

## 性能与调试建议
1. 结合 `python -X perf` 或 `PYTHONPERFSUPPORT=1` 获取更细的性能指标，配合 `cProfile` 分析瓶颈。
2. 若需进一步提速，可启用 `PYTHONOPTIMIZE=1` 并使用 `__slots__` 的数据模型以减少内存开销。
3. Windows 下建议将 `PYTHONPATH` 指向 ASCII 路径，避免非 ASCII 目录导致的编码回退。
