# 方向 06｜最贵的那一步：高试错成本防呆流程表 — 完整报告

在线：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/

> 金额是示意估算，照片是 AI 生成的示意图；所有推断与建议值均明确标注。

## 01 深度重写需求
先回答专家四问，再把原始需求改写成能被检验的版本。

### ① 顶尖专家会做、但你没要求的事

1. 先做失败模式清单（FMEA）：每一步写「漏了会怎样、多久才发现、损失多少」。排序依据是严重度×发生频度×难发现程度，不按装修/婚礼的时间顺序。
2. 区分「检查项」和「闸门」：闸门没勾完，下一阶段的状态就选不了（防呆，Poka-Yoke）。普通表格只做到提醒，专家做到阻断。
3. 每一行写清证据字段：拍照、签字、合同条款页码。没有证据的「已完成」按未完成算。
4. 给模板配一份「已知漏项」测试集（例如：没做闭水试验、尾款先付），每次改模板都跑一遍，确认这些漏项仍然会被标红。
5. 写退出条件：什么情况下这张表不适用（如精装房只做软装），避免买家误用后差评。
6. 做版本号和变更日志：平台字段或公式变了要能追溯，这样复购和更新服务才说得清。

### ② 应该从哪些原始一手素材入手

| 素材 | 为什么是一手 | 获取方式（不碰风控） |
|---|---|---|
| 标准合同示范文本（如住宅装饰装修施工合同示范文本） | 条款原文，责任与付款节点的出处 | 政府/行业协会公开下载 |
| 国家/行业验收规范（如 GB 50210 建筑装饰装修工程质量验收标准、GB 50327 住宅装饰装修工程施工规范） | 闭水、隐蔽工程等检查点的原始要求 | 标准公开信息平台检索条目号，引用条款编号即可 |
| 使馆/签证中心官方材料清单 | 签证场景唯一权威来源 | 官网 PDF，按日期存档 |
| 真实翻车复盘：自己或亲友的聊天记录、付款截图、返工单（脱敏） | 漏项发生的真实位置与损失金额 | 本人提供，不爬取平台 |
| 上线事故复盘（Postmortem）公开文档 | 跨部门上线场景的失败链条 | 公司公开博客、Google SRE 书等 |
| 已购竞品表格的结构（字段/视图/公式数量），只记结构不搬内容 | 判断差异点 | 本人购买后自用拆解，不转售 |

### ③ 具体方法与专业工具

- 方法：FMEA（RPN=严重度×频度×探测度）、检查清单设计（READ-DO / DO-CONFIRM 两类，Gawande《清单革命》）、Poka-Yoke 防呆、Pre-mortem 事前验尸、状态机建模（未开始→进行中→待验收→已完成/已退回）。
- 表格工程：Table Schema（frictionless）定义字段约束；飞书多维表格的单选/公式/自动化；Notion Status/Formula/Relation；Excel 数据验证 + 条件格式。
- AI 侧：结构化输出校验（instructor / pydantic-ai），模型回退（litellm fallbacks / FallbackModel），Eval 回归（promptfoo），人工闸门（LangGraph interrupt）。
- 度量：首次使用完成率、漏项检出率（对已知漏项集）、买家提问次数/单、退款率。

### ④ 你我之外的客观依据

- 机器可复现：frictionless 校验报告（本站 trials/t3_out.json）——坏数据必须被拦下，好数据必须通过。
- 规范可对照：每个检查项能回指到合同示范文本条款或国标条款编号；回指不上的标「经验项」。
- 市场可观察：同类商品已售量（第三方榜单累计口径，非月销）——昕昕子的家 39.9 元/≈1.7万、张路飞 79 元/5565、安AN 飞书模板 69 元/1616；通用 Excel 模板中位 3.43 元作对照。
- 用户行为可测：7 天上架草稿后的咨询数、成交数、退款数，以及买家在表格中实际勾选的进度（需买家授权分享）。

### 重写后的需求

为处在高试错成本节点的人（首发：装修开工前 30 天的业主；候选：婚礼筹备、跨部门上线、签证递签），做一套「可照抄」的流程表模板包：同一份 Table Schema 生成飞书多维表格、Notion、Excel 三个版本。

- 每一行检查项必须带：阶段、类型（合同/现场/验收/资金/风险/材料）、状态、风险成本估算（标明「推断」）、证据字段、依据出处（条款号或「经验项」）。
- 关键节点设为闸门：闸门项未完成时，遗漏风险公式把该阶段标红，付款类节点必须有签字证据。
- 发货前必须通过：frictionless 校验 0 错误；已知漏项测试集（≥10 条）全部被标红；三个平台导入后字段类型一致（人工截图核对）。
- 7 天验证：成功线建议值＝咨询≥10 且成交≥3；止损线建议值＝7 天咨询<3 或首批买家提问>2 次/单。以上为建议值，不是市场数据。
- 不做：医疗/财务承诺、搬运他人表格、低于 9.9 元的通用表；所有上架与对外动作只给草稿，由本人确认后执行。


## 02 四档年薪的 AI 用法
区别不在 prompt，而在谁定义裁判、谁掌握验证回路。下面每一档都落到方向 06 上。

| 层级 | AI 角色 | 人做什么 | 方向 06 的具体工作流 | 护城河 |
|---|---|---|---|---|
| 30–80w | 生成初稿、整理条款 | 定字段框架、全量审核 | AI 把合同示范文本拆成检查项草稿 → 人删改 → frictionless 校验 → 导入三平台截图 | 交付速度和细节准确 |
| 100–300w | 自动化实验台 | 设计假设、读失败案例 | 同一场景让 2 个模型各生成一版字段 → promptfoo 用已知漏项集打分 → 只看没检出的漏项 | 有自己的漏项测试集，别人没有 |
| 500w–千万 | 红队与评估设计者 | 定义「什么算漏项」的新标尺 | 建立 RPN 评分标准并公开方法；让 AI 扮演偷工减料的施工方、临时加需求的业务方去攻击模板 | 评估标准本身成为行业参照 |
| 上亿 | 决策沙盘 | 决定押哪条路线 | 用 AI 推演：装修/婚礼/签证/上线哪个场景复购高、平台政策风险低、可扩到 B 端；只给概率和反方论点 | 路线判断与资源分配权 |

### 现在就能跑的工作流（个人、零额外资源）

