# UI Demo（静态稿）

本目录是给导师/产品确认的**纯静态界面草案**，不接真实 API。  
现有 `apps/admin-web` 先保留，等本 Demo 确认后再按稿重做 Vue。

## 怎么看

直接用浏览器打开：

- [`index.html`](./index.html) — 登录稿入口  
- [`resumes.html`](./resumes.html) — 简历列表（**卡片 / 列表**切换 + **分页**）  
- [`resume-detail.html`](./resume-detail.html) — 详情  
- [`ingest.html`](./ingest.html) — 导入（上传 / URL / 邮箱）  
- [`chat.html`](./chat.html) — 对话检索：每人一张卡、亮点、详情链接、Top 排序  

或在本目录起一个静态服务：

```bash
cd UI
npx --yes serve .
```

## 导师反馈对应关系

| 反馈 | Demo 落点 |
|---|---|
| 界面优化 | Aurora 光晕背景、玻璃拟态面板、渐变按钮/标题、卡片扫光动效 |
| 卡片模式 | `resumes.html` 卡片栅格 |
| 聊天每人一卡 + 链接 + 亮点 + 排序 | `chat.html` 的 `person-card` / Top badge |
| 权重靠前 | Demo 文案标明「硬条件 > 语义分 > 附加亮点」（后端正式权重后续再接） |
| 条件可核对 | 对话结果顶部「已理解筛选条件」回显 |
| 匹配可解释 | 候选人卡「命中 / 未命中」标签 |
| 可继续收窄 | 输入框上方追问 chips |
| 列表不迷路 | 结果数回显 + 无结果空态建议 |

## 确认后下一步（不要现在删 Vue）

1. 你 / 导师对 `UI/` 视觉与信息结构签字  
2. 再改 `apps/admin-web` 按稿重写  
3. 同步聊天 API：返回 `highlights[]`、排序分、可跳转 `resumeId`
