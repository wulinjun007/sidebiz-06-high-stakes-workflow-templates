# -*- coding: utf-8 -*-
import json, html, base64, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS
from _sections import S, RISKS, MODELS, EXTRA
E = html.escape
BT = chr(96)
C = dict(paper="#f4efe3", paper2="#ebe3d0", ink="#1d211e", green="#1f4a3a", green2="#2f6450", red="#b3341f", muted="#5d625b", rule="#c8bea6", ok="#2f6450")

repos = []
for i, r in enumerate(REPOS):
    name, sha, date, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(name=name, sha=sha, date=date, stars=stars, lic=lic, fit=fit, collab=collab, track=track, maint=maint,
                      score=fit+collab+track+maint, status=status, mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1): r["rank"] = i
(ROOT/"samples"/"ranked-repos.json").write_text(json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

def wrap(t, n):
    import re
    toks = re.findall(r'[A-Za-z0-9_.\-/+:()]+ ?|.', t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur:
            out.append(cur.rstrip()); cur, w = "", 0.0
        cur += tk; w += tw
    if cur: out.append(cur.rstrip())
    return out

def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["客户端", "推理", "交接", "存储"]
    st_col = C["ok"] if r["status"] == "实测通过" else (C["red"] if r["status"] == "实测受限" else C["muted"])
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{E(r["name"])} 结构图" font-family="PingFang SC,Noto Sans SC,Microsoft YaHei,sans-serif">',
         f'<rect width="720" height="300" fill="{C["paper"]}"/>',
         f'<rect x="0" y="0" width="720" height="44" fill="{C["green"]}"/>',
         f'<text x="18" y="28" fill="#f4efe3" font-size="15" font-weight="600">#{r["rank"]:02d}  {E(r["name"])}</text>',
         f'<text x="702" y="28" fill="#d9cfb6" font-size="12" text-anchor="end" font-family="IBM Plex Mono,ui-monospace,monospace">{r["sha"]} · {r["date"]}</text>']
    for k in range(4):
        x = 18 + k * 176
        g.append(f'<rect x="{x}" y="62" width="156" height="104" fill="#fbf8f0" stroke="{C["rule"]}"/>')
        g.append(f'<text x="{x+10}" y="82" fill="{C["green"]}" font-size="12" font-weight="700">{heads[k]}</text>')
        for j, ln in enumerate(wrap(lanes[k] if k < len(lanes) else "—", 11)[:4]):
            g.append(f'<text x="{x+10}" y="{102+j*17}" fill="{C["ink"]}" font-size="12">{E(ln)}</text>')
        if k < 3:
            g.append(f'<path d="M{x+158} 114 l14 0 m-5 -5 l5 5 l-5 5" stroke="{C["ink"]}" fill="none" stroke-width="1.4"/>')
    cx = 18
    for c in r["ctrl"]:
        w = 14 + len(c) * 7.2
        g.append(f'<rect x="{cx}" y="182" width="{w:.0f}" height="22" fill="none" stroke="{C["green2"]}"/>')
        g.append(f'<text x="{cx+7}" y="197" fill="{C["green2"]}" font-size="12" font-family="IBM Plex Mono,ui-monospace,monospace">{E(c)}</text>')
        cx += w + 8
    bars = [("适配", r["fit"], 40), ("协同", r["collab"], 30), ("追踪", r["track"], 20), ("维护", r["maint"], 10)]
    bx = 18
    for lab, v, mx in bars:
        g.append(f'<text x="{bx}" y="232" fill="{C["muted"]}" font-size="11">{lab} {v}/{mx}</text>')
        g.append(f'<rect x="{bx}" y="240" width="120" height="8" fill="{C["paper2"]}"/><rect x="{bx}" y="240" width="{120*v/mx:.0f}" height="8" fill="{C["green"]}"/>')
        bx += 140
    g.append(f'<text x="590" y="250" fill="{C["ink"]}" font-size="26" font-weight="700" font-family="IBM Plex Mono,ui-monospace,monospace">{r["score"]}</text>')
    g.append(f'<rect x="560" y="262" width="142" height="26" fill="none" stroke="{st_col}" stroke-width="2" transform="rotate(-3 631 275)"/>')
    g.append(f'<text x="631" y="280" fill="{st_col}" font-size="13" font-weight="700" text-anchor="middle" transform="rotate(-3 631 275)">{E(r["status"])}</text>')
    g.append(f'<text x="18" y="282" fill="{C["muted"]}" font-size="11">★{r["stars"]} · {E(r["lic"])}</text>')
    g.append('</svg>')
    return "\n".join(g)

for r in repos:
    (ROOT/"diagrams"/f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")

NODES = {"in":(20,150,"原始条款/避坑清单"),"parse":(170,150,"parse 条款解析"),"gen":(320,150,"gen 远程模型|生成字段"),
         "val":(500,150,"validate|Table Schema"),"gate":(660,150,"interrupt|人工闸门"),"out":(820,150,"导出模板包"),
         "local":(320,40,"fallback|本地模型"),"regen":(500,270,"只重跑被退回段|C2")}
EDGES = [("in","parse","n t r"),("parse","gen","n t r"),("gen","val","n r"),("val","gate","n t r"),("gate","out","n t r"),
         ("gen","local","t"),("local","val","t"),("gate","regen","r"),("regen","val","r")]
def branch_svg(inline=False):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 340" role="img" aria-label="正常执行/模型超时/人工退回 三分支总图" class="branch-svg" font-family="PingFang SC,Noto Sans SC,sans-serif">',
         f'<rect width="960" height="340" fill="{C["paper"]}"/>']
    for a, b, cls in EDGES:
        x1, y1, _ = NODES[a]; x2, y2, _ = NODES[b]
        o.append(f'<line class="e {cls}" data-a="{a}" data-b="{b}" x1="{x1+120 if x2>x1 else x1+60}" y1="{y1+20 if x2>x1 else (y1 if y2<y1 else y1+40)}" x2="{x2 if x2>x1 else x2+60}" y2="{y2+20 if x2>x1 else (y2+40 if y2<y1 else y2)}" stroke="{C["rule"]}" stroke-width="2.5"/>')
    for k, (x, y, t) in NODES.items():
        o.append(f'<g class="nd" data-n="{k}"><rect x="{x}" y="{y}" width="120" height="40" fill="#fbf8f0" stroke="{C["ink"]}"/>')
        for j, ln in enumerate((t.split("|") if "|" in t else wrap(t, 9))[:2]):
            o.append(f'<text x="{x+60}" y="{y+17+j*15}" text-anchor="middle" font-size="12" fill="{C["ink"]}">{E(ln)}</text>')
        o.append('</g>')
    o.append(f'<text x="20" y="325" font-size="12" fill="{C["muted"]}">绿＝正常执行 · 朱砂＝模型超时 · 墨绿虚线＝人工退回 ｜ 依据：trials/t1_langgraph.py 实测日志</text></svg>')
    return "\n".join(o)
(ROOT/"diagrams"/"branch-flows.svg").write_text(branch_svg(), encoding="utf-8")

def score_chart():
    h = 26 * len(repos) + 30
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" role="img" aria-label="20 个项目加权得分" font-family="PingFang SC,Noto Sans SC,sans-serif">']
    cols = [C["green"], C["green2"], "#8a9a7b", C["red"]]
    for i, r in enumerate(repos):
        y = 10 + i * 26
        o.append(f'<text x="250" y="{y+14}" text-anchor="end" font-size="12" fill="{C["ink"]}" font-family="IBM Plex Mono,ui-monospace,monospace">{r["rank"]:02d} {E(r["name"])}</text>')
        x = 260
        for v, col in zip([r["fit"], r["collab"], r["track"], r["maint"]], cols):
            w = v * 5.6
            o.append(f'<rect x="{x:.1f}" y="{y+2}" width="{w:.1f}" height="16" fill="{col}"/>'); x += w
        o.append(f'<text x="{x+8:.1f}" y="{y+15}" font-size="12" fill="{C["ink"]}" font-weight="700">{r["score"]}</text>')
        sc = C["red"] if r["status"]=="实测受限" else (C["green"] if r["status"]=="实测通过" else C["muted"])
        o.append(f'<text x="890" y="{y+15}" text-anchor="end" font-size="11" fill="{sc}">{E(r["status"])}</text>')
    y = 10 + len(repos) * 26
    for j, (lab, col) in enumerate(zip(["业务适配", "本地远程协同", "运行追踪恢复", "维护许可"], cols)):
        o.append(f'<rect x="{260+j*120}" y="{y+4}" width="10" height="10" fill="{col}"/><text x="{274+j*120}" y="{y+13}" font-size="11" fill="{C["muted"]}">{lab}</text>')
    o.append('</svg>')
    return "\n".join(o)

scenes = json.loads((ROOT/"samples"/"scenes.json").read_text(encoding="utf-8"))
mapping = json.loads((ROOT/"samples"/"platform-mapping.json").read_text(encoding="utf-8"))
(ROOT/"data.js").write_text("window.D6=" + json.dumps(dict(scenes=scenes, mapping=mapping), ensure_ascii=False) + ";", encoding="utf-8")
for key, fn in [("hero", "hero-ledger.jpg"), ("site", "site-inspection-sm.jpg"), ("war", "launch-war-room-sm.jpg")]:
    b = base64.b64encode((ROOT/"assets"/fn).read_bytes()).decode()
    (ROOT/f"assets-data-{key}.js").write_text("window.IMG=window.IMG||{};window.IMG['" + key + "']='data:image/jpeg;base64," + b + "';", encoding="utf-8")

def render_blocks(blocks, md=False):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3": out.append(f"### {b[1]}" if md else f"<h3>{E(b[1])}</h3>")
        elif t == "p": out.append(b[1] if md else f"<p>{E(b[1])}</p>")
        elif t == "note": out.append(f"> {b[1]}" if md else f'<p class="note">{E(b[1])}</p>')
        elif t in ("ul", "ol"):
            if md: out.append("\n".join((f"{i+1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else: out.append(f"<{t}>" + "".join(f"<li>{E(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append('<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th>' + "".join(f"<th>{E(h)}</th>" for h in hd) + "</tr></thead><tbody>" +
                           "".join(f'<tr><td class="n">{i+1:02d}</td>' + "".join(f"<td>{E(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate(rows)) + "</tbody></table></div>")
        md and out.append("")
    return "\n".join(out)

UNIFIED = dict(
  task="输入：一个高试错场景（首测：装修开工前）的原始条款与避坑清单（合同示范文本条款 + 个人翻车记录，脱敏）→ 本地客户端协同远程大模型 + 本地模型 + 多智能体，生成防呆字段结构、条件校验公式、异常预警规则，并导出可导入飞书多维表格 / Notion / Excel 的模板包。",
  deliver=["template-pack/*.csv（每场景一份）","table-schema.json（字段约束）","platform-mapping.json（三平台字段类型与公式）","校验报告（frictionless）与运行日志（checkpoint 记录）"],
  passc=["frictionless 校验：正常模板 0 错误；坏样例必须报出 constraint / type / unique / primary-key 错误","远程模型超时 → 自动换本地模型，流程不中断，日志可见 fallback","人工退回某一段 → 只重跑该段，其余字段不变（可比对 regen 标记）","三平台导入后字段类型一致（人工截图核对，未自动化）"])

rounds_path = ROOT/"iterations"/"rounds.json"
ROUNDS = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else []

VERIFY = [
 ("h3","这个网站的价值"),
 ("ul",["把方向 06 从「卖表格」改写成「卖经过校验的防呆结构」，并给出可执行的 7 天验证方法。",
        "提供一套能直接下载的模板包（4 场景 CSV + schema + 三平台映射）和可复跑的校验脚本。",
        "为 HMI 作品集提供一个「状态机 + 防呆 + 异常分支」的完整案例素材。"]),
 ("h3","有效性怎么验证"),
 ("table",["要验证什么","指标","数据从哪里来","当前状态"],[
  ["模板结构是否可靠","frictionless 0 错误；坏样例被拦下","trials/t3_out.json","已实测"],
  ["异常分支是否可恢复","超时 fallback、退回只重跑一段","trials/t1_out.json","已实测（桩模型）"],
  ["漏项检测是否有用","已知漏项集检出率 = 100%","evals/known_misses（待本人补 10 条）","未开始"],
  ["买家是否愿意付费","7 天咨询数 / 成交数 / 退款数","平台后台（本人查看）","未上架"],
  ["买家是否真的用起来","首周勾选进度 ≥30% 的买家占比","买家授权分享（可选）","未开始"],
  ["三平台是否一致","导入后字段类型逐项对照截图","本人在飞书/Notion/Excel 中导入","未实测"]]),
 ("h3","必要性怎么判断"),
 ("ul",["对照组：通用 Excel 模板中位 3.43 元（第三方榜单口径）。如果你的表卖不出高于 9.9 元，就说明「垂直+防呆」没有被买家感知，应止损。",
        "止损线（建议值）：上架 7 天咨询 <3，或首批买家平均提问 >2 次/单。",
        "成功线（建议值）：7 天咨询 ≥10 且成交 ≥3。以上都是建议值，不是已验证的市场数据。"]),
 ("h3","证据口径"),
 ("ul",["小红书数字均为第三方榜单「累计已售」，不是月销，也未核对评价与开店时长；标价×已售不能当收入。",
        "GitHub 数据取自 2026-12-17 03:45–03:50（上海时间）的 API 查询；Stars 会变化。",
        "风险成本金额是示意估算（推断），用于排序与演示，不是理赔或市场数据。",
        "页面中的照片为 AI 生成的示意图，不是真实现场；本站未包含视频。"])
]

def H(s):
    return f'<header class="sh"><span class="no">{s["no"]}</span><div><h2>{E(s["title"])}</h2><p class="lead">{E(s["lead"])}</p></div></header>'

def stcls(s): return {"实测通过": "ok", "实测受限": "lim"}.get(s, "doc")

def page():
    sec = {s["id"]: s for s in S}
    gh = sec["github"]
    fr_rank = [r["rank"] for r in repos if r["name"].startswith("frictionless")][0]
    rows = "".join(f'<tr class="{"hot" if r["rank"]<=3 else ""}"><td class="n">{r["rank"]:02d}</td><td><a href="#r{r["rank"]:02d}">{E(r["name"])}</a><br><span class="small">★{r["stars"]} · {E(r["lic"])}</span></td><td class="mono">{r["sha"]}<br><span class="small">{r["date"]}</span></td><td class="mono b">{r["score"]}</td><td><span class="st st-{stcls(r["status"])}">{E(r["status"])}</span></td><td>{E(r["mech"])}</td></tr>' for r in repos)
    cards = "".join(f'<article class="card" id="r{r["rank"]:02d}"><object data="diagrams/repo-{r["rank"]:02d}.svg" type="image/svg+xml" aria-label="{E(r["name"])} 结构图"></object><dl><dt>仓库</dt><dd><a href="https://github.com/{r["name"]}">github.com/{E(r["name"])}</a> · <a href="https://github.com/{r["name"]}/commit/{r["sha"]}">commit {r["sha"]}</a></dd><dt>核心机制</dt><dd>{E(r["mech"])}</dd><dt>可借用</dt><dd>{E(r["borrow"])}</dd><dt>位置与调度</dt><dd>{E(r["where"])}</dd><dt>证据</dt><dd>{E(r["ev"])}</dd><dt>试跑指令</dt><dd><code>{E(r["cmd"])}</code></dd></dl></article>' for r in repos)
    gh_html = H(gh) + f'''
<div class="unified"><h3>统一样题</h3><p>{E(UNIFIED["task"])}</p>
<div class="two"><div><h4>交付物</h4><ul>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["deliver"])}</ul></div>
<div><h4>通过标准</h4><ol>{"".join(f"<li>{E(x)}</li>" for x in UNIFIED["passc"])}</ol></div></div>
<p class="small">纳入范围：能参与上述链路任一环节的开源项目。排除：microsoft/autogen（已 archived）、exceljs/exceljs（最近提交 2024-01-12）。评分：业务适配 40 + 本地与远程协同 30 + 运行追踪与恢复 20 + 维护与许可 10，Stars 只在同分时参考。实纳 20 个。</p></div>
<h3>加权得分</h3><div class="chart">{score_chart()}</div>
<h3>排名总表</h3>
<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>项目</th><th>commit</th><th>得分</th><th>状态</th><th>核心机制</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>三分支总图</h3>
<div class="branch" id="branch"><div class="tabs" role="tablist">
<button class="on" data-b="n" role="tab">正常执行</button><button data-b="t" role="tab">模型超时</button><button data-b="r" role="tab">人工退回</button>
<button class="step" id="stepBtn">逐步播放 ▸</button></div>
<div class="svgwrap">{branch_svg(True)}</div>
<p id="branchNote" class="note"></p></div>
<h3>Top 3 试跑结果</h3>
<div class="tw"><table class="ledger"><thead><tr><th class="n">#</th><th>项目</th><th>做了什么</th><th>结果</th></tr></thead><tbody>
<tr><td class="n">01</td><td>langgraph 1.3.4</td><td>StateGraph + InMemorySaver + interrupt，桩模型模拟远程超时与人工退回 C2</td><td><span class="st st-ok">实测通过</span> log = parse→gen→remote_timeout→fallback_local→human_reject:C2→gen→human_approve；只有 C2 被重跑；7 个 checkpoint；0.011 s</td></tr>
<tr><td class="n">02</td><td>instructor 1.18.0</td><td>用 Pydantic 写防呆规则，校验好/坏两份输出</td><td><span class="st st-lim">实测受限</span> 校验与错误消息本地通过（类型不在枚举、风险成本为负）；真实 LLM 调用因无 API Key / 无 Ollama 未执行</td></tr>
<tr><td class="n">03</td><td>n8n</td><td>确认 npm 包版本 2.50.14</td><td><span class="st st-lim">实测受限</span> 本机无 Docker，未启动；复现命令见卡片 #03</td></tr>
<tr><td class="n">+</td><td>frictionless 5.21.0（#{fr_rank:02d}）</td><td>4 场景模板 + 坏样例校验</td><td><span class="st st-ok">实测通过</span> 29 行 0 错误；坏样例 6 处错误、4 类</td></tr>
</tbody></table></div>
<p class="note">最值得移植的一项机制：<b>LangGraph 的 checkpoint + interrupt 人工闸门</b>。人工退回时只重跑被退回的那一段，其余字段原样保留——这也正是高试错流程表要教给买家的做法。</p>
<h3>逐项图解与试跑指令</h3><div class="cards">{cards}</div>
'''
    risks_html = H(dict(no="07", title="20 项风险：方向 06 × HMI 主线", lead="每一项给出在本方向上的具体做法和可检测信号。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>风险</th><th>本方向做法</th><th>检测信号</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for i, (a, b, c) in enumerate(RISKS)) + "</tbody></table></div>"
    models_html = H(dict(no="08", title="20 个思维模型核对", lead="逐项对照网站内容；原清单缺少针对「防错」的模型，补充 6 个。")) + '<div class="tw"><table class="ledger dense"><thead><tr><th class="n">#</th><th>模型</th><th>在方向 06 的落点</th><th>核对</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">{i+1:02d}</td><td class="b">{E(a)}</td><td>{E(b)}</td><td class="mono">{E(c)}</td></tr>' for i, (a, b, c) in enumerate(MODELS)) + '</tbody></table></div><h3>补充模型</h3><div class="tw"><table class="ledger"><thead><tr><th class="n">+</th><th>模型</th><th>怎么用</th></tr></thead><tbody>' + "".join(f'<tr><td class="n">+{i+1}</td><td class="b">{E(a)}</td><td>{E(b)}</td></tr>' for i, (a, b) in enumerate(EXTRA)) + "</tbody></table></div>"
    rounds_html = H(dict(no="09", title="去 AI 味：5 轮迭代记录", lead="每轮写发现、改动、检查结果。检查由脚本跑出，原始记录见 iterations/ROUND_LOG.md。")) + '<ol class="rounds">' + "".join(f'<li><b>R{x["r"]} · {E(x["title"])}</b><p>发现：{E(x["found"])}</p><p>改动：{E(x["change"])}</p><p class="mono small">检查：{E(x["check"])} → {E(x["result"])}</p></li>' for x in ROUNDS) + "</ol>"
    gen_html = '''<header class="sh"><span class="no">05</span><div><h2>防呆流程表生成器 · 漏项风险检测</h2><p class="lead">选场景，勾掉已完成的项。红色总额是还没完成的项可能造成的损失（示意估算），下方同步生成多维表格字段结构，可直接下载 CSV。</p></div></header>
<div class="gen"><div class="tabs" id="sceneTabs"></div>
<div class="gen-grid"><div><ul class="checks" id="checks"></ul></div>
<aside class="meter"><div class="lbl">遗漏风险成本（示意）</div><div class="big" id="riskSum">¥0</div><div class="lbl" id="doneTxt"></div>
<div class="stack" id="stack"></div><div class="legend" id="legend"></div>
<div class="lbl" style="margin-top:14px">最该先补的 3 项</div><ol id="top3" class="top3"></ol>
<button id="dl" class="btn">下载此场景 CSV</button></aside></div>
<div class="plat"><div class="tabs" id="platTabs"><button data-p="feishu_bitable" class="on">飞书多维表格</button><button data-p="notion">Notion</button><button data-p="excel">Excel</button></div><div class="tw"><table class="ledger" id="fieldTable"></table></div></div></div>'''
    toc = "".join(f'<a href="#{a}">{b}</a>' for a, b in [("gen","05 生成器"),("brief","01 需求"),("salary","02 年薪"),("github","03 GitHub"),("principles","04 七问"),("scale","06 百倍"),("risks","07 风险"),("models","08 模型"),("rounds","09 迭代"),("verify","10 验证")])
    body = [f'''<section id="top" class="hero"><div class="hero-txt"><p class="kicker">SIDEBIZ · 06 · 高试错成本流程表</p>
<h1>漏做的那一步，<br>才是最贵的那一步。</h1>
<p>装修、婚礼、跨部门上线、签证——做错一次要付几千到几万元。这里研究：怎样把一张「可照抄」的流程表做成<b>漏项无法被忽略</b>的结构，再用 7 天低成本验证它能不能卖。</p>
<ul class="facts"><li><b>3</b><span>个直接成交样本<br>39.9–79 元</span></li><li><b>20</b><span>个 GitHub 项目<br>逐个核验 commit</span></li><li><b>29</b><span>行模板<br>通过 schema 校验</span></li></ul>
<nav class="toc">{toc}</nav></div>
<figure class="hero-img"><img data-img="hero" alt="象牙白审计账本，墨绿表头，朱砂红警示印章" width="1280" height="720"><figcaption>示意图（AI 生成）</figcaption></figure></section>''']
    body.append(f'<section id="gen">{gen_html}</section>')
    body.append(f'<section id="brief">{H(sec["brief"])}{render_blocks(sec["brief"]["blocks"])}<figure class="inline-img"><img data-img="site" alt="卫生间闭水试验现场，夹板上是绿色表头检查表" width="640" height="480"><figcaption>闭水试验 48 小时：典型的「闸门项」（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="salary">{H(sec["salary"])}{render_blocks(sec["salary"]["blocks"])}</section>')
    body.append(f'<section id="github">{gh_html}</section>')
    body.append(f'<section id="principles">{H(sec["principles"])}{render_blocks(sec["principles"]["blocks"])}</section>')
    body.append(f'<section id="scale">{H(sec["scale"])}{render_blocks(sec["scale"]["blocks"])}<figure class="inline-img"><img data-img="war" alt="上线作战室，软木板上钉着带红色标记的发布检查表" width="640" height="480"><figcaption>跨部门上线：回滚预案是风险成本最高的一行（示意图，AI 生成）</figcaption></figure></section>')
    body.append(f'<section id="risks">{risks_html}</section>')
    body.append(f'<section id="models">{models_html}</section>')
    body.append(f'<section id="rounds">{rounds_html}</section>')
    body.append(f'<section id="verify" class="verify">{H(dict(no="10", title="价值、有效性与数据验证", lead="本页是全站唯一的验证说明页。"))}{render_blocks(VERIFY)}<p class="small">长文：<a href="report.md">report.md</a> · 数据：<a href="samples/ranked-repos.json">ranked-repos.json</a> · 试跑输出：<a href="trials/t1_out.json">t1</a> / <a href="trials/t2_out.json">t2</a> / <a href="trials/t3_out.json">t3</a> · 模板包：<a href="samples/template-pack/renovation.csv">renovation.csv</a> · 迭代：<a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></p></section>')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>06 · 高试错成本「可照抄」流程表 — 防呆结构研究</title>
<meta name="description" content="装修/婚礼/上线/签证等高试错场景的防呆流程表：漏项风险检测器、20 个 GitHub 项目核验、7 天验证方案。">
<link rel="stylesheet" href="styles.css"></head><body>
{"".join(body)}
<footer><span>方向 06 · 2026-12-17 · 证据口径见 #verify</span><a href="#top">回到顶部 ↑</a></footer>
<script src="data.js"></script><script src="assets-data-hero.js"></script><script src="assets-data-site.js"></script><script src="assets-data-war.js"></script><script src="app.js"></script></body></html>'''
(ROOT/"index.html").write_text(page(), encoding="utf-8")

md = ["# 方向 06｜高试错成本场景的「可照抄」结构化流程表 — 完整报告", "", "在线：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/", ""]
for s in S:
    md.append(f"## {s['no']} {s['title']}"); md.append(s["lead"]); md.append("")
    if s["id"] == "github":
        md.append("### 统一样题"); md.append(UNIFIED["task"]); md.append(""); md.append("**交付物**"); md += [f"- {x}" for x in UNIFIED["deliver"]]
        md.append(""); md.append("**通过标准**"); md += [f"{i+1}. {x}" for i, x in enumerate(UNIFIED["passc"])]
        md.append("\n排除：microsoft/autogen（archived）、exceljs/exceljs（最近提交 2024-01-12）。实纳 20 个。\n")
        md.append("| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |\n|---|---|---|---|---|---|---|---|---|")
        md += [f"| {r['rank']} | [{r['name']}](https://github.com/{r['name']}) | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
        md.append("\n### Top 3 试跑\n- langgraph：实测通过（trials/t1_out.json）\n- instructor：实测受限（Schema 校验本地通过，LLM 调用缺 Key）\n- n8n：实测受限（无 Docker）\n- 附：frictionless 实测通过（trials/t3_out.json）\n")
        for r in repos:
            md += ["", f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}", f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 图：diagrams/repo-{r['rank']:02d}.svg", f"- 试跑：{BT}{r['cmd']}{BT}"]
        md.append("\n最值得移植：LangGraph checkpoint + interrupt 人工闸门（退回只重跑被退回段）。三分支总图：diagrams/branch-flows.svg。\n")
    else:
        md.append(render_blocks(s["blocks"], md=True)); md.append("")
    if s["id"] == "principles":
        md.append("## 05 网站与生成器"); md.append("交互式防呆流程表生成器：4 场景切换、勾选实时计算遗漏风险成本、三平台字段结构、CSV 下载。视觉：象牙纸 + 墨绿表头 + 朱砂警示。部署：gh-pages 分支，无自定义 Actions。\n")
md.append("## 07 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
md.append("\n## 08 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"); md += [f"| {i+1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
md.append("\n补充："); md += [f"- {a}：{b}" for a, b in EXTRA]
md.append("\n## 09 五轮迭代"); md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in ROUNDS]
md.append("\n## 10 价值、有效性与数据验证\n"); md.append(render_blocks(VERIFY, md=True))
(ROOT/"report.md").write_text("\n".join(md), encoding="utf-8")
print("built", len(repos), (ROOT/"index.html").stat().st_size, (ROOT/"report.md").stat().st_size)
