# 项目上下文快速索引

## 项目概述
**netx** - Python 异步 HTTP 请求管理工具，支持单请求与复杂链式请求（前置依赖）。

## 技术栈
- **Python**: 3.12.9
- **pip**: 24.3.1
- **核心依赖**: aiohttp >= 3.9.0
- **其他环境**: Flutter 3.35.7, Dart 3.9.2, Node.js 20.12.0, npm 10.5.0, Java 22.0.2

## 项目结构
```
chapter02/
├── netx/                    # netx 工具主目录
│   ├── models/              # 数据模型层
│   │   ├── configs.py       # 请求与链配置模型
│   │   └── results.py       # 结果模型
│   ├── core/                # 核心执行层
│   │   ├── executor.py      # 请求与链执行器
│   │   └── extractor.py     # JSONPath 提取器
│   ├── config/              # 配置加载层
│   │   └── unified_loader.py # 统一配置加载器
│   ├── manager.py           # 统一管理器
│   ├── cli.py               # 命令行入口
│   ├── requests/            # 配置目录（单请求+链式请求）
│   └── results/             # 结果保存目录
├── docs/tech/               # 技术文档
│   └── python-3.12.9.md     # Python 版本技术备忘
├── requirements.txt         # Python 依赖
└── _CONTEXT.md              # 本文件
```

## 最近完成的任务
1. ✅ 重建 Git 仓库（清除历史）
2. ✅ 创建项目目录结构（models/core/config）
3. ✅ 实现数据模型层（RequestConfig, ChainConfig, RequestResult, ChainResult）
4. ✅ 实现核心执行层（RequestExecutor, ChainExecutor, JSONPathExtractor）
5. ✅ 实现配置加载层（RequestConfigLoader, ChainConfigLoader）
6. ✅ 实现统一管理器（NetxManager）
7. ✅ 创建命令行入口（cli.py）
8. ✅ 添加示例链式请求配置
9. ✅ 生成 Python 3.12.9 技术文档
10. ✅ 修复模块导入问题（改为相对导入）
11. ✅ 清理旧文件（run_manager.py, web_manager.py, xxx.py）
12. ✅ 添加测试配置（example_get.json, test_chain.json）
13. ✅ 运行测试验证功能（单请求 + 链式请求均成功）
14. ✅ 实现统一配置加载器（UnifiedConfigLoader）
15. ✅ 合并配置目录（单请求和链式请求统一到 requests/ 目录）
16. ✅ 自动识别配置类型（根据 steps 字段判断）
17. ✅ 删除 chains/ 目录，简化项目结构
18. ✅ 清理重复代码（删除旧的 loader.py，只保留 unified_loader.py）

## 当前进行中的任务
- 无

## 核心功能
1. **统一配置管理**: 单请求和链式请求统一存放在 `requests/` 目录
2. **自动类型识别**: 根据 JSON 中是否有 `steps` 字段自动识别配置类型
3. **单请求执行**: 并发执行多个独立的 HTTP 请求
4. **链式请求执行**: 按顺序执行有依赖关系的请求
5. **变量提取与传递**: 使用 JSONPath 从响应中提取字段，作为后续请求的参数
6. **自动重试**: 支持请求失败自动重试
7. **结果保存**: 自动保存执行结果到 `results/` 目录
8. **自动清理**: 定期清理旧结果文件

## 重要文件位置
- 技术文档: `docs/tech/python-3.12.9.md`
- 依赖文件: `requirements.txt`
- 主入口: `netx/cli.py`
- 统一管理器: `netx/manager.py`
- 统一配置加载器: `netx/config/unified_loader.py`

## 待办事项
- [ ] 更新 README.md 文档（反映统一配置目录）
- [ ] 添加更多示例配置
- [ ] 编写单元测试
- [ ] 优化错误处理
- [ ] 添加日志级别配置

## 关键决策记录
1. **架构拆分**: 将原 `web_manager.py` 拆分为 models/core/config 三层，提高可维护性
2. **链式请求**: 新增 ChainConfig 支持复杂依赖请求，通过 JSONPath 提取变量并传递
3. **统一管理**: NetxManager 整合单请求与链式请求，提供统一接口
4. **版本锁定**: 使用 Python 3.12.9 实际安装版本，确保文档与环境一致
5. **统一配置**: 合并单请求和链式请求到同一目录，根据 `steps` 字段自动识别类型，简化项目结构
