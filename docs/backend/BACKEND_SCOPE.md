# 后端范围

## 职责

- JWT 认证与 admin/hr 角色校验
- 简历 CRUD、文件存储、解析与向量化
- 入库任务（upload / url / email）编排与状态
- 对话检索（条件抽取 + 混合检索 + 汇总）
- Collector / IMAP / LLM / Embedding 适配器
- Alembic 迁移与健康检查

## 非职责

- Vue UI 样式与布局
- 多租户计费
- 生产密钥托管平台（仅消费环境变量）

## 包约定

- Router 只做参数校验与调用 service
- Service 承载业务与事务
- Adapter 隔离外部系统
- 业务失败抛 `BusinessException`，统一转 DEC-020 响应外壳