1. 裁判先行：写 10 条已知漏项用例（如「尾款在竣工验收前支付」），存成 evals/known_misses.yaml。
2. 生成：让模型按 Table Schema 输出 JSON（instructor 校验，不合规自动重试 2 次）。
3. 验证：frictionless 跑 0 错误 + 漏项用例全部标红，才算一版合格。
4. 对抗：换一个模型扮演「最想省钱的施工方」，找它能钻的空子，补成新用例。
5. 交付：同一 schema 导出三平台；变更写入 CHANGELOG，版本号+1。

> 对你转 HMI 的直接迁移：座舱交互方案也可以这样做——先写「驾驶分心 > 2 秒」之类的判定用例，再让 AI 批量生成方案去撞这些用例。


## 03 GitHub 20 个项目：统一样题与排名
检索日期 2026-12-17 03:45–03:50（上海时间）；查询词见 samples/verified-repos.json。每个项目都经 listCommits 取到默认分支最新 commit。

### 统一样题
输入：一个高试错场景（首测：装修开工前）的原始条款与避坑清单（合同示范文本条款 + 个人翻车记录，脱敏）→ 本地客户端协同远程大模型 + 本地模型 + 多智能体，生成防呆字段结构、条件校验公式、异常预警规则，并导出可导入飞书多维表格 / Notion / Excel 的模板包。

