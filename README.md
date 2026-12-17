# sidebiz-06-high-stakes-workflow-templates

方向 06：高试错成本场景的「可照抄」防呆流程表（飞书多维表格 / Notion / Excel）静态站点。

- 线上地址：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/
- 视觉方向：Apple keynote / appleslides.com 式深色舞台 + 圆角 bento + 浅色数据卡；不引用外部字体或图片 CDN
- 首屏：漏项检测器（4 场景、实时风险总额、先补 3 项、CSV 下载、三平台字段表）
- 核心章节：三分支防呆流程、20 个 GitHub 项目核验、6 个全球防呆样本、7 天验证、第一性原理 7 问、百倍杠杆、操盘备忘、证据与设计口径
- 长文报告：`report.md`
- 模板包：`samples/template-pack/*.csv` + `samples/table-schema.json` + `samples/platform-mapping.json`
- 试跑脚本与输出：`trials/`（t1 LangGraph、t2 instructor 校验、t3 frictionless）
- 仓库核验数据：`samples/verified-repos.json`、`samples/ranked-repos.json`
- 全球样本数据：`samples/global-references.json`（WHO 手术安全核查表、航空检查单、FMEA、Poka-Yoke、SRE 复盘、Swiss Cheese）
- 设计参考数据：`samples/design-references.json`（50 个 GitHub 高星设计规范 / 组件 / 动效 / 数据项目，星标为 2026-12-17 扫描值）
- 迭代记录：`iterations/ROUND_LOG.md`、`iterations/rounds.json`

## 构建

```bash
python3 _gen_site.py
```

脚本会生成 `index.html`、`report.md`、`samples/ranked-repos.json`、`data.js` 和 `diagrams/*.svg`；`styles.css`、`app.js` 为手写静态资源，`assets-data-*.js` 为 3 张 AI 示意图的内嵌兜底。

## 发布

- GitHub Pages 来源：`gh-pages` 分支根目录，`.nojekyll`
- 修改后：先 `python3 _gen_site.py`，再把站点文件同步到 `gh-pages`，同时推送 `main`

不编造成交、价格或实测结果。风险成本金额是示意估算，照片是 AI 生成的示意图；所有推断与建议值都在页面上明确标注。
