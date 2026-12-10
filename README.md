# 企业知识与经营分析工作台

**[打开在线演示](https://trade-desk-rag-lab-261210.shuker001.chatgpt.site/login?v=51356f1a)**。访客身份已预填，点击「进入工作台」。左上角可以展开侧栏，选择「企业知识库」「销售数据库」「物流数据库」或「外贸数据库」。

仓库提供原系统的 Vue 工作台、共享 TypeScript 类型、浏览器内的合成数据接口，以及从原项目抽取的 Python 检索与路由模块。在线演示沿用原系统的页面和导航。源码版使用通用品牌图标，生产 FastAPI 服务及企业数据库保留在私有仓库。

## 可以体验什么

- **知识库与对话**。打开「贸易运营知识库（合成）」并点「试检索」，输入「运输延误怎么处理？」。也可以在对话页提问，查看原文段落与引用。
- **销售、物流和外贸**。2025 年的合成样本包含 120 笔订单、150 票发运和 60 条外贸记录。销售与物流可以按期间查询，外贸看板可以展开采购方记录。
- **管理工作台**。可以查看数据服务、请求诊断、人员角色、报告和模型配置的模拟记录。业务管理操作为只读。演示对话使用本地词项匹配，无需外部模型或 API Key。

## 从哪里看代码

| 问题 | 代码入口 |
| --- | --- |
| 前端怎样组织业务页与控制台？ | [原生路由](apps/web/src/router/index.ts) · [控制台模块](apps/web/src/modules/console/routes.ts) |
| 点击查询后，筛选条件和模型数据如何流转？ | [销售与物流页面](apps/web/src/views/SalesBiView.vue) · [接口客户端](apps/web/src/api/dataPlatform.ts) · [离线聚合](apps/web/showcase/businessData.js) |
| 对话怎么处理流式结果与引用？ | [对话客户端](apps/web/src/api/chat.ts) · [SSE 解析](apps/web/src/utils/sseParser.ts) · [共享事件定义](packages/shared-types/src/events.ts) |
| Python 如何匹配知识段落、合并不同库的排名？ | [词项评分](apps/api/app/domain/retrieval/lexical.py) · [倒数排名融合](apps/api/app/domain/evidence/rank_fusion.py) |
| Python 如何约束路由输入、登记目标类型和追溯证据？ | [请求合同](apps/api/app/domain/query_routing/query_envelope.py) · [目标注册表](apps/api/app/domain/query_routing/goal_registry.py) · [知识库证据溯源](apps/api/app/domain/knowledge_base/evidence_lineage.py) |
| 如何复现样本、检查交付？ | [合成数据生成器](scripts/showcase/generate_trade_demo.py) · [Python 测试](apps/api/app/tests) · [浏览器验收](scripts/showcase/verify-trade-demo.mjs) |

生产系统以 Python/FastAPI 处理真实请求。公开版在 Vue 启动前安装[只读演示接口](apps/web/showcase/showcaseApi.js)，原页面继续经过已有的路由、状态管理和接口客户端。Python 目录可独立阅读和测试，浏览器对话不运行生产后端。

## 本地运行

使用 Node.js 22 或更高版本，在仓库根目录执行以下命令。

```sh
cd apps/web
npm ci
npm run build
npm run preview
```

打开终端输出的本机地址，即可从登录页开始体验。使用 Python 3.11 或更高版本，可在仓库根目录运行领域测试并重新生成样本。

```sh
python -m pip install -r requirements.txt
python -m pytest
python scripts/showcase/generate_trade_demo.py
```

浏览器验收使用 Playwright。完成前端构建后，在 `apps/web` 下执行 `npx playwright install chromium`，回到仓库根目录运行 `node scripts/showcase/verify-trade-demo.mjs`。脚本会启动本地预览、检查 29 个页面及主要交互，最后关闭浏览器和服务。
