# 10 轮去 AI 味迭代记录（方向 06）

初版 R1–R5：2026-12-17 03:55–04:05（上海时间）；二版 R6–R10：2026-12-17 23:10 起（上海时间），在同一构建会话中完成，每轮都有脚本或截图作为证据。
视觉：象牙纸 #f4efe3 + 墨绿表头 #1f4a3a + 朱砂警示 #b3341f，等宽数字，账本式虚线分隔。和前 5 个方向（游戏投影 / 暖石纸墨 / 米白赤陶 / 石墨钴蓝 / 钛黑琥珀）都不一样。

## R1 视觉基调与布局
- 发现：首版截图里，最该先补的 3 行套用了 .big 类，和风险总额的 .big 样式冲突，行内文字被放大成 44px 红字；阶段列 64px 太窄，「设计 · 合同」被折成三行。
- 改动：行内类改名为 .top，只保留浅朱砂底色；阶段列加宽到 86px。整体沿用象牙纸 + 墨绿表头 + 朱砂警示，不使用紫蓝渐变、毛玻璃或发光效果。
- 检查：screenshots/r1-home.png 人工比对；grep styles.css 中 purple/violet/neon/backdrop-filter/glow
- 结果：冲突已修复；CSS 中 AI 风关键词 0 个

## R2 文案去套话
- 发现：脚本扫描 21 个套话/表情词，正文命中 1 处「闭环」（风险 20 的标题）。
- 改动：改成「负面自我对话循环」；全站保持短句和具体数字，凡是推断都标「推断」或「建议值」。
- 检查：python 正则扫描 index.html 正文（不含 SVG）
- 结果：命中 0 处

## R3 可读性与对比度
- 发现：高密度账本表格最怕次要文字太淡；偶数行底色会进一步拉低对比度。
- 改动：次要文字定为 #5d625b，表头序号用 #cfe0d6，偶数行底色调浅到 45% 透明。
- 检查：WCAG 对比度计算 8 组颜色
- 结果：全部 ≥4.5:1（最低 5.15，muted/偶数行）

## R4 移动端
- 发现：390px 宽截图（screenshots/r4-mobile.png）中，首屏三个数字卡挤在一行，说明文字每行只剩 2–4 个字。
- 改动：≤860px 时数字卡改为纵向排列；生成器隐藏阶段列，表格放进可横向滚动的容器。
- 检查：Chrome headless 390×2600 截图复看
- 结果：数字卡单列，正文无横向溢出（表格容器内滚动除外）

## R5 资源完整性与真实感
- 发现：本地引用里 iterations/ROUND_LOG.md 还不存在；照片必须标明是 AI 生成的示意图，不能冒充现场照片。
- 改动：生成 ROUND_LOG.md；3 张图都加「示意图（AI 生成）」图注，并用 base64 JS 兜底，防止 Pages 上的 jpg 加载失败；末页统一写证据口径。
- 检查：21 个 SVG 做 XML 解析、本地引用存在性、锚点、img alt 检查
- 结果：SVG 解析失败 0；缺失引用 0（生成后）；悬空锚点 0；无 alt 的图片 0

## 部署约定
- 仓库：https://github.com/wulinjun007/sidebiz-06-high-stakes-workflow-templates（main + gh-pages）
- 没有创建自定义 Actions workflow，直接用 gh-pages 分支部署
- 线上地址：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/

## R6 苹果式叙事与信息架构（2026-12-17 二版）
- 发现：旧站是约 2.2 万像素高的研究报告，生成器排在第 5 节，首屏没有产品动作。
- 改动：参考 appleslides.com 的深色舞台、圆角卡片、侧栏目录；重排为 10 个幻灯片式章节，首屏直接给风险总额与检测器入口；新增全球样本与 7 天验证节；深色底 + 两段浅色数据页。
- 检查：Playwright 1440×1000 与 390×844 截图；scrollHeight / scrollWidth。
- 结果：10 节单页；1440 宽无横向溢出；首屏含主标题、两枚 CTA、3 个数据卡与 1 张图卡。

## R7 图像化与速读
- 发现：表格多、视觉锚点少；全球案例与 50 个设计参考缺位。
- 改动：检测器做成 app 窗口；三分支 SVG 可播放；20 个仓库配深色四段结构图；新增 6 张全球样本卡（WHO 三时点 / 航空检查单 / FMEA 量表 / Poka 锁定态 / SRE 时间线 / 奶酪防线）；新增 7 天判定尺与价格条形图。
- 检查：逐节截图；图表与文字结论一致性。
- 结果：9 个内容节均有图形/图表锚点；深度内容收进 details；AI 示意图保留标注。

## R8 交互与动效细节
- 发现：勾选重建列表导致焦点丢失；分段标签无滑动指示；仓库无筛选；动效缺 reduced-motion 分支。
- 改动：勾选原位更新；transform 滑动指示；rAF 数字滚动；pathLength=1 + stroke-dashoffset 画边；逐步播放可停止；筛选 / 复制 / 键盘 tab；只动 transform、opacity、stroke-dashoffset。
- 检查：Playwright 交互脚本（勾选、重置、场景、平台、CSV、三分支、播放、筛选、复制、tab、滚动高亮、减弱动效）。
- 结果：全部通过；勾选后焦点留在 checkbox；减弱动效即时到终态；无 console / pageerror / 资源失败。

## R9 50 个设计参考与去 AI 味
- 发现：高级感不能靠紫蓝渐变、发光和堆图标；旧版没有可核验的设计依据。
- 改动：GitHub GraphQL 扫描 50 个设计规范 / 组件 / 动效 / 数据项目，存 samples/design-references.json；落成 6 条规则；系统字体 + 深色中性底 + Apple 系统色；补齐 FMEA 的 AP 替代、WHO 前后对照等限定。
- 检查：正则审计 CSS；链接与锚点检查；WCAG 对比度计算。
- 结果：transition: all 声明 0 条；紫蓝渐变 0 处；外链字体 0 个；自动轮播 0 个；50 个参考项目可展开。

## R10 移动端、触控与资源完整性
- 发现：390px 旧版首屏数字卡被压成三列；可滚动区域缺提示；多个按钮低于 44px。
- 改动：移动端顶部品牌条 + 横向章节胶囊；CTA 全宽；检测器单列；SVG 横向滑动加提示；移动端按钮放大到 ≥40–44px。
- 检查：390×844 截图、溢出、按钮高度、本地引用、SVG XML、alt、空链接。
- 结果：390 宽无横向溢出；无 JS 错误；图片 alt 缺失 0；空链接 0；按钮无名称 0；资源全部加载。

## 部署约定（二版）
- 仓库：https://github.com/wulinjun007/sidebiz-06-high-stakes-workflow-templates（main + gh-pages）
- 不改 Pages 设置：仍由 gh-pages 分支根目录发布，无自定义 Actions workflow
- 线上地址：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/
