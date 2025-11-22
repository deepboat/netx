# Git GPG 签名问题解决方案

## 问题描述

在使用 Git 提交代码时，可能会遇到以下错误：

```
error: gpg failed to sign the data:
gpg: skipped "Administrator <admin@example.com>": No secret key
[GNUPG:] INV_SGNR 9 Administrator <admin@example.com>
[GNUPG:] FAILURE sign 17
gpg: signing failed: No secret key
fatal: failed to write commit object
```

**原因**：Git 配置了 GPG 签名，但系统中没有对应的 GPG 密钥。

## 快速解决方案

### 方案 1：禁用 GPG 签名（推荐）

如果不需要 GPG 签名功能，直接禁用即可：

```bash
# 禁用全局 GPG 签名
git config --global commit.gpgsign false

# 禁用当前仓库的 GPG 签名
git config --local commit.gpgsign false
```

### 方案 2：使用 --no-gpg-sign 参数提交

在提交时临时禁用签名：

```bash
git commit -m "你的提交信息" --no-gpg-sign
```

### 方案 3：取消 GPG 签名密钥配置

如果设置了签名密钥但不需要，可以取消：

```bash
# 取消全局签名密钥
git config --global --unset user.signingkey

# 取消 GPG 程序配置
git config --global --unset gpg.program
```

## 完整的解决步骤

### 步骤 1：检查当前配置

```bash
# 查看全局配置
git config --global --list | grep gpg
git config --global --list | grep sign

# 查看本地仓库配置
git config --local --list | grep gpg
git config --local --list | grep sign
```

### 步骤 2：禁用 GPG 签名

```bash
# 全局禁用（推荐）
git config --global commit.gpgsign false

# 本地仓库禁用
git config --local commit.gpgsign false
```

### 步骤 3：清理 GPG 相关配置（可选）

```bash
# 取消签名密钥
git config --global --unset user.signingkey

# 取消 GPG 程序
git config --global --unset gpg.program

# 取消标签签名
git config --global --unset tag.gpgsign
```

### 步骤 4：验证配置

```bash
# 查看是否还有 GPG 相关配置
git config --global --list | grep -E "(gpg|sign)"

# 如果没有输出，说明已清理干净
```

### 步骤 5：测试提交

```bash
# 添加文件
git add .

# 提交（应该不再报错）
git commit -m "测试提交"
```

## AI 处理指南

### 当遇到 GPG 签名错误时

**优先级顺序：**

1. **首先尝试**：禁用全局 GPG 签名
   ```bash
   git config --global commit.gpgsign false
   ```

2. **如果仍然失败**：禁用本地仓库 GPG 签名
   ```bash
   git config --local commit.gpgsign false
   ```

3. **如果还是失败**：使用 --no-gpg-sign 参数
   ```bash
   git commit -m "提交信息" --no-gpg-sign
   ```

4. **最后手段**：清理所有 GPG 相关配置
   ```bash
   git config --global --unset user.signingkey
   git config --global --unset gpg.program
   git config --global --unset tag.gpgsign
   ```

### MCP Git 工具注意事项

使用 `mcp2_git_commit` 工具时：

- ❌ `forceUnsignedOnFailure` 参数可能不起作用
- ❌ `noVerify` 参数不能跳过 GPG 签名
- ✅ **最佳实践**：在使用 MCP Git 工具前，先用命令行禁用 GPG 签名

**推荐流程：**

```bash
# 1. 先禁用 GPG 签名
git config --global commit.gpgsign false

# 2. 然后使用 MCP Git 工具
mcp2_git_commit(...)
```

## 常见问题 FAQ

### Q1: 为什么会启用 GPG 签名？

**A**: 可能的原因：
- 全局 Git 配置中启用了 `commit.gpgsign`
- 使用了某些 Git GUI 工具自动启用
- 从其他项目复制了 `.git/config` 文件

### Q2: 禁用 GPG 签名安全吗？

**A**: 对于个人项目或内部项目，禁用 GPG 签名是安全的。GPG 签名主要用于：
- 开源项目验证提交者身份
- 企业级项目的安全审计
- 需要法律效力的代码提交

如果不需要这些功能，可以安全禁用。

### Q3: 如何启用 GPG 签名？

**A**: 如果将来需要启用 GPG 签名：

```bash
# 1. 生成 GPG 密钥
gpg --full-generate-key

# 2. 查看密钥 ID
gpg --list-secret-keys --keyid-format=long

# 3. 配置 Git 使用该密钥
git config --global user.signingkey YOUR_KEY_ID

# 4. 启用签名
git config --global commit.gpgsign true

# 5. 将公钥添加到 GitHub/GitLab
gpg --armor --export YOUR_KEY_ID
```

### Q4: 如何检查提交是否被签名？

**A**: 使用以下命令：

```bash
# 查看最近的提交
git log --show-signature -1

# 如果有签名，会显示 GPG 签名信息
# 如果没有签名，不会显示额外信息
```

## 配置文件位置

### 全局配置文件

- **Windows**: `C:\Users\用户名\.gitconfig`
- **Linux/Mac**: `~/.gitconfig`

### 本地仓库配置文件

- 位置: `项目根目录/.git/config`

### 手动编辑配置文件

如果命令行不起作用，可以直接编辑配置文件：

**全局配置 (~/.gitconfig)**:
```ini
[user]
    name = Your Name
    email = your.email@example.com
    # signingkey = YOUR_KEY_ID  # 删除或注释这行

[commit]
    # gpgsign = true  # 删除或注释这行，或改为 false
    gpgsign = false

[gpg]
    # program = gpg  # 删除或注释这行
```

**本地配置 (.git/config)**:
```ini
[commit]
    # gpgsign = true  # 删除或注释这行，或改为 false
    gpgsign = false
```

## 预防措施

### 新项目初始化时

```bash
# 创建新仓库时立即禁用 GPG 签名
git init
git config --local commit.gpgsign false
```

### 克隆项目后

```bash
# 克隆后立即检查配置
git clone <repo-url>
cd <repo-name>
git config --local commit.gpgsign false
```

### 设置 Git 别名

为了方便，可以创建别名：

```bash
# 创建不签名的提交别名
git config --global alias.commit-nosign 'commit --no-gpg-sign'

# 使用
git commit-nosign -m "提交信息"
```

## 总结

### 最简单的解决方案

```bash
# 一行命令解决问题
git config --global commit.gpgsign false && git commit -m "你的提交信息"
```

### 永久解决方案

```bash
# 全局禁用，一劳永逸
git config --global commit.gpgsign false
git config --global --unset user.signingkey
git config --global --unset gpg.program
```

### AI 助手处理流程

1. 检测到 GPG 签名错误
2. 执行 `git config --global commit.gpgsign false`
3. 如果仍失败，执行 `git config --local commit.gpgsign false`
4. 如果还失败，使用 `git commit --no-gpg-sign`
5. 最后清理所有 GPG 配置

---

**文档版本**: 1.0  
**最后更新**: 2025-11-18  
**适用场景**: Git GPG 签名问题排查和解决