**交付物**
- template-pack/*.csv（每场景一份）
- table-schema.json（字段约束）
- platform-mapping.json（三平台字段类型与公式）
- 校验报告（frictionless）与运行日志（checkpoint 记录）

**通过标准**
1. frictionless 校验：正常模板 0 错误；坏样例必须报出 constraint / type / unique / primary-key 错误
2. 远程模型超时 → 自动换本地模型，流程不中断，日志可见 fallback
3. 人工退回某一段 → 只重跑该段，其余字段不变（可比对 regen 标记）
4. 三平台导入后字段类型一致（人工截图核对，未自动化）

排除：microsoft/autogen（已 archived）、exceljs/exceljs（最近提交 2024-01-12）。实纳 20 个。

| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 1 | [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 7e673f6 | 2026-12-16 | 46399 | MIT | 26/26/20/10 | 82 | 实测通过 |
| 2 | [567-labs/instructor](https://github.com/567-labs/instructor) | b01fff4 | 2026-11-26 | 14193 | MIT | 30/26/14/9 | 79 | 实测受限 |
| 3 | [n8n-io/n8n](https://github.com/n8n-io/n8n) | 646dca8 | 2026-12-16 | 214352 | Sustainable Use（非 OSI） | 30/24/17/7 | 78 | 实测受限 |
| 4 | [langgenius/dify](https://github.com/langgenius/dify) | 0c286b8 | 2026-12-16 | 163164 | Dify Open Source License（附加条件） | 28/26/15/7 | 76 | 源码或文档可见 |
| 5 | [makenotion/notion-mcp-server](https://github.com/makenotion/notion-mcp-server) | a4c90f6 | 2026-12-10 | 4750 | MIT | 35/22/10/9 | 76 | 源码或文档可见 |
| 6 | [larksuite/lark-openapi-mcp](https://github.com/larksuite/lark-openapi-mcp) | 2192035 | 2025-08-14 | 890 | MIT | 38/22/10/6 | 76 | 源码或文档可见 |
| 7 | [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | 93eb5ce | 2026-12-16 | 21731 | MIT | 24/26/15/10 | 75 | 源码或文档可见 |
| 8 | [frictionlessdata/frictionless-py](https://github.com/frictionlessdata/frictionless-py) | a89290d | 2026-11-24 | 864 | MIT | 34/18/13/8 | 73 | 实测通过 |
| 9 | [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | deffcca | 2026-12-16 | 28507 | MIT | 24/24/14/10 | 72 | 源码或文档可见 |
| 10 | [teableio/teable](https://github.com/teableio/teable) | 2760a6c | 2026-12-16 | 22103 | NOASSERTION（以仓库 LICENSE 为准） | 34/18/12/7 | 71 | 源码或文档可见 |
| 11 | [BerriAI/litellm](https://github.com/BerriAI/litellm) | 4bcf717 | 2026-12-16 | 65154 | MIT（enterprise 目录除外） | 16/29/15/8 | 68 | 源码或文档可见 |
| 12 | [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | 5b7c413 | 2026-12-16 | 61954 | MIT | 22/24/12/10 | 68 | 源码或文档可见 |
| 13 | [baserow/baserow](https://github.com/baserow/baserow) | acc4439 | 2026-12-16 | 6564 | MIT 核心 + 付费版目录 | 32/17/11/7 | 67 | 源码或文档可见 |
| 14 | [leemysw/feishu-docx](https://github.com/leemysw/feishu-docx) | ce5a233 | 2026-11-15 | 280 | MIT | 33/18/8/8 | 67 | 源码或文档可见 |
| 15 | [nocodb/nocodb](https://github.com/nocodb/nocodb) | df0c0d0 | 2026-12-16 | 65747 | NOASSERTION（以仓库 LICENSE 为准） | 32/15/11/7 | 65 | 源码或文档可见 |
| 16 | [ollama/ollama](https://github.com/ollama/ollama) | 2437e99 | 2026-12-16 | 190391 | MIT | 18/28/8/10 | 64 | 源码或文档可见 |
| 17 | [fivetran/great_expectations](https://github.com/fivetran/great_expectations) | 8af0e83 | 2026-12-15 | 11992 | Apache-2.0 | 28/12/15/9 | 64 | 源码或文档可见 |
| 18 | [temporalio/temporal](https://github.com/temporalio/temporal) | 6ceffa1 | 2026-12-16 | 25110 | MIT | 14/18/20/10 | 62 | 源码或文档可见 |
| 19 | [apitable/apitable](https://github.com/apitable/apitable) | c9255a7 | 2026-09-06 | 15693 | AGPL-3.0 | 30/14/10/6 | 60 | 源码或文档可见 |
| 20 | [BlueSkyXN/XTF](https://github.com/BlueSkyXN/XTF) | fc26633 | 2026-09-11 | 36 | GPL-3.0 | 33/10/8/6 | 57 | 源码或文档可见 |

### 试跑结果
- LangGraph：实测通过（trials/t1_out.json，7 个 checkpoint，0.011 s，退回 C2 只重跑 C2）
- instructor：实测受限（Schema 校验本地通过，真实 LLM 调用缺 Key）
- n8n：实测受限（npm 2.50.14 可见，无 Docker 未启动）
- frictionless：实测通过（trials/t3_out.json，4 套模板 29 行 0 错误，坏样例 6 处 4 类）

#### #01 langchain-ai/langgraph
- 核心机制：StateGraph 有状态图 + Checkpointer 每步存档 + interrupt() 人工闸门，Command(resume) 从断点续跑
- 可借用：人工退回只重跑被退回的字段段落：本机实测 C2 被退回后仅 C2 regen=true，C1/C3 保持原值
- 位置与调度：客户端：Python 进程 / 推理：任意 LLM 节点（本测用确定性桩） / 交接：interrupt 负载 / 存储：InMemorySaver（可换 SQLite/Postgres）
- 证据：trials/t1_langgraph.py → t1_out.json：7 个 checkpoint、interrupt_seen=true、0.011s
- 图：diagrams/repo-01.svg
- 试跑：`python3 -m venv v && v/bin/pip install langgraph && v/bin/python trials/t1_langgraph.py  # 通过条件：log 含 human_reject:C2 且 regen_flags 仅 C2 为 true`

#### #02 567-labs/instructor
- 核心机制：用 Pydantic 模型约束 LLM 输出，校验失败时把错误信息回灌模型重试（max_retries），支持 OpenAI/Anthropic/Ollama 等 provider
- 可借用：把「防呆字段」写成 Pydantic 规则（必须至少 1 个必填 checkbox 闸门、风险成本≥0），模型输出不合规就自动重试
- 位置与调度：客户端：Python / 推理：远程 API 或本地 Ollama（from_provider 切换） / 交接：ValidationError 文本 / 存储：调用方自管
- 证据：trials/t2_instructor_schema.py：Schema 与 2 条错误消息本地通过；LLM 调用因无 API Key、无 Ollama 未执行
- 图：diagrams/repo-02.svg
- 试跑：`pip install instructor && export OPENAI_API_KEY=... && python trials/t2_instructor_schema.py  # 再把 good/bad 替换为 instructor.from_provider('openai/gpt-4o-mini').create(response_model=Template, max_retries=2)；通过条件：返回对象通过 Template 校验`

#### #03 n8n-io/n8n
- 核心机制：可视化节点工作流 + 执行记录（Executions）+ 节点级 Retry On Fail / Error Workflow；有飞书外的 Notion、HTTP、AI Agent 节点
- 可借用：Error Workflow：任何节点失败都转入同一条「异常通知 + 人工处理」流程，适合把模型超时统一收口
- 位置与调度：客户端：浏览器编辑器 / 推理：AI Agent 节点调远程或本地模型 / 交接：Wait 节点 + Webhook 人工确认 / 存储：SQLite 或 Postgres
- 证据：npm registry 可见 n8n@2.50.14；本机无 Docker、未启动服务
- 图：diagrams/repo-03.svg
- 试跑：`npx n8n@2.50.14  # 或 docker run -it --rm -p 5678:5678 n8nio/n8n ；通过条件：localhost:5678 可打开，导入含 Error Trigger 的工作流后，手动让 HTTP 节点超时能触发 Error Workflow`

#### #04 langgenius/dify
- 核心机制：Workflow/Chatflow 画布，节点含 LLM、代码、条件分支、迭代；模型供应商可同时接远程 API 与本地 Ollama/Xinference
- 可借用：节点级「失败分支 / 默认值」配置：模型超时走默认输出，不让整条流挂掉
- 位置与调度：客户端：Web 控制台 / 推理：多 provider / 交接：Human Input（以官方文档为准）/ 存储：Postgres + 向量库
- 证据：README 与 docker/ 目录可见；需 Docker Compose，本机无 Docker 未运行
- 图：diagrams/repo-04.svg
- 试跑：`git clone https://github.com/langgenius/dify && cd dify/docker && cp .env.example .env && docker compose up -d  # 通过条件：localhost/install 可初始化`

#### #05 makenotion/notion-mcp-server
- 核心机制：Notion 官方 MCP Server，把 Notion API（建页面、建数据库、写属性）暴露为 MCP 工具
- 可借用：让 AI 客户端直接按 Table Schema 建 Notion 数据库，属性类型一次写对，免去手动配置
- 位置与调度：客户端：Cursor/Claude 等 MCP 客户端 / 推理：客户端所连模型 / 交接：MCP tool call / 存储：Notion 工作区
- 证据：npm registry 可见 @notionhq/notion-mcp-server@2.6.2；需 Notion Integration Token，未实测
- 图：diagrams/repo-05.svg
- 试跑：`NOTION_TOKEN=ntn_xxx npx -y @notionhq/notion-mcp-server  # 通过条件：MCP 客户端列出工具，调用建库后 Notion 中出现 Status/Number/Formula 属性`

#### #06 larksuite/lark-openapi-mcp
- 核心机制：飞书官方 OpenAPI MCP：把多维表格（bitable）建表、增删字段、写记录等接口暴露为工具
- 可借用：与飞书多维表格直连：同一份字段定义直接生成单选/数字/日期/公式字段
- 位置与调度：客户端：MCP 客户端 / 推理：客户端所连模型 / 交接：tool call / 存储：飞书云端多维表格
- 证据：npm 可见 @larksuiteoapi/lark-mcp@0.5.1；默认分支最近提交 2025-08-14（维护分下调）；需飞书 App ID/Secret，未实测
- 图：diagrams/repo-06.svg
- 试跑：`npx -y @larksuiteoapi/lark-mcp mcp -a <app_id> -s <app_secret>  # 通过条件：调用 bitable 建表工具后飞书中出现对应字段`

#### #07 pydantic/pydantic-ai
- 核心机制：类型安全的 Agent 框架：output_type 结构化输出、FallbackModel 模型回退、依赖注入
- 可借用：FallbackModel：远程模型超时自动换下一个（可以是本地模型），比手写 try/except 更清楚
- 位置与调度：客户端：Python / 推理：多 provider + FallbackModel / 交接：结构化 output / 存储：调用方
- 证据：README/文档可见，未实测（需模型 Key）
- 图：diagrams/repo-07.svg
- 试跑：`pip install pydantic-ai && python -c "from pydantic_ai.models.fallback import FallbackModel; print('ok')"  # 通过条件：导入成功，再配两个模型验证回退`

#### #08 frictionlessdata/frictionless-py
- 核心机制：Table Schema：字段类型、required/unique/enum/minimum/pattern 约束 + 主键，validate 给出逐格错误报告
- 可借用：把模板的「防呆规则」写成机器可校验的 schema，发货前自动跑一遍，坏行直接定位到格
- 位置与调度：客户端：CLI/Python，全本地 / 推理：无 / 交接：validation report / 存储：CSV + schema JSON
- 证据：trials/t3_template_pack.py：4 套模板 29 行全部 valid；坏样例抓到 constraint/type/unique/primary-key 4 类 6 处错误
- 图：diagrams/repo-08.svg
- 试跑：`pip install frictionless && python trials/t3_template_pack.py  # 通过条件：4 个场景 valid=true，_bad_example valid=false 且含 4 类错误`

#### #09 promptfoo/promptfoo
- 核心机制：YAML 写测试用例与断言，对多个模型/提示批量跑 Eval，支持红队
- 可借用：给「漏项检测」建 Eval：已知漏项样本必须被检出，作为每次改提示词后的回归门槛
- 位置与调度：客户端：CLI + 本地 Web 报告 / 推理：远程与本地 provider / 交接：断言结果 / 存储：本地 ~/.promptfoo
- 证据：README 可见；需模型 Key，未实测
- 图：diagrams/repo-09.svg
- 试跑：`npx promptfoo@latest init && npx promptfoo@latest eval  # 通过条件：每条已知漏项用例 assert 通过`

#### #10 teableio/teable
- 核心机制：基于 Postgres 的开源多维表格，字段类型/公式/视图与飞书多维表格接近，可自托管
- 可借用：用作「不依赖飞书账号」的演示环境：买家不会用飞书时给可视化备选
- 位置与调度：客户端：浏览器 / 推理：内置 AI 字段（可选）/ 交接：API / 存储：Postgres
- 证据：README 可见；需 Docker，未运行
- 图：diagrams/repo-10.svg
- 试跑：`参照仓库 README 的 docker compose 自托管段落启动  # 通过条件：能导入 samples/template-pack/renovation.csv 并新建公式字段`

#### #11 BerriAI/litellm
- 核心机制：统一网关：100+ 模型统一成 OpenAI 格式，带 timeout、fallbacks、重试与成本记录
- 可借用：router 的 fallbacks + timeout：远程超时自动落到本地 Ollama，并记账
- 位置与调度：客户端：任意 OpenAI SDK / 推理：远程+本地 / 交接：HTTP / 存储：可选 Postgres 记录
- 证据：README 可见；未实测
- 图：diagrams/repo-11.svg
- 试跑：`pip install 'litellm[proxy]' && litellm --model ollama/qwen2.5  # 通过条件：:4000 返回 OpenAI 格式响应`

#### #12 crewAIInc/crewAI
- 核心机制：角色化多 Agent（Agent/Task/Crew）+ Flow 事件编排，可接本地与远程模型
- 可借用：拆「条款抽取员 / 防呆审查员 / 平台导出员」三角色，审查员专门找漏项
- 位置与调度：客户端：Python / 推理：多 provider / 交接：Task 输出 / 存储：本地记忆可选
- 证据：README 可见；未实测
- 图：diagrams/repo-12.svg
- 试跑：`pip install crewai && crewai create crew d06  # 通过条件：crewai run 完成 3 个 Task 并输出字段表`

#### #13 baserow/baserow
- 核心机制：开源无代码数据库，字段/公式/表单/自动化，可自托管
- 可借用：表单视图收集买家反馈：哪一行没看懂 → 直接回流到模板迭代
- 位置与调度：客户端：浏览器 / 推理：AI 字段可接模型 / 交接：Webhook / 存储：Postgres
- 证据：README 可见；需 Docker，未运行
- 图：diagrams/repo-13.svg
- 试跑：`docker run -v baserow_data:/baserow/data -p 80:80 baserow/baserow:latest  # 通过条件：可导入 CSV`

#### #14 leemysw/feishu-docx
- 核心机制：飞书文档/表格/多维表格 ↔ Markdown 双向导出写入，CLI/TUI，OAuth 2.0
- 可借用：把飞书模板导出为 Markdown 存进 Git，做版本对比（模板更新日志的来源）
- 位置与调度：客户端：CLI/TUI / 推理：无（为 Agent 提供读写）/ 交接：Markdown 文件 / 存储：本地 + 飞书
- 证据：README 可见；需飞书应用授权，未实测
- 图：diagrams/repo-14.svg
- 试跑：`git clone https://github.com/leemysw/feishu-docx && 按 README 安装 CLI  # 通过条件：授权后能导出一张多维表格为 Markdown`

#### #15 nocodb/nocodb
- 核心机制：把 MySQL/Postgres/SQLite 变成表格界面，含 Kanban/Gallery/Form 视图与 REST API
- 可借用：用 SQLite 单文件给买家离线备份一份同结构表格
- 位置与调度：客户端：浏览器 / 推理：无 / 交接：REST API / 存储：SQLite/PG
- 证据：README 可见；未运行
- 图：diagrams/repo-15.svg
- 试跑：`docker run -d -p 8080:8080 nocodb/nocodb:latest  # 通过条件：导入 CSV 后看板视图按 status 分组`

#### #16 ollama/ollama
- 核心机制：本地运行开源模型，提供 OpenAI 兼容接口
- 可借用：作为远程超时后的本地兜底与敏感条款（合同、证件）的本地处理
- 位置与调度：客户端：CLI/HTTP / 推理：本机 GPU/CPU / 交接：HTTP / 存储：本地模型文件
- 证据：本机未安装；未实测
- 图：diagrams/repo-16.svg
- 试跑：`curl -fsSL https://ollama.com/install.sh | sh && ollama run qwen2.5:7b  # 通过条件：curl localhost:11434/api/tags 返回模型列表`

#### #17 fivetran/great_expectations
- 核心机制：Expectation Suite 声明式数据断言 + Data Docs 报告（仓库由 great-expectations 组织迁到 fivetran，旧地址重定向）
- 可借用：Data Docs 式「校验报告页」：每次模板更新附一份可读的校验结果给买家
- 位置与调度：客户端：Python / 推理：无 / 交接：Checkpoint 结果 / 存储：本地文件或云
- 证据：listCommits 可见 8af0e83；未实测
- 图：diagrams/repo-17.svg
- 试跑：`pip install great_expectations  # 通过条件：对 renovation.csv 建 expect_column_values_to_be_in_set(status) 并通过`

#### #18 temporalio/temporal
- 核心机制：持久化执行：工作流每一步事件溯源，进程崩溃后从历史重放继续，Activity 自带超时与重试策略
- 可借用：StartToCloseTimeout + RetryPolicy 的分层超时概念，用来定义「模型超时」分支的标准
- 位置与调度：客户端：SDK / 推理：Activity 内调用模型 / 交接：Signal（人工） / 存储：持久化后端
- 证据：README 可见；未运行
- 图：diagrams/repo-18.svg
- 试跑：`temporal server start-dev  # （需先安装 temporal CLI）通过条件：Web UI :8233 可见示例工作流历史`

#### #19 apitable/apitable
- 核心机制：API 优先的开源多维表格，支持嵌入与 REST API
- 可借用：参考其「字段类型 → API 结构」的设计做平台无关的中间格式
- 位置与调度：客户端：浏览器 / 推理：无 / 交接：REST / 存储：MySQL 等
- 证据：README 可见；最近提交 2026-09-06；未运行
- 图：diagrams/repo-19.svg
- 试跑：`参照 README 的 docker compose 一键安装段落  # 通过条件：可通过 API 建表`

#### #20 BlueSkyXN/XTF
- 核心机制：本地 XLSX/CSV 同步到飞书多维表格与电子表格（作者原 Feishu-Bitable-Python-API 已停更并指向此仓库）
- 可借用：Excel 版模板一键上飞书：一份源文件，两种交付
- 位置与调度：客户端：本地 Python / 推理：无 / 交接：飞书 OpenAPI / 存储：飞书云端
- 证据：README 可见；需飞书应用凭证，未实测；GPL-3.0 不宜直接打包进售卖物
- 图：diagrams/repo-20.svg
- 试跑：`git clone https://github.com/BlueSkyXN/XTF && 按 README 配置 app_id/app_secret 后同步 renovation.csv  # 通过条件：飞书中出现 8 行记录`

最值得移植：LangGraph checkpoint + interrupt 人工闸门（退回只重跑被退回段）。三分支总图：diagrams/branch-flows.svg。

## 04 全球防呆样本
手术室、驾驶舱、汽车工厂、SRE 值班室——他们不靠记性，靠外部化的检查单、闸门和复盘。

### WHO 手术安全核查表（医疗 · 2009）
- 关键数字：11.0% → 7.0% — 住院并发症发生率 · 8 家医院 7,688 例
- 19 项，卡在 3 个时点：麻醉前、切皮前、离开手术室前。
- 死亡 1.5% → 0.8%，并发症 11.0% → 7.0%（前后对照，不是随机试验）。
- 有效的不只是清单，是三个时点把团队按了暂停键。
- 对应这张表：开工前 / 隐蔽前 / 付款前，各设一次「暂停核对」。
- 来源：Haynes et al., NEJM 2009 · PMID 19144931 (https://pubmed.ncbi.nlm.nih.gov/19144931/)

### 飞行检查单（航空 · 1935）
- 关键数字：1935 — 一次坠毁，让检查单成为航空标准
- 1935-10-30，波音 Model 299 因未解锁升降舵 / 方向舵锁坠毁。
- 调查没有发现机械故障：飞机太复杂，一个人记不住所有步骤。
- 随后出现分阶段飞行检查单：起飞、巡航、降落前、降落后。
- 对应这张表：把「记得做」变成「照着念」；READ-DO 与 DO-CONFIRM 分开。
- 来源：Atul Gawande · The Checklist (The New Yorker, 2007) (https://www.newyorker.com/magazine/2007/12/10/the-checklist)

### FMEA 失效模式分析（工程 · 1949）
- 关键数字：RPN = S × O × D — 严重度 × 发生频度 × 探测难度
- 1949 年美军 MIL-P-1629；1960 年代用于 Apollo 计划。
- 1970 年代进入汽车业；1993 年 AIAG 发布统一手册；2019 年 AIAG-VDA 用 Action Priority 替代 RPN。
- RPN 只是启发式排序：严重度高必须单独处理，不能被总分掩盖。
- 对应这张表：risk_cost_cny 按失败代价排序；金额是示意估算，不冒充精算。
- 来源：AIAG FMEA / SAE J1739 (https://www.aiag.org/quality/automotive-core-tools/fmea)

### Poka-Yoke 防呆（制造 · 1960s）
- 关键数字：错误做不出来 — 不是提醒小心，是让错误动作无法完成
- 新乡重夫在丰田体系内提出；最初叫 baka-yoke，后改为 poka-yoke。
- 1961 年山田电机：少放一个弹簧，托盘里就多一个，立刻看见。
- 两类：预防（做不出来）与检测（立刻发现）。
- 对应这张表：闸门未完成，下一阶段的状态就选不了。
- 来源：Lean Enterprise Institute · Poka-Yoke (https://www.lean.org/lexicon-terms/poka-yoke/)

### 无责复盘 Postmortem（软件 · SRE）
- 关键数字：written record — 把事故写成可复用的组织记忆
- 记录影响、时间线、根因、行动项；复盘对事不对人。
- 无责不等于无结果：行动项必须有负责人和截止日期。
- 每次翻车都应该变成新的检查项或回归测试用例。
- 对应这张表：买家每翻一次车，模板里就多一条已知漏项。
- 来源：Google SRE Book · Postmortem Culture (https://sre.google/sre-book/postmortem-culture/)

### Swiss Cheese Model（系统安全 · 1990）
- 关键数字：多层防线 — 事故不是单点失败，是多层漏洞对齐
- James Reason：主动失误 + 潜伏条件，穿透一层层防线。
- 只有当各层漏洞在同一时刻对齐，事故才发生。
- 不是追责某个人，而是把每一层的洞补上。
- 对应这张表：合同、现场、验收三层，各设一道闸门。
- 来源：Reason 2000 · BMJ 320:768–770 · PMID 10720363 (https://pubmed.ncbi.nlm.nih.gov/10720363/)

## 05 漏项检测器
交互式防呆流程表：4 个场景切换、勾选实时计算遗漏风险成本、最该先补的 3 项、三平台字段结构、CSV 下载。数据全部在本地 JS 中计算，金额为示意估算。

## 06 第一性原理 7 问
问题：一张「可照抄」的高试错流程表，凭什么值 39.9–79 元，而通用表只值 3.43 元？

| 问题 | 回答 |
|---|---|
| 1 惯例与真相 | 照搬惯例：按时间顺序排步骤、用颜色表示进度、卖「大而全」合集。只是历史习惯：表格必须在 Excel 里、必须配视频教程。客观约束只有一条：损失发生在「漏做的那一步」，所以结构应按失败代价排，而不是按时间排。 |
| 2 基础单元与成本 | 基础单元＝检查项×（证据字段+闸门规则+风险成本）。基础成本＝收集一手条款 + 结构化 + 三平台适配，机器时间可忽略（本机 4 套 29 行生成+校验 0.16 s）。溢价来自「已经有人帮你踩过坑」的信任，不来自表格本身。 |
| 3 需求是谁的 | 是「第一次做、做错很贵」的人。原始问题（漏项和顺序错）依然存在。可直接删：装饰性封面、超过 3 个的视图、讲表格操作的长视频。先删再优化，最后才上自动化（MCP 直建表）。 |
| 4 规模极大时 | 如果卖 10 万份，问题变成「条款会过期、平台字段会变」。从零重做：只维护一份 schema + 条款库，三平台版本都由脚本生成，每次更新跑校验和漏项测试。 |
| 5 护城河 | 静态表格一天就能被抄。能留下来的是：漏项测试集、条款出处库、更新节奏、买家反馈回流。对手抄走 v1，你在发 v3 和更新日志。 |
| 6 赚钱还是创造价值 | 目标是减少真实损失，赚钱是结果。最坏结果：7 天 0 成交，损失约 10–15 小时。能接受。不愿面对的坏消息：买家可能更想要「有人帮我看」的服务而不是表格；你在装修领域不是专家，需要条款出处来补可信度。沉没成本：前 5 个方向的建站时间不应影响本方向的止损判断。 |
| 7 砍掉 30% 冗余 | 砍：多余视图、泛场景合集、长教程、自研平台。驱动力：把设计里的「状态与反馈」能力换成可卖的结构化产品，并为 HMI 作品集积累「状态机+防呆」的案例。危机处理：平台规则变动时，先下架争议内容，保留 schema 与条款库，换渠道发布。 |

### 结论与行动

1. 首发只做「装修开工前 30 天」一张表，三平台同源生成。
2. 本周写完 10 条已知漏项用例和条款出处表，再开始做截图。
3. 上架草稿交给本人确认；7 天按成功线/止损线（建议值）判定。


## 07 7 天验证（建议值，不是市场数据）
- 成功线：7 天咨询 ≥ 10 且成交 ≥ 3。
- 止损线：7 天咨询 < 3，或首批买家提问 > 2 次 / 单。
- 价格对照：同类样本 39.9 / 79 / 69 元（第三方榜单累计已售 ≈1.7 万 / 5,565 / 1,616）；通用 Excel 模板中位 3.43 元作对照；建议首发 29.9–39.9 元。
- 7 天 0 成交的最坏结果：损失约 10–15 小时，可接受。

## 08 100 倍能力提升分析（未改代码）
对象：模板生产与校验链路。目标能力：每周可交付的「已校验」模板数，同时漏项检出率不下降。

### 真实运行数据（本机）

| 环节 | 实测/估算 | 来源 |
|---|---|---|
| 4 场景 29 行 CSV 生成 + frictionless 校验 | 0.16 s | trials/t3_out.json（实测） |
| LangGraph 生成→退回→重跑→批准全流程（桩模型） | 0.011 s，7 个 checkpoint | trials/t1_out.json（实测） |
| 坏样例错误定位 | 6 处错误，精确到行和字段 | trials/t3_out.json（实测） |
| 人工收集条款与核对出处 | 每场景约 4–8 h | 推断，待计时验证 |
| 三平台手动建字段与截图 | 每场景约 2–3 h | 推断，待计时验证 |

结论：机器环节已经是毫秒级，瓶颈 99% 在人工。要提升 100 倍，不是让代码更快，而是删掉或复用人工步骤。

| 方案 | 第一性依据 | 预计收益 | 验证方法 |
|---|---|---|---|
| A 单一来源：一份 Table Schema 生成三平台 | 三平台字段本质相同，只是名字不同 | 手工建字段 2–3 h → 约 5 min（≈30×） | 计时 3 次取中位；导入后字段类型逐一比对 |
| B 防呆原子库：付款节点、签字验收、证据拍照等跨场景复用 | 4 个场景中约 1/3 行是同类结构（本站数据：资金/验收/合同类 15/29 行） | 新场景人工量减少约 40–50% | 新场景从原子库起步，记录新增行占比 |
| C 只审差异：AI 起草 + 校验通过后，人只看被 Eval 标出的行 | 人工全量审核是最大耗时 | 审核 1 h → 10–15 min（≈5×） | 对比全量审与差异审的漏项检出率，不得下降 |
| D 漏项测试集做回归 | 每次改动都手工回看不可持续 | 回看时间趋近 0 | CI 中跑 frictionless + 漏项用例 |

A×B×C 叠加的估算：约 30 × 2 × 5 ≈ 300 倍（理论上限，推断）。保守取 100 倍作为目标，需用实际计时日志验证。资源不增加：全部为本地脚本与已有免费工具。

> 没有改动任何代码；以上方案待本人确认后再实施。


## 09 20 项风险

| # | 风险 | 做法 | 检测信号 |
|---|---|---|---|
| 1 | 信息过载型分析瘫痪 | 方向 06 不再收集更多竞品，只用已有 3 个样本 | 每天记录「新增调研时长」，>30 min 触发提醒 |
| 2 | 完美主义作品集陷阱 | 首发只做 1 张装修表 v1 | 发布日写死在 README，过期即上架草稿 |
| 3 | 城市选择过度优化 | 与本方向无关；HMI 投递按原计划成都/重庆同投 | 每周投递数≥10 |
| 4 | 薪酬锚定过高 | 副业定价同理：先 29.9–39.9 建议价验证 | 7 天成交<3 再调价 |
| 5 | 沉没成本绑定游戏经验 | 作品集里把本方向写成「防呆状态机设计」案例，而不是游戏转型 | 简历首屏是否出现「游戏转」字样 |
| 6 | 全有或全无 | 副业不需要替代主业，月入 300 元也算验证通过 | 按周记录收入，不按「能否辞职」评价 |
| 7 | 工具跳跃症 | 只用飞书多维表格首发，Notion/Excel 由脚本生成 | 本月新增工具数=0 |
| 8 | 确认偏误 | 主动记录不利证据：与背景相关的选题无直接成交样本 | 每周写 1 条反面证据 |
| 9 | 并行项目分散 | 本方向限 7 天、每天 ≤1.5 h，不挤占 HMI 主线 | 时间日志中本方向占比 ≤25% |
| 10 | 外部验证依赖 | 用咨询数/成交数代替「感觉准备好了」 | 7 天后看数字，不看完成度 |
| 11 | 年龄焦虑放大 | 以 90 天为单位看副业与求职进展 | 90 天复盘表 |
| 12 | 低估量产与组织经验 | 把「跨部门上线」模板当成了解车企流程的入口：评审、冻结、回滚 | 面试能讲出 1 个上线流程闸门 |
| 13 | FOMO | 新方向先进入「下周再看」清单 | 清单项是否在当周被启动 |
| 14 | 短期可量化 vs 长期积累 | 每天 1 个不可见动作：补 1 条条款出处或 1 条漏项用例 | 条款库条数周增长 |
| 15 | 自我叙事固化 | 标题用问题导向：「怎样让漏做的那一步无法被忽略」 | 标题审查 |
| 16 | 风险规避伪装成准备 | 硬指标：1 张表 + 10 条漏项用例 + 4 张截图 = 可上架草稿 | 达标当天提交草稿给本人 |
| 17 | 比较对象错位 | 对标卖 39.9–79 元垂直表格的个人卖家，不对标 SaaS 公司 | 对标清单只含个人卖家 |
| 18 | AI 能力高估 | AI 只起草；每条条款需人工回指出处 | 无出处条目占比 ≤20% 且标「经验项」 |
| 19 | 目标漂移 | 一句话目标：7 天验证装修表能否成交 3 单 | 每次新增功能先对照这句话 |
| 20 | 负面自我对话循环 | 「还没准备好」→ 立刻做 1 个最小动作：补 1 行、截 1 张图 | 动作日志 |

## 10 思维模型

| # | 模型 | 落点 | 核对 |
|---|---|---|---|
| 1 | 第一性原理 | 损失发生在漏做的那一步 → 按失败代价排结构 | ✔ 已用于 7 问 |
| 2 | 系统思维 | 条款库→schema→三平台→买家反馈→条款库，形成回路 | ✔ 方案 A/B |
| 3 | 概率思维 | 成功线/止损线是概率判断，不是保证 | ✔ 7 天验证 |
| 4 | 复利思维 | 条款库与漏项集越用越厚；单张表是一次性收益 | ✔ 护城河 |
| 5 | 逆向思维 | 先列「怎样让买家装修翻车」，再倒推检查项 | ✔ FMEA |
| 6 | 二阶思维 | 免费送表引流 → 拉低品类价格带 → 伤害自己 | ✔ 不做低于 9.9 元 |
| 7 | 机会成本 | 每天 1.5 h 的上限保护 HMI 主线 | ✔ 风险 9 |
| 8 | 边际思维 | 第 9 个视图的边际价值≈0，第 1 个闸门价值最高 | ✔ 砍冗余 |
| 9 | 均值回归 | 1.7 万已售是头部样本，新店不能按此预期 | ✔ 证据口径 |
| 10 | 帕累托 80/20 | 约 20% 的检查项（防水、付款节点、合同增项）占大部分风险成本 | ✔ 生成器排序 |
| 11 | 奥卡姆剃刀 | 卖不动先怀疑标题与封面，再怀疑品类 | ✔ 复盘顺序 |
| 12 | 证实偏差 | 与背景相关的选题没有成交证据，必须写出来 | ✔ 已标注 |
| 13 | 认知偏误清单 | 损失厌恶：用「漏项可能损失 X 元」比「省心」更能触发 | ✔ 生成器文案 |
| 14 | 峰终定律 | 买家第一次打开就看到红色风险总额（峰），最后看到全部变绿（终） | ✔ 交互设计 |
| 15 | 福格行为模型 | 触发=开工前30天；能力=复制链接即用；动机=怕返工 | ✔ 受众 |
| 16 | 地图≠疆域 | 表格是地图，现场才是疆域：证据字段要求拍照 | ✔ 证据字段 |
| 17 | 能力圈 | 装修不是你的专业 → 用条款出处与规范补可信度 | ✔ 依据字段 |
| 18 | 囚徒困境 | 卖家互相压价至 3 元带；用更新服务而不是价格竞争 | ✔ 定价 |
| 19 | 代理问题 | 施工方与业主目标不一致 → 付款节点闸门 | ✔ 闸门设计 |
| 20 | 反脆弱 | 每次买家翻车反馈都变成新的漏项用例，模板越用越强 | ✔ 回流机制 |

补充模型：
- 防呆 Poka-Yoke：让错误无法发生：闸门未完成，下一阶段状态不可选
- 检查清单革命（Gawande）：区分 READ-DO 与 DO-CONFIRM；每张清单 5–9 项、60 秒内能过完
- FMEA / RPN：严重度×频度×探测度排序，决定哪几行标红
- 瑞士奶酪模型：事故是多层防线的洞对齐：合同、现场、验收三层各设一道
- 事前验尸 Pre-mortem：假设三个月后买家差评，倒推原因写进 FAQ
- Jobs-to-be-Done：买家雇用这张表的任务是「不被坑」，不是「做表格」

## 11 迭代记录
共 10 轮，原始记录见 iterations/ROUND_LOG.md。

- R1 视觉基调与布局：行内类改名为 .top，只保留浅朱砂底色；阶段列加宽到 86px。整体沿用象牙纸 + 墨绿表头 + 朱砂警示，不使用紫蓝渐变、毛玻璃或发光效果。（检查：screenshots/r1-home.png 人工比对；grep styles.css 中 purple/violet/neon/backdrop-filter/glow → 冲突已修复；CSS 中 AI 风关键词 0 个）
- R2 文案去套话：改成「负面自我对话循环」；全站保持短句和具体数字，凡是推断都标「推断」或「建议值」。（检查：python 正则扫描 index.html 正文（不含 SVG） → 命中 0 处）
- R3 可读性与对比度：次要文字定为 #5d625b，表头序号用 #cfe0d6，偶数行底色调浅到 45% 透明。（检查：WCAG 对比度计算 8 组颜色 → 全部 ≥4.5:1（最低 5.15，muted/偶数行））
- R4 移动端：≤860px 时数字卡改为纵向排列；生成器隐藏阶段列，表格放进可横向滚动的容器。（检查：Chrome headless 390×2600 截图复看 → 数字卡单列，正文无横向溢出（表格容器内滚动除外））
- R5 资源完整性与真实感：生成 ROUND_LOG.md；3 张图都加「示意图（AI 生成）」图注，并用 base64 JS 兜底，防止 Pages 上的 jpg 加载失败；末页统一写证据口径。（检查：21 个 SVG 做 XML 解析、本地引用存在性、锚点、img alt 检查 → SVG 解析失败 0；缺失引用 0（生成后）；悬空锚点 0；无 alt 的图片 0）
- R6 苹果式叙事与信息架构：参考 appleslides.com 的深色舞台、圆角卡片和侧栏目录，重排为 10 个「幻灯片」：首屏直接给风险总额与检测器入口；生成器升为第 1 节；新增全球样本、7 天验证；深色页与两段浅色数据页交替。（检查：Playwright 1440×1000 与 390×844 截图；页面 scrollHeight / scrollWidth 检查 → 单页 10 节；1440 宽无横向溢出（1440/1440）；首屏含主标题、两枚 CTA、3 个数据卡与 1 张图卡）
- R7 图像化与速读：检测器做成浅色 app 窗口（清单 + 风险大数 + 圆环 + 风险构成条 + 先补 3 项 + CSV + 三平台字段表）；三分支改为可播放 SVG；20 个仓库各有一张深色四段结构图；新增 WHO / 航空 / FMEA / Poka-Yoke / SRE / Swiss Cheese 6 张带原创示意图的样本卡；新增 7 天判定尺与价格条形图。（检查：逐节截图（1440 与 390）；检查每节是否有一个结论型数字或图形；所有 AI 示意图保留「示意图（AI 生成）」图注 → 9 个内容节均有图形/图表锚点；长文与逐项细节收进 details；6 个全球样本均配自绘示意与来源链接）
- R8 交互与动效细节：勾选改为原位更新，焦点留在原 checkbox；分段控件用 transform 滑动指示；风险数字用 rAF 滚动 420ms；SVG 边用 pathLength=1 + stroke-dashoffset 绘制；逐步播放 680ms/步、可停止；新增仓库筛选、复制指令、键盘左右键切换 tab；全站仅动 transform / opacity / stroke-dashoffset，prefers-reduced-motion 直接到终态。（检查：Playwright 交互测试：勾选 / 重置 / 切场景 / 三平台 / 下载 CSV / 三分支 / 逐步播放 / 筛选 / 复制 / 备忘 tab / 滚动高亮 / 减弱动效 → 全部通过；勾选后 activeElement 仍在 checkbox；减弱动效下风险即时更新、分支直接显示全路径；无 console / pageerror / 资源失败）
- R9 50 个设计参考与去 AI 味：用 GitHub GraphQL 扫描 50 个高星设计规范/组件/动效/数据项目，落在 samples/design-references.json；只留 6 条可执行规则；改用系统字体、深色中性底 + Apple 系统色；去掉渐变球、发光、自动轮播；文案改为短句 + 具体数字，补齐 RPN 被 AP 替代、WHO 为前后对照等限定。（检查：正则审计 styles.css 与 index.html；检查内外部链接 / 锚点；对关键前景/背景色做 WCAG 对比度计算 → transition: all 声明 0 条；紫蓝渐变 0 处；外链字体 0 个；自动轮播 0 个；50 个参考项目可展开核对）
- R10 移动端、触控与资源完整性：移动端改用顶部品牌条 + 横向章节胶囊；首屏 CTA 全宽；检测器单列；三分支 SVG 保留横向滑动并加提示；移动端 tab / 筛选 / 复制 / 导航按钮统一放大到 ≥40–44px；图卡与字段表在容器内滚动。（检查：Playwright 390×844 全节截图、scrollWidth / clientWidth、按钮高度与横向溢出检查；本地引用存在性、SVG XML 解析、img alt、空链接检查 → 390 宽下 scrollWidth=clientWidth=390；无 JS 错误；img 无 alt 0；空链接 0；按钮无可访问名称 0；50 个参考项与 20 张仓库图全部加载）

## 12 设计校准：50 个 GitHub 高星设计项目 → 6 条规则

- 参考仓库：samples/design-references.json（2026-12-17 通过 GitHub GraphQL API 扫描，星标为当时数值）
- 规则：只动 transform/opacity；圆角同心 + 清楚边框；状态不只靠颜色；键盘与触控优先；图像必须带信息；动效有节制且可关闭。
- 实现检查：0 个 transition: all 声明；0 个紫蓝渐变；0 个自动轮播；0 个无标签图标按钮；0 个外部字体依赖。
- 参考 appleslides.com 的深色舞台、圆角卡片、侧栏目录和大幅图卡；不使用 Apple 商标或受版权保护的幻灯片图片。

## 13 价值、有效性与数据口径

### 这个网站的价值

- 把方向 06 从「卖表格」改写成「卖经过校验的防呆结构」，并给出可执行的 7 天验证方法。
- 提供一套能直接下载的模板包（4 场景 CSV + schema + 三平台映射）和可复跑的校验脚本。
- 为 HMI 作品集提供一个「状态机 + 防呆 + 异常分支」的完整案例素材。

### 有效性怎么验证

| 要验证什么 | 指标 | 数据从哪里来 | 当前状态 |
|---|---|---|---|
| 模板结构是否可靠 | frictionless 0 错误；坏样例被拦下 | trials/t3_out.json | 已实测 |
| 异常分支是否可恢复 | 超时 fallback、退回只重跑一段 | trials/t1_out.json | 已实测（桩模型） |
| 漏项检测是否有用 | 已知漏项集检出率 = 100% | evals/known_misses（待本人补 10 条） | 未开始 |
| 买家是否愿意付费 | 7 天咨询数 / 成交数 / 退款数 | 平台后台（本人查看） | 未上架 |
| 买家是否真的用起来 | 首周勾选进度 ≥30% 的买家占比 | 买家授权分享（可选） | 未开始 |
| 三平台是否一致 | 导入后字段类型逐项对照截图 | 本人在飞书/Notion/Excel 中导入 | 未实测 |

### 必要性怎么判断

- 对照组：通用 Excel 模板中位 3.43 元（第三方榜单口径）。如果你的表卖不出高于 9.9 元，就说明「垂直+防呆」没有被买家感知，应止损。
- 止损线（建议值）：上架 7 天咨询 <3，或首批买家平均提问 >2 次/单。
- 成功线（建议值）：7 天咨询 ≥10 且成交 ≥3。以上都是建议值，不是已验证的市场数据。

### 证据口径

- 小红书数字均为第三方榜单「累计已售」，不是月销，也未核对评价与开店时长；标价×已售不能当收入。
- GitHub 数据取自 2026-12-17 03:45–03:50（上海时间）的 API 查询；Stars 会变化。
- 风险成本金额是示意估算（推断），用于排序与演示，不是理赔或市场数据。
- 页面中的照片为 AI 生成的示意图，不是真实现场；本站未包含视频。
