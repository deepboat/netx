# Netx - Python 异步 HTTP 请求管理工具

[![Python](https://img.shields.io/badge/Python-3.12.9-blue.svg)](https://www.python.org/)
[![aiohttp](https://img.shields.io/badge/aiohttp-3.9+-green.svg)](https://docs.aiohttp.org/)

Netx 是一个强大的 Python 异步 HTTP 请求管理工具，支持单请求并发执行和复杂链式请求（前置依赖）。

## ✨ 核心特性

- 🚀 **并发执行**: 使用 aiohttp 实现高性能异步请求
- 🔗 **链式请求**: 支持复杂的依赖请求链，自动提取变量并传递
- 📦 **变量提取**: 使用 JSONPath 从响应中提取字段
- 🔄 **自动重试**: 请求失败时自动重试，可配置重试次数和延迟
- 💾 **结果保存**: 自动保存执行结果到 JSON 文件
- 🧹 **自动清理**: 定期清理旧结果文件
- 📝 **配置驱动**: 通过 JSON 文件配置请求，无需编写代码

## 📦 安装

### 环境要求
- Python 3.12.9+
- pip 24.3.1+

### 安装依赖
```bash
pip install -r requirements.txt
```

## 🚀 快速开始

### 1. 单请求配置

在 `netx/requests/` 目录下创建 JSON 配置文件，例如 `api_example.json`:

```json
{
  "name": "api_example",
  "url": "https://api.example.com/data",
  "method": "GET",
  "enabled": true,
  "headers": {
    "User-Agent": "Netx/1.0"
  },
  "timeout": 10,
  "max_retries": 3,
  "retry_delay": 1.0
}
```

### 2. 链式请求配置

在 `netx/chains/` 目录下创建链配置文件，例如 `login_chain.json`:

```json
{
  "name": "login_and_fetch_user",
  "enabled": true,
  "continue_on_failure": false,
  "description": "先登录获取token，再用token获取用户信息",
  "steps": [
    {
      "name": "login",
      "enabled": true,
      "request": {
        "name": "login_request",
        "url": "https://api.example.com/login",
        "method": "POST",
        "json_data": {
          "username": "testuser",
          "password": "testpass"
        },
        "timeout": 10
      },
      "extract": {
        "token": "data.token",
        "user_id": "data.user.id"
      }
    },
    {
      "name": "get_user_info",
      "enabled": true,
      "request": {
        "name": "get_user_request",
        "url": "https://api.example.com/user/{user_id}",
        "method": "GET",
        "headers": {
          "Authorization": "Bearer {token}"
        },
        "timeout": 10
      },
      "extract": {}
    }
  ]
}
```

### 3. 运行

```bash
cd netx
python cli.py
```

## 📖 配置说明

### 单请求配置字段

| 字段 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `name` | string | ✅ | - | 请求名称 |
| `url` | string | ✅ | - | 请求 URL |
| `method` | string | ❌ | GET | HTTP 方法 |
| `enabled` | boolean | ❌ | true | 是否启用 |
| `headers` | object | ❌ | {} | 请求头 |
| `params` | object | ❌ | {} | URL 参数 |
| `json_data` | object | ❌ | null | JSON 请求体 |
| `data` | object | ❌ | null | 表单数据 |
| `cookies` | object | ❌ | null | Cookies |
| `auth` | array | ❌ | null | 认证信息 [username, password] |
| `timeout` | integer | ❌ | 30 | 超时时间（秒） |
| `max_retries` | integer | ❌ | 3 | 最大重试次数 |
| `retry_delay` | float | ❌ | 1.0 | 重试延迟（秒） |
| `verify_ssl` | boolean | ❌ | true | 是否验证 SSL |
| `allow_redirects` | boolean | ❌ | true | 是否允许重定向 |

### 链式请求配置字段

| 字段 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `name` | string | ✅ | - | 链名称 |
| `enabled` | boolean | ❌ | true | 是否启用 |
| `continue_on_failure` | boolean | ❌ | false | 步骤失败时是否继续 |
| `description` | string | ❌ | null | 链描述 |
| `steps` | array | ✅ | - | 步骤列表 |

### 步骤配置字段

| 字段 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `name` | string | ✅ | - | 步骤名称 |
| `enabled` | boolean | ❌ | true | 是否启用 |
| `request` | object | ✅ | - | 请求配置（同单请求） |
| `extract` | object | ❌ | {} | 变量提取映射 |

### 变量提取与传递

使用 `extract` 字段从响应中提取变量，格式为 `{"变量名": "JSONPath表达式"}`。

**JSONPath 示例**:
- `data.token` - 提取 `response.data.token`
- `data.user.id` - 提取 `response.data.user.id`
- `items[0].name` - 提取 `response.items[0].name`

提取的变量可在后续步骤中使用，通过 `{变量名}` 引用：
- URL: `https://api.example.com/user/{user_id}`
- Header: `"Authorization": "Bearer {token}"`
- JSON: `{"user_id": "{user_id}"}`

## 📂 项目结构

```
chapter02/
├── netx/
│   ├── models/              # 数据模型层
│   │   ├── __init__.py
│   │   ├── configs.py       # 请求与链配置模型
│   │   └── results.py       # 结果模型
│   ├── core/                # 核心执行层
│   │   ├── __init__.py
│   │   ├── executor.py      # 请求与链执行器
│   │   └── extractor.py     # JSONPath 提取器
│   ├── config/              # 配置加载层
│   │   ├── __init__.py
│   │   └── loader.py        # 配置加载器
│   ├── manager.py           # 统一管理器
│   ├── cli.py               # 命令行入口
│   ├── requests/            # 单请求配置目录
│   ├── chains/              # 链式请求配置目录
│   └── results/             # 结果保存目录
├── docs/tech/               # 技术文档
├── requirements.txt         # Python 依赖
├── _CONTEXT.md              # 项目上下文
└── README.md                # 本文件
```

## 🔧 高级用法

### 编程方式使用

```python
import asyncio
from netx.manager import NetxManager

async def main():
    manager = NetxManager(
        request_folder="requests",
        chain_folder="chains",
        result_folder="results",
        auto_cleanup=True,
        cleanup_days=7
    )
    
    try:
        # 执行所有配置
        results = await manager.execute_all()
        
        # 或单独执行单请求
        # request_results = await manager.execute_requests()
        
        # 或单独执行链式请求
        # chain_results = await manager.execute_chains()
        
        print(f"单请求: {len(results['requests'])} 个")
        print(f"链式请求: {len(results['chains'])} 个")
        
    finally:
        await manager.close()

if __name__ == "__main__":
    asyncio.run(main())
```

### 自定义日志级别

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,  # 设置为 DEBUG 查看详细日志
    format='%(asctime)s - %(levelname)s - [%(name)s] %(message)s'
)
```

## 📝 更新日志

### 2025-11-22
- ✨ 重构项目架构，拆分为 models/core/config 三层
- ✨ 新增链式请求支持，可处理复杂依赖关系
- ✨ 新增 JSONPath 变量提取与传递功能
- ✨ 新增统一管理器 NetxManager
- ✨ 新增命令行入口 cli.py
- 📝 完善项目文档

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👤 作者

- **deepboat**
- Email: 964869195@qq.com

## 🔗 相关资源

- [aiohttp 文档](https://docs.aiohttp.org/)
- [Python 异步编程指南](https://docs.python.org/3/library/asyncio.html)
- [JSONPath 语法](https://goessner.net/articles/JsonPath/)
