# 开发路线图

| Phase | 目标 | 验收 |
|---|---|---|
| 0 | 文档包 + monorepo 骨架 + Postgres + health | 文档齐全；health 200；Vue 可启动 |
| 1 | JWT + 上传解析 + 列表详情 | 可登录；上传 PDF/Word；列表可见 |
| 2 | RAG + 对话检索 | 自然语言返回匹配简历 |
| 3 | 邮箱 IMAP 入库 | 附件可入库且 message_id 幂等 |
| 4 | URL / RPA Collector | Boss/智联/通用 URL；失败可降级 |

不一次交付整站；按 backlog 最小任务推进。
