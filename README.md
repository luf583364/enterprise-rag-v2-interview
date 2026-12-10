# 企业知识与经营分析工作台

**[打开项目展示页](https://trade-desk-rag-lab-261210.shuker001.chatgpt.site/login)** · 点击「进入工作台」即可使用预填访客身份体验知识库问答、销售、物流和外贸模块。

展示页沿用项目的 Vue 界面。所有业务记录和文档均为合成样本，打开链接即可体验。可以在对话框输入“预计到港日期”，或在知识库点击「试检索」，核对《物流异常与签收指引》第 1 段。

首次提问时，页面从本站按需加载 Python，随后在浏览器内对 12 个段落做 BM25 检索并显示引用。问题留在浏览器内，无需连接模型、数据库或问答服务器。[检索源码](apps/api/app/domain/retrieval/lexical.py) · [静态页面调用](apps/web/showcase/knowledge.js)

## 可以体验什么

- **知识库与对话**。打开「贸易运营知识库（合成）」并点「试检索」，输入「运输延误怎么处理？」。也可以在对话页提问，查看原文段落与引用。
- **销售、物流和外贸**。2025 年的合成样本包含 120 笔订单、150 票发运和 60 条外贸记录。销售与物流可以按期间查询，外贸看板可以展开采购方记录。
- **管理工作台**。可以查看数据服务、请求诊断、人员角色、报告和模型配置的模拟记录。业务管理操作为只读。演示对话在浏览器内运行 Python 词项检索，无需外部模型或 API Key。

## 从哪里看代码

| 问题 | 代码入口 |
| --- | --- |
| 前端怎样组织业务页与控制台？ | [原生路由](apps/web/src/router/index.ts) · [控制台模块](apps/web/src/modules/console/routes.ts) |
| 点击查询后，筛选条件和模型数据如何流转？ | [销售与物流页面](apps/web/src/views/SalesBiView.vue) · [接口客户端](apps/web/src/api/dataPlatform.ts) · [离线聚合](apps/web/showcase/businessData.js) |
| 对话怎么处理流式结果与引用？ | [对话客户端](apps/web/src/api/chat.ts) · [SSE 解析](apps/web/src/utils/sseParser.ts) · [共享事件定义](packages/shared-types/src/events.ts) |
| Python 如何匹配知识段落、合并不同库的排名？ | [词项评分](apps/api/app/domain/retrieval/lexical.py) · [倒数排名融合](apps/api/app/domain/evidence/rank_fusion.py) |
| Python 如何约束路由输入、登记目标类型和追溯证据？ | [请求合同](apps/api/app/domain/query_routing/query_envelope.py) · [目标注册表](apps/api/app/domain/query_routing/goal_registry.py) · [知识库证据溯源](apps/api/app/domain/knowledge_base/evidence_lineage.py) |
| 如何复现样本、检查交付？ | [合成数据生成器](scripts/showcase/generate_trade_demo.py) · [Python 测试](apps/api/app/tests) · [浏览器验收](scripts/showcase/verify-trade-demo.mjs) |

## 开发者复现

<details>
<summary>构建静态页面</summary>

使用 Node.js 22 或更高版本，从仓库根目录运行以下命令。

```sh
cd apps/web
npm ci
npm run build
npm run preview
```

构建产物位于 `apps/web/showcase/dist`。浏览器验收脚本检查 29 个页面、知识库引用、无匹配问题以及请求是否仅用于加载静态文件。[浏览器验收](scripts/showcase/verify-trade-demo.mjs)

</details>

<details>
<summary>查看和运行独立的 FastAPI 后端示例</summary>

在仓库根目录，使用 Python 3.11 或更高版本运行以下命令。服务在本机读取 4 份合成文档的 12 个段落，问答过程无需数据库、模型或 API Key。

```sh
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --app-dir apps/api --host 127.0.0.1 --port 8000
```

打开 `http://127.0.0.1:8000/docs`，展开 `POST /api/chat`，点击 **Try it out** 并提交以下 JSON。

```json
{"message": "运输延误怎么处理？", "stream": false}
```

返回的 `answer` 会摘录处理时限和预计到港日期的登记要求。第一条引用的 `file_id` 为 `KB-02`，`source_span` 为“第 1 段”，`preview_text` 可与[合成原文](apps/web/showcase/trade-sample.json)核对。改为 `"stream": true`，相同答案和引用会以 `start → answer_delta → citations → done` 事件返回。没有匹配段落时，接口返回未命中提示与空引用。

| 从一条提问看后端 | 实际执行的代码 |
| --- | --- |
| 接收与限定范围 | [FastAPI 路由](apps/api/app/main.py) 校验提问长度和字段，只接受服务端开放的 `demo-trade` 知识库。公开版只处理单轮文档问题。 |
| 检索 | [问答装配](apps/api/app/application/knowledge_chat.py) 将合成段落装入内存。[原检索规划器](apps/api/app/domain/retrieval/planner.py) 按知识库和启用状态选段，[原内存存储](apps/api/app/infrastructure/vector/memory_store.py) 调用 [BM25 词项评分](apps/api/app/domain/retrieval/lexical.py)。 |
| 生成答案 | 规划器把命中的文本和来源放入 [EvidencePack](apps/api/app/domain/retrieval/evidence.py)。有证据时组装[受证据约束的提示](apps/api/app/domain/generation/grounded_prompt.py)；实际执行的[原抽取式生成器](apps/api/app/domain/generation/generator.py)直接读取证据段落，最多返回三段。 |
| 返回与验证 | [文档引用映射](apps/api/app/domain/evidence/citation_mapper.py) 将同一组证据转换为引用编号、文件、段落和预览，编号仅在本次答案内有效。[HTTP 回归测试](apps/api/app/tests/test_knowledge_chat_api.py) 逐段核对回答和引用，并比较 JSON 与 SSE。 |

检索规划器、BM25、证据结构和抽取式生成器来自原项目。为便于独立复现，公开版单独装配了 HTTP 入口和内存索引，引用映射与流式事件保留文档问答分支。生产的身份系统、企业数据连接、发布索引和外部模型配置保留在私有仓库。

</details>
