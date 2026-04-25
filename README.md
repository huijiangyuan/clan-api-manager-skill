# clan-api-manager

用于通过 `clan-app` 后端 API 管理族谱数据的 Agent Skill。

## 安装

### 方式 1：直接克隆到 agent skills 目录（Codex为例）

```bash
git clone https://github.com/huijiangyuan/clan-api-manager-skill.git ~/.codex/skills/clan-api-manager
```

### 方式 2：从本地目录拷贝

把本仓库目录放到：

```text
~/.codex/skills/clan-api-manager
```

### 方式 3：让 agent 自动安装

直接发发送安装命令给 agent：

```text
帮我安装这个skill https://github.com/huijiangyuan/clan-api-manager-skill
```

## 获取 API Key

1. 打开小程序 `个人中心 -> Agent API Key`
2. 创建一个新的 API Key
3. 记录两项信息：
   - 后端地址（`CLAN_API_BASE_URL`，例如 `https://your-domain.example.com/api`）
   - API Key（`CLAN_API_KEY`，形如 `capi_xxxxx.yyyyy`）

## 配置 API Key

在 skill 目录创建（或修改）文件：

```text
local/clan-api-auth.env
```

内容示例：

```env
CLAN_API_BASE_URL=https://your-domain.example.com/api
CLAN_API_KEY=capi_xxxxx.yyyyy
```

说明：
- `local/clan-api-auth.env` 已被 `.gitignore` 忽略，不会被提交
- 也可用环境变量 `CLAN_API_BASE_URL` / `CLAN_API_KEY` 代替本地文件

## 使用方法

本 skill 使用 Python 标准库实现，无需额外安装第三方依赖（需 Python 3）。

### 查询我的族谱

```bash
python3 scripts/clan_api_client.py request GET /users/my-clans
```

### 创建族谱

```bash
python3 scripts/clan_api_client.py request POST /clans --body '{"name":"陇西李氏","surname":"李"}'
```

### 关系计算

```bash
python3 scripts/clan_api_client.py request GET /clans/1/kinship/compute --query 'fromMemberId=3&toMemberId=11'
```

### 关系查找（示例：我的四爷）

```bash
python3 scripts/clan_api_client.py request GET /clans/1/kinship/search --query 'query=我的四爷'
```

### 上传文件

```bash
python3 scripts/clan_api_client.py upload /upload/avatar ~/Desktop/avatar.jpg
```

更多接口见：

```text
references/endpoints.md
```
