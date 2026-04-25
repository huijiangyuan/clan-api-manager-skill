---
name: clan-api-manager
description: Use this skill when the user wants an agent to manage this clan-app project through its backend API, including clans, members, kinship queries, relations, invitations, claims, chronicle, content, exports, uploads, cross identities, and searches. This skill requires the miniapp personal-center API Key workflow and uses a local auth file next to the skill or environment variables instead of dev-login.
---

# Clan API Manager

这个 skill 用于让 agent 通过本项目后端接口执行族谱管理操作，而不是直接改数据库。

## 启动前检查

1. 先确认用户的目标是“通过接口操作族谱”，不是改代码逻辑。
2. 先检查授权：
   - `<skill_dir>/local/clan-api-auth.env`
   - 环境变量 `CLAN_API_BASE_URL`、`CLAN_API_KEY`
3. 若都不存在，明确提示用户：
   - 去小程序 `个人中心 -> Agent API Key`
   - 创建一个 API Key
   - 将其写入 `<skill_dir>/local/clan-api-auth.env` 或通过环境变量提供
4. 若用户直接在对话里提供了可用的后端地址和 API Key：
   - 默认将其写入 `<skill_dir>/local/clan-api-auth.env`
   - 只有当用户明确说明“只本次使用”或“不落盘”时，才只做临时使用

## 本地授权文件格式

参考 `assets/clan-api-auth.env.example`：

```env
CLAN_API_BASE_URL=https://your-domain.example.com/api
CLAN_API_KEY=capi_xxxxx.yyyyy
```

`local/` 目录跟随 skill 一起复制，但明文授权文件通过 `.gitignore` 忽略。

## 默认持久化规则

- 当用户已经给出可用的后端地址和 API Key 时，默认写入 `<skill_dir>/local/clan-api-auth.env`
- 写入后后续 agent 可直接复用，不必每次重新索取
- 如果用户明确说“不写文件”或“只临时使用”，才改为仅当前会话使用
- 除非用户要求，不要在后续回复里反复回显完整 API Key

## 统一调用脚本

优先使用：

```bash
python3 scripts/clan_api_client.py request GET /users/my-clans
python3 scripts/clan_api_client.py request POST /clans --body '{"name":"陇西李氏","surname":"李"}'
python3 scripts/clan_api_client.py upload /upload/avatar ~/Desktop/avatar.jpg
python3 scripts/clan_api_client.py request GET /clans/1/kinship/compute --query 'fromMemberId=3&toMemberId=11'
```

脚本会自动：

- 基于脚本自身路径定位 `skill_dir`
- 读取本地授权文件或环境变量
- 自动加上 `X-API-Key`
- 输出接口响应

## 操作规则

- 读操作可以直接执行。
- 写操作先简要复述目标，再执行。
- 以下高风险操作必须得到用户明确指令：
  - 删除成员、族谱、关系
  - 撤销 API Key
  - 审核拒绝
  - 角色变更
  - 解绑跨族谱身份
- 不支持 `dev-login`。
- 不直连数据库，不绕过后端鉴权。

## 接口范围

完整接口清单见 `references/endpoints.md`。

覆盖范围包括：

- 用户与族谱
- 成员与关系
- 成员关系计算与关系查找
- 邀请与认领
- 搜索
- 成员事件
- 大事纪与公告内容
- 跨族谱身份
- 导出与上传
- 电子化演示接口

## 出错时的处理

- 若返回 401 或 403，先检查 API Key 是否过期、撤销或对应用户权限不足。
- 若返回 404，先检查资源 ID 是否属于当前族谱。
- 若用户没有提供 API Key，不要猜测，直接引导去小程序创建。

## 关系计算与关系查找

- 当用户问“某两个人是什么关系”时，优先调用：
  - `GET /clans/:clanId/kinship/compute?fromMemberId=&toMemberId=`
- 返回里的 `title` 含义固定为：
  - `toMember` 相对于 `fromMember` 的称呼
- 当用户问“我的四爷”“我的表弟”“帮我找叔叔辈成员”这类关系查找时，优先调用：
  - `GET /clans/:clanId/kinship/search?query=...`
- 若用户已经是当前族谱绑定成员，通常不需要显式传 `anchorMemberId`
- 若当前用户在该族谱没有绑定成员，或用户明确指定以某个成员为锚点查询，再传 `anchorMemberId`
- 第一版已明确支持“我的四爷”：
  - 按父系解释
  - 查询爷爷辈 `ranking = 4` 的成员
  - 不限制性别
