# clan-api-manager 接口参考

## 授权

- 默认请求头：`X-API-Key: <api_key>`
- 基础地址：`<base_url>/api`
- API Key 来源优先级：
  1. `<skill_dir>/local/clan-api-auth.env`
  2. 环境变量 `CLAN_API_BASE_URL`、`CLAN_API_KEY`

## 常用脚本调用

```bash
python3 scripts/clan_api_client.py request GET /users/my-clans
python3 scripts/clan_api_client.py request POST /clans --body '{"name":"陇西李氏","surname":"李"}'
python3 scripts/clan_api_client.py upload /upload/avatar ~/Desktop/avatar.jpg
python3 scripts/clan_api_client.py request GET /clans/1/kinship/compute --query 'fromMemberId=3&toMemberId=11'
python3 scripts/clan_api_client.py request GET /clans/1/kinship/search --query 'query=%E6%88%91%E7%9A%84%E5%9B%9B%E7%88%B7'
```

## 用户与认证

- `GET /users/me`
- `PUT /users/me`
- `GET /users/my-clans`
- `GET /users/example-clans`
- `GET /users/phone-matched-clans`
- `GET /users/approval-reminders`

## API Key 管理

注意：这些接口只允许 JWT，不允许 API Key 自己管理自己。

- `GET /users/me/api-keys`
- `POST /users/me/api-keys`
- `DELETE /users/me/api-keys/:id`

## 族谱

- `POST /clans`
- `GET /clans/:id`
- `PUT /clans/:id`
- `DELETE /clans/:id`
- `GET /clans/:id/stats`
- `GET /clans/:id/tree`
- `PUT /clans/:id/primary`
- `GET /clans/:id/member-requests`
- `PUT /clans/:id/member-requests/:userId/review`
- `POST /clans/:id/phone-match-join`
- `GET /clans/:id/memberships`
- `PUT /clans/:id/memberships/:userId/role`

## 成员

- `POST /clans/:clanId/members`
- `GET /clans/:clanId/members`
- `GET /clans/:clanId/members/:id`
- `PUT /clans/:clanId/members/:id`
- `DELETE /clans/:clanId/members/:id`
- `GET /clans/:clanId/members/:id/ancestors`
- `GET /clans/:clanId/members/:id/descendants`

## 关系

- `POST /clans/:clanId/relations`
- `GET /clans/:clanId/relations`
- `DELETE /clans/:clanId/relations/:id`

## 关系计算与关系查找

- `GET /clans/:clanId/kinship/compute?fromMemberId=&toMemberId=`
- `GET /clans/:clanId/kinship/search?anchorMemberId=&query=`

补充约定：

- `compute` 返回里的 `title` 表示目标成员相对于起点成员的称呼
- `search` 未传 `anchorMemberId` 时，后端会优先使用当前登录用户在该族谱绑定的 `linkedMemberId`
- `search` 第一版支持“我的四爷”，按父系解释为爷爷辈 `ranking = 4` 的成员查询

## 邀请与认领

- `POST /clans/:clanId/invitations`
- `GET /clans/:clanId/invitations`
- `GET /invitations/code/:code`
- `POST /invitations/code/:code/join`
- `POST /clans/:clanId/claims`
- `GET /clans/:clanId/claims`
- `PUT /clans/:clanId/claims/:id/review`

## 搜索

- `GET /search`
- `GET /search/members`

## 成员事件

- `GET /clans/:clanId/members/:memberId/events`
- `POST /clans/:clanId/members/:memberId/events`
- `PUT /clans/:clanId/members/:memberId/events/:id`
- `DELETE /clans/:clanId/members/:memberId/events/:id`

## 大事纪与公告

- `GET /clans/:clanId/chronicle-events`
- `GET /clans/:clanId/chronicle-events/my`
- `GET /clans/:clanId/chronicle-events/review`
- `GET /clans/:clanId/chronicle-events/:id`
- `POST /clans/:clanId/chronicle-events`
- `PUT /clans/:clanId/chronicle-events/:id`
- `PUT /clans/:clanId/chronicle-events/:id/review`
- `POST /clans/:clanId/chronicle-events/:id/likes`
- `DELETE /clans/:clanId/chronicle-events/:id/likes`
- `POST /clans/:clanId/chronicle-events/:id/comments`
- `DELETE /clans/:clanId/chronicle-events/:id/comments/:commentId`
- `GET /clans/:clanId/chronicle-announcements`
- `GET /clans/:clanId/contents`
- `POST /clans/:clanId/contents`

## 跨族谱身份

- `GET /cross-identities`
- `POST /cross-identities/bind-requests`
- `DELETE /cross-identities/:id`
- `GET /clans/:clanId/cross-identity-requests`
- `PUT /clans/:clanId/cross-identity-requests/:id/review`

## 导出与上传

- `POST /clans/:clanId/exports`
- `GET /clans/:clanId/exports`
- `GET /clans/:clanId/exports/:id`
- `GET /clans/:clanId/exports/:id/download`
- `POST /upload/avatar`
- `POST /upload/event-image`

## 电子化演示

- `POST /genealogy-digitization/demo/process`

## 执行约束

- 删除、撤销、审核拒绝、角色变更等高风险操作，必须先得到用户明确指令。
- 若缺少 API Key，先提示用户去小程序 `个人中心 -> Agent API Key` 创建。
- 不直连数据库，不绕过后端权限校验。
