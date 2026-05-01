# 项目改进说明

## 原始项目的主要缺陷

1. `/publish/run` 路由引用了 `req.sync_feishu` 和 `sync_to_feishu`，但字段和导入不完整，运行时会直接报错。
2. LLM 构建逻辑散落在多个 service 中，且没有统一校验 `OPENAI_API_KEY`，导致报错位置随机、排查成本高。
3. 多处路径直接写死为相对路径，项目换启动目录后容易找不到 `static`、`sample_notes.json`、图片输出目录等资源。
4. 爬虫服务和路由大量使用 `print`/`traceback`，日志不可控，不利于线上排查。
5. `TopicGenerateResponse` 的解析过于脆弱，LLM 一旦输出 Markdown 代码块或多余文本就会失败。
6. 缺少 `.env.example`、`.gitignore`、自动化测试，项目虽能演示，但不适合团队协作和持续迭代。

## 这次做出的改进

1. 增加统一配置能力：
   - 支持将样本数据、静态资源、图片输出、爬虫状态文件全部通过 `Settings` 统一解析。
   - 提供项目根目录解析，避免相对路径在不同启动目录下失效。

2. 增加统一异常与 LLM 工具层：
   - 新增 `ConfigurationError`、`ExternalServiceError`、`ResourceNotFoundError`。
   - 新增共享的 `build_llm()` / `load_text_prompt()`，把 OpenAI 配置校验前置。

3. 修复发布链路缺陷：
   - 为 `PreparePublishRequest` 增加 `sync_feishu` 开关。
   - 为 `SendPublishResponse` 增加 `feishu_sync` 字段。
   - 修复 `/publish/run` 中未导入 `sync_to_feishu` 的问题。
   - 新增发布模式校验和图片数量校验。

4. 提升服务健壮性：
   - 话题生成增加结构化解析和 JSON 提取回退逻辑。
   - 图片生成和 REST 发布调用增加更清晰的上游异常封装。
   - Agent 流水线在样本文件缺失时返回明确错误。

5. 提升可运维性：
   - 将爬虫和爬虫路由从 `print` 改为 `logging`。
   - 增加应用级异常处理，区分 400 / 404 / 502 / 503。

6. 提升可交付性：
   - 新增 `.env.example`、`.gitignore`、`requirements-dev.txt`。
   - 新增基础测试，覆盖分析逻辑、发布参数组装、健康检查。

## 建议的下一步迭代

1. 为内容生成、话题生成、爬虫和飞书同步补更多 mock 测试。
2. 给 API 增加统一响应模型和请求日志中间件。
3. 将 Playwright 登录态管理进一步抽象，支持无头模式与多账号切换。
4. 为前端页面增加错误提示、任务进度和历史记录能力。
