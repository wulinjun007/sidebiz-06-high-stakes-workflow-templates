# -*- coding: utf-8 -*-
"""Build the static site, data assets and report.

Run: python3 _gen_site.py
All pages are static; no external network assets are required at runtime.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from _content import REPOS  # noqa: E402
from _sections import S, RISKS, MODELS, EXTRA  # noqa: E402

E = html.escape
BT = chr(96)


def esc(value):
    return html.escape(str(value), quote=True)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
repos = []
for r in REPOS:
    name, sha, date, stars, lic, fit, collab, track, maint, status, mech, borrow, where, ev, cmd, ctrl = r
    repos.append(dict(
        name=name, sha=sha, date=date, stars=stars, lic=lic,
        fit=fit, collab=collab, track=track, maint=maint,
        score=fit + collab + track + maint, status=status,
        mech=mech, borrow=borrow, where=where, ev=ev, cmd=cmd, ctrl=ctrl,
    ))
repos.sort(key=lambda x: (-x["score"], -x["stars"]))
for i, r in enumerate(repos, 1):
    r["rank"] = i
(ROOT / "samples" / "ranked-repos.json").write_text(
    json.dumps(repos, ensure_ascii=False, indent=1), encoding="utf-8")

scenes = json.loads((ROOT / "samples" / "scenes.json").read_text(encoding="utf-8"))
mapping = json.loads((ROOT / "samples" / "platform-mapping.json").read_text(encoding="utf-8"))
(ROOT / "data.js").write_text(
    "window.D6=" + json.dumps(dict(scenes=scenes, mapping=mapping), ensure_ascii=False) + ";",
    encoding="utf-8")

global_refs = json.loads((ROOT / "samples" / "global-references.json").read_text(encoding="utf-8"))["items"]
design_refs = json.loads((ROOT / "samples" / "design-references.json").read_text(encoding="utf-8"))
rounds_path = ROOT / "iterations" / "rounds.json"
ROUNDS = json.loads(rounds_path.read_text(encoding="utf-8")) if rounds_path.exists() else []

SEC = {s["id"]: s for s in S}


# ---------------------------------------------------------------------------
# Small text / SVG helpers
# ---------------------------------------------------------------------------
def wrap(t, n):
    toks = re.findall(r"[A-Za-z0-9_.\-/+:()]+ ?|.", t)
    out, cur, w = [], "", 0.0
    for tk in toks:
        tw = sum(0.56 if ord(c) < 128 else 1 for c in tk)
        if w + tw > n and cur:
            out.append(cur.rstrip())
            cur, w = "", 0.0
        cur += tk
        w += tw
    if cur:
        out.append(cur.rstrip())
    return out


def status_class(status):
    return {"实测通过": "ok", "实测受限": "lim"}.get(status, "doc")


def repo_svg(r):
    lanes = [x.split("：", 1)[-1] for x in r["where"].split(" / ")]
    heads = ["客户端", "推理", "交接", "存储"]
    head_cols = ["#64d2ff", "#ff9f0a", "#30d158", "#bf5af2"]
    st_col, st_bg = {
        "实测通过": ("#30d158", "rgba(48,209,88,.14)"),
        "实测受限": ("#ff9f0a", "rgba(255,159,10,.14)"),
    }.get(r["status"], ("#a1a1a6", "rgba(161,161,166,.12)"))
    o = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" '
        f'aria-label="{esc(r["name"])} 结构图：客户端、推理、交接、存储" '
        'font-family="-apple-system,BlinkMacSystemFont,PingFang SC,Helvetica Neue,sans-serif">',
        '<rect width="720" height="300" fill="#131315"/>',
        '<rect x="24" y="22" width="44" height="24" rx="12" fill="rgba(10,132,255,.18)"/>',
        f'<text x="46" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#64d2ff" '
        f'font-family="SF Mono,ui-monospace,Menlo,monospace">{r["rank"]:02d}</text>',
        f'<text x="80" y="39" font-size="15" font-weight="650" fill="#f5f5f7">{esc(r["name"])}</text>',
        f'<text x="696" y="38" text-anchor="end" font-size="10.5" fill="#86868b" '
        f'font-family="SF Mono,ui-monospace,Menlo,monospace">{esc(r["sha"])} · {esc(r["date"])}</text>',
    ]
    for k in range(4):
        x, y, w, h = 24 + k * 171, 58, 153, 102
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="#1c1c1f" stroke="rgba(255,255,255,.08)"/>')
        o.append(f'<circle cx="{x + 18}" cy="{y + 20}" r="3.5" fill="{head_cols[k]}"/>')
        o.append(f'<text x="{x + 28}" y="{y + 24}" font-size="11.5" font-weight="650" fill="{head_cols[k]}">{heads[k]}</text>')
        lines = wrap(lanes[k] if k < len(lanes) else "—", 12.5)[:4]
        for j, ln in enumerate(lines):
            o.append(f'<text x="{x + 14}" y="{y + 46 + j * 17}" font-size="11.5" fill="#d1d1d6">{esc(ln)}</text>')
        if k < 3:
            ax, ay = x + w + 4, y + 51
            o.append(f'<path d="M{ax} {ay} h9 m-3 -4 l4 4 l-4 4" stroke="#636366" stroke-width="1.5" '
                     'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    cx, cy = 24, 176
    for c in r["ctrl"]:
        w = 18 + sum(6.6 if ord(ch) < 128 else 11.5 for ch in c)
        if cx + w > 696:
            break
        o.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="24" rx="12" '
                 'fill="rgba(10,132,255,.10)" stroke="rgba(100,210,255,.28)"/>')
        o.append(f'<text x="{cx + w / 2:.1f}" y="{cy + 16}" text-anchor="middle" font-size="10.5" '
                 f'fill="#64d2ff" font-family="SF Mono,ui-monospace,Menlo,monospace">{esc(c)}</text>')
        cx += w + 7
    bars = [("适配", r["fit"], 40, "#0a84ff"), ("协同", r["collab"], 30, "#30d158"),
            ("追踪", r["track"], 20, "#bf5af2"), ("维护", r["maint"], 10, "#ffd60a")]
    bx = 24
    for lab, v, mx, col in bars:
        o.append(f'<text x="{bx}" y="226" font-size="10" fill="#a1a1a6">{lab} '
                 f'<tspan fill="#f5f5f7" font-weight="650">{v}</tspan>/{mx}</text>')
        o.append(f'<rect x="{bx}" y="234" width="112" height="6" rx="3" fill="rgba(255,255,255,.08)"/>')
        o.append(f'<rect x="{bx}" y="234" width="{112 * v / mx:.1f}" height="6" rx="3" fill="{col}"/>')
        bx += 120
    o += [
        f'<text x="696" y="204" text-anchor="end" font-size="28" font-weight="750" fill="#f5f5f7" '
        f'font-family="SF Mono,ui-monospace,Menlo,monospace">{r["score"]}</text>',
        '<text x="696" y="221" text-anchor="end" font-size="10" fill="#86868b">/ 100</text>',
        f'<rect x="556" y="234" width="140" height="24" rx="12" fill="{st_bg}"/>',
        f'<text x="626" y="250" text-anchor="middle" font-size="10.5" font-weight="650" fill="{st_col}">{esc(r["status"])}</text>',
        f'<text x="24" y="282" font-size="10.5" fill="#86868b">★ {r["stars"]:,} · {esc(r["lic"])}</text>',
        '</svg>',
    ]
    return "\n".join(o)


for r in repos:
    (ROOT / "diagrams" / f"repo-{r['rank']:02d}.svg").write_text(repo_svg(r), encoding="utf-8")


B_NODES = [
    ("in", 24, 156, 112, 52, "原始条款", "合同 / 翻车记录"),
    ("parse", 164, 156, 112, 52, "parse", "条款解析"),
    ("gen", 304, 156, 112, 52, "gen", "生成字段"),
    ("val", 470, 156, 140, 52, "validate", "Table Schema"),
    ("gate", 650, 156, 118, 52, "人工闸门", "interrupt"),
    ("out", 818, 156, 134, 52, "导出", "三平台模板"),
    ("local", 478, 42, 124, 48, "本地模型", "fallback"),
    ("regen", 520, 266, 140, 48, "只重跑 C2", "regen 标记"),
]
B_EDGES = [
    ("in", "parse", "M136 182 H164"),
    ("parse", "gen", "M276 182 H304"),
    ("gen", "val", "M416 182 H470"),
    ("val", "gate", "M610 182 H650"),
    ("gate", "out", "M768 182 H818"),
    ("gen", "local", "M360 156 C360 102 478 124 478 66"),
    ("local", "val", "M540 90 V156"),
    ("gate", "regen", "M709 208 C709 252 690 290 660 290"),
    ("regen", "val", "M590 266 V208"),
]


def branch_svg():
    o = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 360" role="img" '
        'aria-label="防呆流程三分支总图：正常执行、模型超时、人工退回" class="branch-svg" data-scenario="n">',
        '<defs>',
    ]
    for mid, col in [("idle", "#5a5a5e"), ("n", "#0a84ff"), ("t", "#ff9f0a"), ("r", "#bf5af2")]:
        o.append(f'<marker id="arrow-{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" '
                 f'markerHeight="6.5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{col}"/></marker>')
    o.append('</defs>')
    for a, b, d in B_EDGES:
        o.append(f'<path class="edge" data-a="{a}" data-b="{b}" d="{d}" pathLength="1" '
                 'marker-end="url(#arrow-idle)"/>')
    for key, x, y, w, h, t1, t2 in B_NODES:
        o.append(f'<g class="nd" data-n="{key}" transform="translate({x},{y})">')
        o.append(f'<rect width="{w}" height="{h}" rx="16"/>')
        o.append(f'<text class="t1" x="{w / 2}" y="23" text-anchor="middle">{esc(t1)}</text>')
        o.append(f'<text class="t2" x="{w / 2}" y="39" text-anchor="middle">{esc(t2)}</text>')
        o.append('</g>')
    o.append('<text x="24" y="342" font-size="10.5" fill="#6e6e73" font-family="SF Mono,ui-monospace,Menlo,monospace">'
             '实测来源：trials/t1_langgraph.py → t1_out.json</text>')
    o.append('</svg>')
    return "".join(o)


def validation_gauge():
    def x(v):
        return 48 + v / 12 * 600
    o = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 190" class="gauge" role="img" '
        'aria-label="7 天咨询数判定尺：少于 3 咨询止损，10 及以上且成交 3 单为成功">',
        '<defs><clipPath id="gclip"><rect x="48" y="82" width="600" height="34" rx="17"/></clipPath></defs>',
        '<g clip-path="url(#gclip)">',
        f'<rect x="48" y="82" width="{x(3) - 48:.1f}" height="34" fill="#ffe4e0"/>',
        f'<rect x="{x(3):.1f}" y="82" width="{x(10) - x(3):.1f}" height="34" fill="#ececf0"/>',
        f'<rect x="{x(10):.1f}" y="82" width="{x(12) - x(10):.1f}" height="34" fill="#d9f4e2"/>',
        '</g>',
        '<rect x="48" y="82" width="600" height="34" rx="17" fill="none" stroke="rgba(0,0,0,.12)"/>',
        f'<text x="{x(1.5):.1f}" y="104" text-anchor="middle" font-size="11" fill="#c9342b" font-weight="600">止损区</text>',
        f'<text x="{x(6.5):.1f}" y="104" text-anchor="middle" font-size="11" fill="#6e6e73" font-weight="600">观察区</text>',
        f'<text x="{x(11):.1f}" y="104" text-anchor="middle" font-size="11" fill="#1f7a3a" font-weight="600">成功区</text>',
    ]
    for v in [0, 3, 6, 9, 12]:
        o.append(f'<line x1="{x(v):.1f}" y1="122" x2="{x(v):.1f}" y2="128" stroke="#8e8e93"/>')
        o.append(f'<text x="{x(v):.1f}" y="144" text-anchor="middle" font-size="11" fill="#6e6e73" '
                 'font-family="SF Mono,ui-monospace,Menlo,monospace">' + str(v) + '</text>')
    o += [
        f'<line x1="{x(3):.1f}" y1="62" x2="{x(3):.1f}" y2="122" stroke="#ff3b30" stroke-width="2"/>',
        f'<circle cx="{x(3):.1f}" cy="62" r="4" fill="#ff3b30"/>',
        f'<text x="{x(3):.1f}" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="#c9342b">止损线 3</text>',
        f'<line x1="{x(10):.1f}" y1="62" x2="{x(10):.1f}" y2="122" stroke="#1f9d45" stroke-width="2"/>',
        f'<circle cx="{x(10):.1f}" cy="62" r="4" fill="#1f9d45"/>',
        f'<text x="{x(10):.1f}" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="#1f7a3a">成功线 10</text>',
        '<text x="48" y="176" font-size="11" fill="#6e6e73">7 天咨询数（人）</text>',
        '<text x="648" y="176" text-anchor="end" font-size="11" fill="#6e6e73">另：成交 ≥ 3 单才算过线</text>',
        '</svg>',
    ]
    return "".join(o)


# ---------------------------------------------------------------------------
# Reusable HTML renderers
# ---------------------------------------------------------------------------
def render_blocks(blocks, md=False, site_heading="h4"):
    out = []
    for b in blocks:
        t = b[0]
        if t == "h3":
            out.append(f"### {b[1]}" if md else f'<{site_heading} class="minihead">{esc(b[1])}</{site_heading}>')
        elif t == "p":
            out.append(b[1] if md else f"<p>{esc(b[1])}</p>")
        elif t == "note":
            out.append(f"> {b[1]}" if md else f'<p class="note">{esc(b[1])}</p>')
        elif t in ("ul", "ol"):
            if md:
                out.append("\n".join((f"{i + 1}. " if t == "ol" else "- ") + x for i, x in enumerate(b[1])))
            else:
                out.append(f"<{t}>" + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + f"</{t}>")
        elif t == "table":
            hd, rows = b[1], b[2]
            if md:
                out.append("| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" +
                           "\n".join("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows))
            else:
                out.append(
                    '<div class="tw"><table class="data-table"><thead><tr><th class="n">#</th>' +
                    "".join(f"<th>{esc(h)}</th>" for h in hd) + "</tr></thead><tbody>" +
                    "".join(f'<tr><td class="n">{i + 1:02d}</td>' +
                            "".join(f"<td>{esc(str(c))}</td>" for c in r) + "</tr>"
                            for i, r in enumerate(rows)) + "</tbody></table></div>")
        if md:
            out.append("")
    return "\n".join(out)


def stars(n):
    return f"{n:,}"


def shead(no, kicker, title_html, lead):
    return (
        '<header class="shead reveal">'
        f'<p class="eyebrow"><span class="num">{no}</span>{kicker}</p>'
        f'<div class="shead-row"><h2>{title_html}</h2><p class="lead">{lead}</p></div>'
        '</header>'
    )


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------
TOC = [
    ("top", "00", "总览"),
    ("detector", "01", "漏项检测器"),
    ("workflow", "02", "防呆流程"),
    ("repos", "03", "GitHub 20"),
    ("world", "04", "全球样本"),
    ("validate", "05", "7 天验证"),
    ("why", "06", "为什么值钱"),
    ("scale", "07", "百倍杠杆"),
    ("notes", "08", "操盘备忘"),
    ("evidence", "09", "证据与设计"),
]


def rail_html():
    links = "".join(
        f'<a href="#{sid}" data-spy="{sid}"><span>{num}</span>{label}</a>' for sid, num, label in TOC
    )
    mlinks = "".join(
        f'<a href="#{sid}" data-spy="{sid}"><span>{num}</span>{label}</a>' for sid, num, label in TOC[1:]
    )
    return f'''
<div class="progress" aria-hidden="true"><i id="readbar"></i></div>
<aside class="rail" aria-label="页面目录">
  <a class="brand" href="#top" aria-label="最贵的那一步，回到顶部">
    <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none"><path d="M5 12.5l4.2 4.2L19 7" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
    <span class="brand-txt"><b>最贵的那一步</b><small>SIDEBIZ · 06</small></span>
  </a>
  <nav class="rail-nav" aria-label="章节导航">{links}</nav>
  <div class="rail-foot">
    <div class="rail-stat"><span>SCHEMA 校验</span><b>29 / 29</b><i>0 错误</i></div>
    <div class="rail-links">
      <a href="https://github.com/wulinjun007/sidebiz-06-high-stakes-workflow-templates" target="_blank" rel="noopener noreferrer">GitHub 仓库 ↗</a>
      <a href="report.md">完整报告 ↗</a>
    </div>
  </div>
</aside>
<header class="mbar">
  <div class="mbar-top">
    <a class="brand" href="#top" aria-label="最贵的那一步，回到顶部">
      <span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20" fill="none"><path d="M5 12.5l4.2 4.2L19 7" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
      <span class="brand-txt"><b>最贵的那一步</b><small>SIDEBIZ · 06</small></span>
    </a>
    <a class="mbar-github" href="https://github.com/wulinjun007/sidebiz-06-high-stakes-workflow-templates" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
  </div>
  <nav class="mnav" aria-label="移动端章节导航">{mlinks}</nav>
</header>'''


def hero_section():
    return f'''
<section id="top" class="hero">
  <div class="wrap">
    <div class="hero-grid">
      <div class="hero-copy">
        <p class="eyebrow light"><span class="dot"></span>SIDEBIZ 06 · 高试错流程表</p>
        <h1>漏做的那一步，<br><em>才是最贵的那一步。</em></h1>
        <p class="hero-lead">装修、婚礼、跨部门上线、签证。做错一次，损失几千到几万元。我们把「别漏」做成一张会拦人的表：按失败代价排序，用证据和闸门兜底。</p>
        <div class="hero-cta">
          <a class="btn primary" href="#detector">现在查一遍漏项 <span aria-hidden="true">↓</span></a>
          <a class="btn ghost" href="#repos">看 20 个 GitHub 项目</a>
        </div>
        <p class="hero-fine">4 个场景 · 29 行模板 · 20 个开源项目逐个核验 commit · 不编造成交与实测</p>
      </div>
      <figure class="hero-photo reveal">
        <img data-img="hero" alt="象牙白审计账本、墨绿表头检查表与朱砂印章（AI 生成示意图）" width="1280" height="720">
        <div class="hero-photo-shade" aria-hidden="true"></div>
        <figcaption>
          <span class="photo-pill">一张会拦人的表</span>
          <b>最贵的一步，<br>通常不在时间表里。</b>
          <small>示意图（AI 生成）</small>
        </figcaption>
      </figure>
    </div>
    <div class="hero-tiles">
      <article class="h-tile risk reveal">
        <div class="tile-top"><span class="lbl">装修开工 · 8 项未完成</span><span class="tag-soft red">示意估算</span></div>
        <b class="tile-big">¥72,500</b>
        <div class="h-stack" aria-hidden="true"><i style="width:27.6%;background:#ff453a"></i><i style="width:37.2%;background:#00a6a6"></i><i style="width:24.8%;background:#0071e3"></i><i style="width:10.4%;background:#34c759"></i></div>
        <p>资金 20,000 · 验收 27,000 · 合同 18,000 · 现场 7,500</p>
      </article>
      <article class="h-tile flow reveal">
        <div class="tile-top"><span class="lbl">人工退回 · 实测</span><span class="tag-soft green">仅 C2 重跑</span></div>
        <div class="c2-row" aria-hidden="true"><span class="c2 ok">C1 ✓</span><span class="c2 run">C2 ↻</span><span class="c2 ok">C3 ✓</span></div>
        <p>Checkpointer 每步存档，退回哪段只重跑哪段，其余字段原样保留。</p>
      </article>
      <article class="h-tile proof reveal">
        <div class="tile-top"><span class="lbl">frictionless 校验</span><span class="tag-soft blue">实测通过</span></div>
        <b class="tile-big small">29<span>/29 行</span></b>
        <p>4 个场景模板 0 错误；坏样例被抓出 6 处错误、4 种类型。</p>
      </article>
    </div>
  </div>
</section>'''


def detector_section():
    return f'''
<section id="detector" class="sec">
  <div class="wrap">
    {shead("01", "漏项检测器", "勾掉做过的，<br>剩下的就是风险。", "选一个场景，勾选已经完成的事项。红色数字实时告诉你：还没做的事，可能让你付出多少。金额是示意估算，不是理赔或市场数据。")}
    <div class="app reveal" id="detectorApp">
      <div class="app-bar">
        <div class="app-id">
          <span class="app-logo" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none"><path d="M5 12.5l4.2 4.2L19 7" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
          <div><b>防呆流程表</b><span>首发场景 · v1.0</span></div>
        </div>
        <div class="seg scene-seg" id="sceneTabs" role="tablist" aria-label="选择场景"><span class="seg-ind" aria-hidden="true"></span></div>
        <button class="ghost-btn light" id="resetBtn" type="button">重置勾选</button>
      </div>
      <div class="app-grid">
        <div class="checks-pane">
          <div class="pane-head"><span>检查项</span><span>漏了会怎样 · 示意成本</span></div>
          <ul class="checks" id="checks"></ul>
          <p class="app-hint">勾选「已完成」。没有证据的已完成，按未完成算。</p>
        </div>
        <aside class="meter" aria-label="风险汇总">
          <div class="meter-top"><span class="lbl">遗漏风险成本</span><span class="tag-soft">示意估算</span></div>
          <div class="big" id="riskSum">¥0</div>
          <div class="meter-sub">
            <div class="ring" aria-hidden="true">
              <svg viewBox="0 0 64 64"><circle class="ring-bg" cx="32" cy="32" r="26"/><circle class="ring-fg" id="ringFg" cx="32" cy="32" r="26"/></svg>
              <span id="ringPct">0%</span>
            </div>
            <div><b id="doneTxt">已完成 0 / 8 项</b><p>已化解风险成本 <span id="resolvedTxt">0%</span></p></div>
            <span class="sr-only" id="riskLive" aria-live="polite" aria-atomic="true"></span>
          </div>
          <div class="stack" id="stack" aria-hidden="true"></div>
          <div class="legend" id="legend"></div>
          <div class="top3-wrap">
            <div class="lbl">最该先补的 3 项</div>
            <ol class="top3" id="top3"></ol>
          </div>
          <button class="btn primary wide" id="dl" type="button">下载此场景 CSV <span aria-hidden="true">↓</span></button>
          <p class="fine">金额用于排序与演示，是示意估算；不同场景的合计只在本场景内比较。</p>
        </aside>
      </div>
      <div class="app-schema">
        <div class="schema-bar">
          <div><span class="lbl">同一份字段定义</span><b>9 个字段，一套规则，三端导出</b></div>
          <div class="seg" id="platTabs" role="tablist" aria-label="选择导出平台">
            <span class="seg-ind" aria-hidden="true"></span>
            <button type="button" role="tab" data-p="feishu_bitable" class="on" aria-selected="true">飞书多维表格</button>
            <button type="button" role="tab" data-p="notion" aria-selected="false">Notion</button>
            <button type="button" role="tab" data-p="excel" aria-selected="false">Excel</button>
          </div>
        </div>
        <div class="tw"><table class="schema-table"><thead><tr><th>#</th><th>字段</th><th>类型 / 公式</th></tr></thead><tbody id="fieldTbody"></tbody></table></div>
      </div>
    </div>
  </div>
</section>'''


def workflow_section():
    return f'''
<section id="workflow" class="sec">
  <div class="wrap">
    {shead("02", "防呆流程", "不是提醒。<br>是拦得住。", "普通表格做到「提醒你」。防呆结构做到「没做完就过不去」：字段约束、证据字段、人工闸门，三层都在流程里。")}
    <div class="wf-grid">
      <div class="wf-card reveal">
        <div class="wf-head">
          <div><span class="lbl">LANGGRAPH 实测链路</span><h3>三种走法，一条流程</h3></div>
          <div class="seg" id="branchTabs" role="tablist" aria-label="选择执行分支">
            <span class="seg-ind" aria-hidden="true"></span>
            <button type="button" role="tab" data-b="n" class="on" aria-selected="true">正常执行</button>
            <button type="button" role="tab" data-b="t" aria-selected="false">模型超时</button>
            <button type="button" role="tab" data-b="r" aria-selected="false">人工退回</button>
          </div>
        </div>
        <div class="svgwrap" tabindex="0" role="group" aria-label="防呆流程三分支图，可横向滚动查看">{branch_svg()}</div>
        <p class="scroll-hint" aria-hidden="true">← 左右滑动查看完整流程 →</p>
        <div class="wf-foot">
          <p id="branchNote" class="note" aria-live="polite"></p>
          <button type="button" class="ghost-btn" id="stepBtn">逐步播放 ▸</button>
        </div>
        <div class="wf-stats">
          <div><b>7</b><span>checkpoint</span></div>
          <div><b>0.011s</b><span>全流程（桩模型）</span></div>
          <div><b>1</b><span>被退回段：仅 C2</span></div>
          <div><b>0</b><span>静默失败</span></div>
        </div>
      </div>
      <div class="wf-side">
        <article class="feature light reveal">
          <span class="tag dark">最值得移植</span>
          <h3>退回 C2，<br>只重跑 C2。</h3>
          <p>Checkpointer 每步存档，interrupt 把人工闸门插进流程；Command(resume) 从断点续跑。</p>
          <div class="c2-row big" aria-hidden="true"><span class="c2 ok">C1 原值</span><span class="c2 run">C2 重跑</span><span class="c2 ok">C3 原值</span></div>
        </article>
        <figure class="photo-card reveal">
          <img data-img="site" alt="卫生间闭水试验现场，夹板上放着带绿色表头的检查表（AI 生成示意图）" width="640" height="480" loading="lazy">
          <figcaption><b>闭水试验 48 小时</b><span>典型的闸门项 · 示意图（AI 生成）</span></figcaption>
        </figure>
      </div>
    </div>
    <div class="schema-cloud reveal">
      <div class="sc-head"><span class="lbl">TABLE SCHEMA</span><h3>9 个字段，各干一件事。</h3></div>
      <div class="sc-groups">
        <div class="sc-group"><span class="sc-k">定位</span><div class="chips"><span><code>id</code>主键</span><span><code>stage</code>阶段</span><span><code>item</code>检查项</span></div></div>
        <div class="sc-group"><span class="sc-k">判断</span><div class="chips"><span><code>kind</code>类型</span><span><code>status</code>状态</span><span><code>risk_cost_cny</code>风险成本</span></div></div>
        <div class="sc-group"><span class="sc-k">兜底</span><div class="chips"><span><code>evidence</code>证据</span><span><code>due</code>截止日</span><span><code>why</code>漏了会怎样</span></div></div>
      </div>
      <div class="sc-plats"><span>同一份 schema →</span><b>飞书多维表格</b><b>Notion</b><b>Excel</b><em>导入后字段类型一致，才算交付</em></div>
    </div>
  </div>
</section>'''


SPOT_NOTES = {
    "langchain-ai/langgraph": ("实测通过", "7 个 checkpoint · 0.011 s", "人工退回 C2 后，仅 C2 regen=true，C1/C3 保持原值。"),
    "567-labs/instructor": ("实测受限", "Schema + 2 条错误消息通过", "真实 LLM 调用因无 API Key / 无 Ollama 未执行。"),
    "n8n-io/n8n": ("实测受限", "npm 2.50.14 可见", "本机无 Docker，未启动服务；Error Workflow 可把异常统一收口。"),
    "frictionlessdata/frictionless-py": ("实测通过", "29 行 0 错误 · 坏样例 6 处 4 类", "4 套模板全部 valid；坏样例被抓出约束、类型、唯一、主键错误。"),
}


def repos_section():
    spotlight_names = ["langchain-ai/langgraph", "567-labs/instructor", "n8n-io/n8n", "frictionlessdata/frictionless-py"]
    by_name = {r["name"]: r for r in repos}
    spots = []
    for name in spotlight_names:
        r = by_name[name]
        st, result, desc = SPOT_NOTES[name]
        spots.append(f'''
<article class="spot st-{status_class(st)} reveal">
  <div class="spot-top"><span class="rank-pill">#{r["rank"]:02d}</span><span class="st st-{status_class(st)}">{esc(st)}</span></div>
  <h3>{esc(r["name"]).replace("/", "/<wbr>")}</h3>
  <div class="spot-score"><b>{r["score"]}</b><span>/ 100</span><em>★ {stars(r["stars"])}</em></div>
  <p class="spot-result">{esc(result)}</p>
  <p>{esc(desc)}</p>
</article>''')
    filters = [
        ("all", "全部 20"),
        ("ok", "实测通过 2"),
        ("lim", "实测受限 2"),
        ("doc", "文档可见 16"),
    ]
    filter_btns = "".join(
        f'<button type="button" class="filter-btn{" on" if key == "all" else ""}" data-f="{key}" aria-pressed="{"true" if key == "all" else "false"}">{label}</button>'
        for key, label in filters
    )
    rows_html = []
    for r in repos:
        sc = status_class(r["status"])
        bars = "".join(
            f'<i class="seg-{key}" style="width:{val}%"></i>'
            for key, val in [("fit", r["fit"]), ("collab", r["collab"]), ("track", r["track"]), ("maint", r["maint"])]
        )
        opened = " open" if r["rank"] == 1 else ""
        rows_html.append(f'''
<details class="repo" data-st="{sc}"{opened}>
  <summary>
    <span class="repo-rank">{r["rank"]:02d}</span>
    <span class="repo-name"><b>{esc(r["name"])}</b><span>★ {stars(r["stars"])} · {esc(r["lic"])}</span></span>
    <span class="scorebar" role="img" aria-label="得分构成：适配 {r["fit"]}/40，协同 {r["collab"]}/30，追踪 {r["track"]}/20，维护 {r["maint"]}/10">{bars}</span>
    <span class="repo-score">{r["score"]}</span>
    <span class="st st-{sc}">{esc(r["status"])}</span>
    <span class="chev" aria-hidden="true"><svg viewBox="0 0 20 20" width="16" height="16" fill="none"><path d="M5 7.5l5 5 5-5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
  </summary>
  <div class="repo-body">
    <figure class="repo-fig"><img src="diagrams/repo-{r["rank"]:02d}.svg" alt="{esc(r["name"])} 的四段结构图" width="720" height="300" loading="lazy"></figure>
    <div class="repo-info">
      <dl>
        <div><dt>核心机制</dt><dd>{esc(r["mech"])}</dd></div>
        <div><dt>可借用</dt><dd>{esc(r["borrow"])}</dd></div>
        <div><dt>位置与调度</dt><dd>{esc(r["where"])}</dd></div>
        <div><dt>证据</dt><dd>{esc(r["ev"])}</dd></div>
      </dl>
      <div class="cmd-row"><code>{esc(r["cmd"])}</code><button type="button" class="copy-btn" data-copy="{esc(r["cmd"])}">复制</button></div>
      <div class="repo-links">
        <a href="https://github.com/{esc(r["name"])}" target="_blank" rel="noopener noreferrer">github.com/{esc(r["name"])} ↗</a>
        <a href="https://github.com/{esc(r["name"])}/commit/{esc(r["sha"])}" target="_blank" rel="noopener noreferrer">commit {esc(r["sha"])} ↗</a>
      </div>
    </div>
  </div>
</details>''')
    details_html = '''
<details class="deep reveal">
  <summary><span>统一样题、交付物与评分口径</span><span class="deep-hint"><span class="when-closed">展开</span><span class="when-open">收起</span></span></summary>
  <div class="deep-body">
    <h4 class="minihead">统一样题</h4>
    <p>输入：一个高试错场景（首测：装修开工前）的原始条款与避坑清单（合同示范文本条款 + 个人翻车记录，脱敏）→ 本地客户端协同远程大模型 + 本地模型 + 多智能体，生成防呆字段结构、条件校验公式、异常预警规则，并导出可导入飞书多维表格 / Notion / Excel 的模板包。</p>
    <div class="two">
      <div><h4 class="minihead">交付物</h4><ul><li>template-pack/*.csv（每场景一份）</li><li>table-schema.json（字段约束）</li><li>platform-mapping.json（三平台字段类型与公式）</li><li>校验报告（frictionless）与运行日志（checkpoint 记录）</li></ul></div>
      <div><h4 class="minihead">通过标准</h4><ol><li>frictionless 校验：正常模板 0 错误；坏样例必须报出 constraint / type / unique / primary-key 错误</li><li>远程模型超时 → 自动换本地模型，流程不中断，日志可见 fallback</li><li>人工退回某一段 → 只重跑该段，其余字段不变（可比对 regen 标记）</li><li>三平台导入后字段类型一致（人工截图核对，未自动化）</li></ol></div>
    </div>
    <p class="small">纳入范围：能参与上述链路任一环节的开源项目。排除：microsoft/autogen（已 archived）、exceljs/exceljs（最近提交 2024-01-12）。评分：业务适配 40 + 本地与远程协同 30 + 运行追踪与恢复 20 + 维护与许可 10；Stars 只在同分时参考。检索日期 2026-12-17 03:45–03:50（上海时间），每个项目经 listCommits 取默认分支最新 commit；查询词见 samples/verified-repos.json。</p>
  </div>
</details>'''
    return f'''
<section id="repos" class="sec">
  <div class="wrap">
    {shead("03", "GitHub 核验", "20 个开源项目，<br>只有 4 个进了试跑。", "每一个都核到默认分支最新 commit。先用能跑通的，再看可借的零件；分数只用于排序，不代替试跑。")}
    <div class="stat-chips reveal">
      <span><b>20</b> 个核验</span><span><b>4</b> 个试跑</span><span class="ok-t"><b>2</b> 实测通过</span><span class="lim-t"><b>2</b> 实测受限</span>
    </div>
    <div class="spot-grid">{''.join(spots)}</div>
    <div class="repo-tools reveal">
      <div class="filter-group" role="group" aria-label="按核验状态筛选">{filter_btns}</div>
      <div class="score-legend" aria-label="得分构成图例">
        <span><i class="lg-fit"></i>适配 40</span><span><i class="lg-collab"></i>协同 30</span><span><i class="lg-track"></i>追踪 20</span><span><i class="lg-maint"></i>维护 10</span>
      </div>
    </div>
    <p class="filter-note" id="repoCount" aria-live="polite">显示 20 / 20 个项目 · 点击任意一行展开结构图与试跑指令</p>
    <div class="repo-list">{''.join(rows_html)}</div>
    {details_html}
  </div>
</section>'''


def world_visual(gid):
    if gid == "who":
        return '''
<div class="who-vis" aria-hidden="true">
  <div class="who-phases"><span><i>1</i><b>麻醉前</b><small>Sign in</small></span><em>→</em><span><i>2</i><b>切皮前</b><small>Time out</small></span><em>→</em><span><i>3</i><b>离室前</b><small>Sign out</small></span></div>
  <div class="who-stats">
    <div><span>并发症</span><b><s>11.0%</s> → 7.0%</b><div class="mini-bars"><i style="width:100%"></i><i class="after" style="width:64%"></i></div></div>
    <div><span>死亡</span><b><s>1.5%</s> → 0.8%</b><div class="mini-bars"><i style="width:100%"></i><i class="after" style="width:53%"></i></div></div>
  </div>
</div>'''
    if gid == "aviation":
        return '''
<div class="aviation-vis" aria-hidden="true">
  <span class="ghost-year">1935</span>
  <div class="check-slip">
    <div class="slip-head">起飞前检查单 <small>示意</small></div>
    <div class="slip-row"><i>✓</i>升降舵锁 已释放</div>
    <div class="slip-row"><i>✓</i>襟翼 已设定</div>
    <div class="slip-row"><i>✓</i>配平 已确认</div>
    <div class="slip-row"><i>✓</i>燃油 已核对</div>
  </div>
</div>'''
    if gid == "fmea":
        return '''
<div class="fmea-vis" aria-hidden="true">
  <div class="fmea-eq"><span><b>S</b><small>严重度</small></span><em>×</em><span><b>O</b><small>频度</small></span><em>×</em><span><b>D</b><small>探测度</small></span><em>=</em><strong>RPN</strong></div>
  <div class="fmea-scale"><i>1</i><i>2</i><i>3</i><i class="hot">4</i><i class="hot">5</i><i class="hot">6</i><i class="hot">7</i><i class="hot">8</i><i class="hot">9</i><i class="hot">10</i></div>
</div>'''
    if gid == "poka":
        return '''
<div class="poka-vis" aria-hidden="true">
  <div class="poka-row"><span>阶段 2 · 水电</span><i>2 / 4</i></div>
  <div class="poka-bar"><i></i></div>
  <div class="poka-lock"><span class="lock-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="5" y="11" width="14" height="9" rx="2.5"/><path d="M8 11V8a4 4 0 018 0v3"/></svg></span><div><b>进入下一阶段</b><small>闸门未完成，选不了</small></div></div>
</div>'''
    if gid == "sre":
        return '''
<div class="sre-vis" aria-hidden="true">
  <div class="sre-steps"><span>发现</span><span>止损</span><span>根因</span><span class="last">行动项</span></div>
  <div class="sre-track"><i></i><i></i><i></i><i></i></div>
  <p>“written record of an incident…”<small>— Google SRE Book</small></p>
</div>'''
    if gid == "cheese":
        return '''
<div class="cheese-vis" aria-hidden="true">
  <i></i><i></i><i></i><i></i><span class="cheese-line"></span>
</div>'''
    return ""


def world_card(item):
    links = f'<a class="wsrc" href="{esc(item["url"])}" target="_blank" rel="noopener noreferrer">{esc(item["source"])} ↗</a>'
    if item.get("url2"):
        links += f'<a class="wsrc" href="{esc(item["url2"])}" target="_blank" rel="noopener noreferrer">{esc(item.get("url2Label", "来源 2"))} ↗</a>'
    pts = "".join(f"<li>{esc(p)}</li>" for p in item["points"])
    return f'''
<article class="wcard w-{item["id"]} accent-{item["accent"]} reveal">
  <div class="wcard-top"><span class="wtag">{esc(item["cat"])}</span><span class="wyear">{esc(item["year"])}</span></div>
  <h3>{esc(item["title"])}</h3>
  <div class="wmetric"><b>{esc(item["metric"])}</b><small>{esc(item["metricLabel"])}</small></div>
  {world_visual(item["id"])}
  <ul class="wpoints">{pts}</ul>
  <p class="wmap"><span>→ 这张表</span>{esc(item["mapping"])}</p>
  <div class="wsrcs">{links}</div>
</article>'''


def world_section():
    cards = "".join(world_card(x) for x in global_refs)
    return f'''
<section id="world" class="sec light">
  <div class="wrap">
    {shead("04", "全球防呆样本", "高试错行业，<br>早就把「别漏」<br>做成了制度。", "手术室、驾驶舱、汽车工厂、SRE 值班室——他们不靠记性，靠外部化的检查单、闸门和复盘。")}
    <div class="world-grid">{cards}</div>
    <p class="world-foot reveal"><span>所以，这张表不是灵感。</span>它是把手术室、驾驶舱和汽车工厂的防错机制，压进 9 个字段。</p>
  </div>
</section>'''


def validate_section():
    price_rows = [
        ("昕昕子的家", "飞书表", "39.9 元", "≈ 1.7 万", 100, "blue"),
        ("张路飞", "垂直表", "79 元", "5,565", 33, "green"),
        ("安AN", "飞书模板", "69 元", "1,616", 10, "orange"),
    ]
    price_html = ""
    for name, kind, price, sold, width, color in price_rows:
        price_html += f'''
<div class="price-row">
  <div class="price-meta"><b>{name}</b><span>{kind}</span></div>
  <div class="price-bar"><i class="pb-{color}" style="width:{width}%"></i></div>
  <div class="price-num"><b>{price}</b><span>累计已售 {sold}</span></div>
</div>'''
    return f'''
<section id="validate" class="sec">
  <div class="wrap">
    {shead("05", "7 天验证", "先卖 7 天，<br>再决定要不要继续。", "不靠感觉。上架草稿后只看三个数：咨询、成交、买家提问。下面的线是建议值，不是市场数据。")}
    <div class="val-grid">
      <article class="test-card light reveal">
        <div class="card-top"><span class="tag dark">7 天判定尺</span><span class="lbl">建议值，不是保证</span></div>
        <h3>咨询不到 3 就停；<br>过 10 且成交 3 单才继续。</h3>
        {validation_gauge()}
        <div class="rule-two">
          <div class="rule-box stop"><span>止损线</span><b>7 天咨询 &lt; 3</b><small>或首批买家提问 &gt; 2 次 / 单</small></div>
          <div class="rule-box go"><span>成功线</span><b>咨询 ≥ 10 且 成交 ≥ 3</b><small>最坏结果：7 天 0 成交，损失约 10–15 小时</small></div>
        </div>
      </article>
      <article class="price-card reveal">
        <div class="card-top"><span class="tag dark">价格对照</span><span class="lbl">第三方榜单口径</span></div>
        <h3>39.9–79 元，<br>已经有人卖得动。</h3>
        <div class="price-list">{price_html}</div>
        <div class="baseline"><span>通用 Excel 模板</span><b>中位价 3.43 元</b><small>对照，不是同类垂直表</small></div>
        <div class="rec-price"><span>建议首发价</span><b>29.9–39.9 元</b></div>
        <p class="fine">数字为第三方榜单「累计已售」，不是月销；标价 × 已售不等于收入，也未核对评价与开店时长。</p>
      </article>
    </div>
    <div class="steps3 reveal">
      <div><span class="step-n">01</span><b>写 10 条已知漏项</b><p>例如「没做闭水试验」「尾款先付」。做成漏项测试集。</p></div>
      <div><span class="step-n">02</span><b>上架草稿，本人确认</b><p>只给草稿，不自动发布；1 张表 + 10 条用例 + 4 张截图 = 可上架。</p></div>
      <div><span class="step-n">03</span><b>第 7 天看三个数</b><p>咨询、成交、提问；不看「感觉准备好了」。</p></div>
    </div>
  </div>
</section>'''


Q_SHORT = [
    "按失败代价排，不按时间顺序",
    "检查项 ×（证据 + 闸门 + 风险成本）",
    "第一次做、做错很贵的人",
    "一份 schema + 条款库，脚本生成三端",
    "漏项测试集 × 条款出处库 × 更新节奏",
    "先减少真实损失，赚钱是结果",
    "砍视图、合集、长教程、自研平台",
]


def why_section():
    principles = SEC["principles"]
    table_block = next(b for b in principles["blocks"] if b[0] == "table")
    qs = table_block[2]
    q_cards = []
    for i, (q, a) in enumerate(qs):
        parts = q.split(" ", 1)
        num, title = (parts[0], parts[1]) if len(parts) == 2 else (str(i + 1), q)
        opened = " open" if i == 0 else ""
        q_cards.append(f'''
<details class="q"{opened}>
  <summary><span class="q-num">{esc(num)}</span><span class="q-q">{esc(title)}</span><span class="q-a">{esc(Q_SHORT[i])}</span><span class="chev" aria-hidden="true"><svg viewBox="0 0 20 20" width="16" height="16" fill="none"><path d="M5 7.5l5 5 5-5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span></summary>
  <div class="q-body"><p>{esc(a)}</p></div>
</details>''')
    brief = SEC["brief"]
    return f'''
<section id="why" class="sec">
  <div class="wrap">
    {shead("06", "为什么值钱", "一张表卖 39.9 元，<br>贵在哪？", "通用 Excel 模板中位 3.43 元；垂直流程表卖 39.9–79 元。差价不来自表格，来自「已经有人替你踩过坑」的信任。")}
    <div class="why-grid">
      <aside class="why-visual light reveal">
        <figure class="photo-card dark-frame">
          <img data-img="war" alt="上线作战室，软木板上钉着带红色标记的发布检查表（AI 生成示意图）" width="640" height="480" loading="lazy">
          <figcaption><b>跨部门上线</b><span>回滚预案是风险成本最高的一行 · 示意图（AI 生成）</span></figcaption>
        </figure>
        <div class="why-quote">
          <span class="lbl">第一性原理</span>
          <blockquote>损失发生在<br>「漏做的那一步」。</blockquote>
          <p>所以结构按失败代价排，不按时间顺序排。</p>
          <div class="why-chips"><span>按失败代价排序</span><span>证据字段</span><span>闸门阻断</span></div>
        </div>
      </aside>
      <div class="q-list reveal">{''.join(q_cards)}</div>
    </div>
    <div class="action-strip reveal">
      <div><span class="lbl">结论与行动</span><h3>先做一张表，别做一套平台。</h3></div>
      <ol>
        <li>首发只做「装修开工前 30 天」一张表，三平台同源生成。</li>
        <li>本周写完 10 条已知漏项用例和条款出处表，再开始做截图。</li>
        <li>上架草稿交给本人确认；7 天按成功线 / 止损线（建议值）判定。</li>
      </ol>
    </div>
    <details class="deep reveal">
      <summary><span>产品底稿：专家四问、一手素材与重写后的需求</span><span class="deep-hint"><span class="when-closed">展开</span><span class="when-open">收起</span></span></summary>
      <div class="deep-body prose">{render_blocks(brief["blocks"])}</div>
    </details>
  </div>
</section>'''


def scale_section():
    scale = SEC["scale"]
    levers = [
        ("A", "单一来源", "30×", "一份 Table Schema 生成三平台；手工建字段 2–3 h → 约 5 min", 86, "blue"),
        ("B", "防呆原子库", "2×", "付款节点、签字验收、证据拍照跨场景复用；15/29 行是同类结构", 58, "green"),
        ("C", "只审差异", "5×", "AI 起草 + 校验通过后，人只看被 Eval 标出的行；审核 1 h → 10–15 min", 69, "purple"),
        ("D", "漏项回归", "持续", "CI 跑 frictionless + 漏项用例；回看时间趋近 0", 100, "orange"),
    ]
    lever_html = "".join(f'''
<div class="lever">
  <span class="lever-k">{k}</span>
  <div class="lever-main"><div class="lever-top"><b>{name}</b><strong>{mult}</strong></div><p>{desc}</p><div class="lever-bar"><i class="lb-{color}" style="width:{w}%"></i></div></div>
</div>''' for k, name, mult, desc, w, color in levers)
    return f'''
<section id="scale" class="sec light">
  <div class="wrap">
    {shead("07", "百倍杠杆", "100 倍提升，<br>不在代码里。", "机器环节已经是毫秒级：4 场景 29 行生成 + 校验 0.16 秒；LangGraph 全流程 0.011 秒。瓶颈 99% 在人工。")}
    <div class="scale-grid">
      <article class="scale-hero reveal">
        <span class="tag-soft dark">真实运行数据（本机）</span>
        <b class="huge">99%</b>
        <h3>的瓶颈在人工。</h3>
        <p>要提升 100 倍，不是让代码更快，而是删掉或复用人工步骤。</p>
        <div class="metric-pair"><div><b>0.16 s</b><span>生成 + 校验 29 行</span></div><div><b>0.011 s</b><span>LangGraph 全流程</span></div><div><b>6 处</b><span>坏样例错误定位</span></div></div>
      </article>
      <article class="levers reveal">
        <div class="card-top"><span class="tag dark">四个杠杆</span><span class="lbl">A × B × C 叠加估算</span></div>
        {lever_html}
      </article>
    </div>
    <div class="formula-strip reveal">
      <div><span>理论叠加上限</span><b>30 × 2 × 5 ≈ <em>300×</em></b></div>
      <div><span>保守目标</span><b><em>100×</em></b></div>
      <div><span>状态</span><b class="not-done">未改代码 · 待本人确认</b></div>
    </div>
    <details class="deep reveal">
      <summary><span>完整数据与 A/B/C/D 验证方法</span><span class="deep-hint"><span class="when-closed">展开</span><span class="when-open">收起</span></span></summary>
      <div class="deep-body prose">{render_blocks(scale["blocks"])}</div>
    </details>
  </div>
</section>'''


def notes_section():
    risk_cards = "".join(f'''
<article class="risk-item">
  <span class="rno">{i + 1:02d}</span>
  <div><h3>{esc(a)}</h3><p><b>做法</b>{esc(b)}</p><p><b>信号</b>{esc(c)}</p></div>
</article>''' for i, (a, b, c) in enumerate(RISKS))
    model_cards = "".join(
        f'<article class="model"><div class="model-top"><span class="mno">{i + 1:02d}</span><b>{esc(a)}</b></div><p>{esc(b)}</p><span class="mcheck">{esc(c)}</span></article>'
        for i, (a, b, c) in enumerate(MODELS))
    extra_cards = "".join(
        f'<article class="model extra"><div class="model-top"><span class="mno">+{i + 1}</span><b>{esc(a)}</b></div><p>{esc(b)}</p><span class="mcheck">补充</span></article>'
        for i, (a, b) in enumerate(EXTRA))
    salary_html = render_blocks(SEC["salary"]["blocks"])
    return f'''
<section id="notes" class="sec">
  <div class="wrap">
    {shead("08", "操盘备忘", "把这件事做成之前，<br>先拆掉 20 个坑。", "每一项风险都给出本方向的具体做法和可检测信号；思维模型逐项核对，缺的补上；四档年薪的用法也放在这里。")}
    <div class="seg notes-seg reveal" id="notesTabs" role="tablist" aria-label="切换操盘备忘">
      <span class="seg-ind" aria-hidden="true"></span>
      <button type="button" role="tab" data-tab="risks" class="on" aria-selected="true">20 个风险</button>
      <button type="button" role="tab" data-tab="models" aria-selected="false">26 个思维模型</button>
      <button type="button" role="tab" data-tab="salary" aria-selected="false">四档年薪的用法</button>
    </div>
    <div class="tab-panel" id="panel-risks" role="tabpanel">
      <div class="risk-grid reveal">{risk_cards}</div>
    </div>
    <div class="tab-panel" id="panel-models" role="tabpanel" hidden>
      <p class="panel-lead">20 个原始模型逐项对照网站内容；原清单缺少针对「防错」的模型，补充 6 个。</p>
      <div class="model-grid reveal">{model_cards}{extra_cards}</div>
    </div>
    <div class="tab-panel prose panel-salary" id="panel-salary" role="tabpanel" hidden>
      <p class="panel-lead">区别不在 prompt，而在谁定义裁判、谁掌握验证回路。下面每一档都落到方向 06 上。</p>
      {salary_html}
    </div>
  </div>
</section>'''


def design_rules_html():
    rules = [
        ("01", "只动 transform 和 opacity", "出现、切换、路径绘制、数字滚动，全部不触发布局；CSS 里没有一条 transition: all。", ["WIG", "Motion", "GSAP"]),
        ("02", "圆角同心，边框清楚", "外卡 28px → 内卡 18px → 控件胶囊；半透明描边 + 双层阴影，不靠发光。", ["Apple HIG", "Radix", "Tailwind"]),
        ("03", "状态不只靠颜色", "通过 / 受限 / 文档可见，同时给文字标签、色块和图形符号；色弱也能读。", ["USWDS", "GOV.UK", "Carbon"]),
        ("04", "键盘与触控优先", "原生 button / a / details；:focus-visible 清晰可见；移动端点击区 ≥ 44px。", ["Ariakit", "Headless UI", "Primer"]),
        ("05", "图像必须带信息", "每张图配一句结论式图注；AI 示意图明确标注，不冒充现场照片。", ["Excalidraw", "Tldraw", "appleslides 参考"]),
        ("06", "动效有节制且可关闭", "只用于状态切换与因果反馈；prefers-reduced-motion 下直接到终态，不自动轮播。", ["WIG", "Reveal.js", "Slidev"]),
    ]
    rule_cards = "".join(f'''
<article class="rule">
  <span class="rule-n">{n}</span>
  <h3>{t}</h3>
  <p>{d}</p>
  <div class="rule-src">{''.join(f'<span>{s}</span>' for s in src)}</div>
</article>''' for n, t, d, src in rules)
    cats = ["规范", "组件", "动效", "数据"]
    groups = []
    for cat in cats:
        items = [r for r in design_refs["repos"] if r["cat"] == cat]
        items.sort(key=lambda x: -x["stars"])
        lis = "".join(
            f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener noreferrer"><b>{esc(r["name"])}</b>'
            f'<span>★ {r["stars"]:,} · {esc(r["use"])}</span></a></li>' for r in items)
        groups.append(f'<div class="ref-col"><h4>{cat}<span>{len(items)}</span></h4><ol>{lis}</ol></div>')
    return f'''
<div class="design-head reveal">
  <span class="lbl">DESIGN NOTES · 2026-12-17</span>
  <h3>扫了 50 个 GitHub 高星设计项目，<br>最后只留下 6 条规则。</h3>
  <p>参考对象包括 Vercel Web Interface Guidelines、Apple HIG 审核 Skill、Radix、Headless UI、shadcn/ui、Motion、GSAP、Reveal.js、Slidev、Excalidraw、D3 / ECharts、Carbon、GOV.UK 等。<b>不是换一套皮，是把交互和动效的红线写进实现。</b></p>
  <div class="audit-chips"><span>0 个 transition: all</span><span>0 个紫蓝渐变</span><span>0 个自动轮播</span><span>0 个无标签图标按钮</span><span>0 个依赖外部字体</span></div>
</div>
<div class="rule-grid reveal">{rule_cards}</div>
<details class="deep reveal">
  <summary><span>展开 50 个设计参考项目（含星标与可借鉴点）</span><span class="deep-hint"><span class="when-closed">展开</span><span class="when-open">收起</span></span></summary>
  <div class="deep-body">
    <p class="small">{esc(design_refs["note"])} 数据文件：<a href="samples/design-references.json">samples/design-references.json</a></p>
    <div class="ref-grid">{''.join(groups)}</div>
  </div>
</details>'''


VERIFY = [
    ("h3", "这个网站的价值"),
    ("ul", ["把方向 06 从「卖表格」改写成「卖经过校验的防呆结构」，并给出可执行的 7 天验证方法。",
            "提供一套能直接下载的模板包（4 场景 CSV + schema + 三平台映射）和可复跑的校验脚本。",
            "为 HMI 作品集提供一个「状态机 + 防呆 + 异常分支」的完整案例素材。"]),
    ("h3", "有效性怎么验证"),
    ("table", ["要验证什么", "指标", "数据从哪里来", "当前状态"], [
        ["模板结构是否可靠", "frictionless 0 错误；坏样例被拦下", "trials/t3_out.json", "已实测"],
        ["异常分支是否可恢复", "超时 fallback、退回只重跑一段", "trials/t1_out.json", "已实测（桩模型）"],
        ["漏项检测是否有用", "已知漏项集检出率 = 100%", "evals/known_misses（待本人补 10 条）", "未开始"],
        ["买家是否愿意付费", "7 天咨询数 / 成交数 / 退款数", "平台后台（本人查看）", "未上架"],
        ["买家是否真的用起来", "首周勾选进度 ≥30% 的买家占比", "买家授权分享（可选）", "未开始"],
        ["三平台是否一致", "导入后字段类型逐项对照截图", "本人在飞书/Notion/Excel 中导入", "未实测"],
    ]),
    ("h3", "必要性怎么判断"),
    ("ul", ["对照组：通用 Excel 模板中位 3.43 元（第三方榜单口径）。如果你的表卖不出高于 9.9 元，就说明「垂直+防呆」没有被买家感知，应止损。",
            "止损线（建议值）：上架 7 天咨询 <3，或首批买家平均提问 >2 次/单。",
            "成功线（建议值）：7 天咨询 ≥10 且成交 ≥3。以上都是建议值，不是已验证的市场数据。"]),
    ("h3", "证据口径"),
    ("ul", ["小红书数字均为第三方榜单「累计已售」，不是月销，也未核对评价与开店时长；标价×已售不能当收入。",
            "GitHub 数据取自 2026-12-17 03:45–03:50（上海时间）的 API 查询；Stars 会变化。",
            "风险成本金额是示意估算（推断），用于排序与演示，不是理赔或市场数据。",
            "页面中的照片为 AI 生成的示意图，不是真实现场；本站未包含视频。"]),
]


def evidence_section():
    rounds_html = "".join(f'''
<details class="round">
  <summary><span class="r-tag">R{r["r"]}</span><b>{esc(r["title"])}</b><span class="r-result">{esc(r["result"])}</span><span class="chev" aria-hidden="true"><svg viewBox="0 0 20 20" width="16" height="16" fill="none"><path d="M5 7.5l5 5 5-5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span></summary>
  <div class="r-body"><p><b>发现</b>{esc(r["found"])}</p><p><b>改动</b>{esc(r["change"])}</p><p class="mono"><b>检查</b>{esc(r["check"])}</p></div>
</details>''' for r in sorted(ROUNDS, key=lambda x: x["r"]))
    files = [
        ("CSV", "4 个场景模板", "renovation · wedding · launch · visa", "samples/template-pack/renovation.csv"),
        ("JSON", "table-schema.json", "9 个字段约束 + primaryKey", "samples/table-schema.json"),
        ("JSON", "platform-mapping.json", "飞书 / Notion / Excel 映射", "samples/platform-mapping.json"),
        ("JSON", "ranked-repos.json", "20 个项目的评分与证据", "samples/ranked-repos.json"),
        ("MD", "report.md", "完整长文报告", "report.md"),
        ("JSON", "t1_out.json", "LangGraph 7 个 checkpoint", "trials/t1_out.json"),
        ("JSON", "t2_out.json", "instructor 校验输出", "trials/t2_out.json"),
        ("JSON", "t3_out.json", "frictionless 校验报告", "trials/t3_out.json"),
    ]
    file_tiles = "".join(f'''
<a class="file" href="{href}" target="_blank" rel="noopener">
  <span class="ftype">{ft}</span><b>{title}</b><small>{sub}</small>
</a>''' for ft, title, sub, href in files)
    verify_html = render_blocks(VERIFY)
    return f'''
<section id="evidence" class="sec">
  <div class="wrap">
    {shead("09", "证据与设计", "方法和证据，<br>全部摊开。", "不编造成交、价格或实测结果。金额是示意估算，照片是 AI 示意图；每条推断都标出来，每个文件都能点开。")}
    <div class="ev-grid">
      <div class="dl-card light reveal">
        <div class="card-top"><span class="tag dark">下载与复核</span><span class="lbl">全部为仓库内静态文件</span></div>
        <h3>不用信我们，直接跑。</h3>
        <div class="file-grid">{file_tiles}</div>
        <p class="small">脚本：<a href="trials/t1_langgraph.py">t1_langgraph.py</a> · <a href="trials/t2_instructor_schema.py">t2_instructor_schema.py</a> · <a href="trials/t3_template_pack.py">t3_template_pack.py</a> · <a href="samples/table-schema.json">table-schema.json</a> · <a href="iterations/ROUND_LOG.md">ROUND_LOG.md</a></p>
      </div>
      <div class="ev-stats reveal">
        <div class="ev-stat"><b>29<span>/29</span></b><span>行模板校验通过</span><i>frictionless</i></div>
        <div class="ev-stat"><b>6<span>处</span></b><span>坏样例错误定位</span><i>4 种错误类型</i></div>
        <div class="ev-stat"><b>7<span>个</span></b><span>LangGraph checkpoint</span><i>interrupt 可续跑</i></div>
        <div class="ev-stat"><b>0.011<span>s</span></b><span>全流程（桩模型）</span><i>实测日志</i></div>
      </div>
    </div>
    <div class="design-block reveal">{design_rules_html()}</div>
    <div class="iter-block reveal">
      <div class="iter-head"><span class="lbl">ITERATION LOG</span><h3>去 AI 味，不靠形容词，靠每轮检查。</h3><p>每轮写发现、改动、检查结果；检查由脚本或截图跑出，原始记录见 <a href="iterations/ROUND_LOG.md">iterations/ROUND_LOG.md</a>。</p></div>
      <div class="round-list">{rounds_html}</div>
    </div>
    <div class="verify-block reveal">
      <span class="lbl">VERIFY</span>
      <h3>价值、有效性与数据口径</h3>
      <div class="prose">{verify_html}</div>
    </div>
  </div>
</section>'''


def build_md():
    md = ["# 方向 06｜最贵的那一步：高试错成本防呆流程表 — 完整报告", "",
          "在线：https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/", "",
          "> 金额是示意估算，照片是 AI 生成的示意图；所有推断与建议值均明确标注。", ""]

    def add_sec(no, title, lead, blocks):
        md.append(f"## {no} {title}")
        if lead:
            md.append(lead)
            md.append("")
        md.append(render_blocks(blocks, md=True))
        md.append("")

    add_sec("01", "深度重写需求", SEC["brief"]["lead"], SEC["brief"]["blocks"])
    add_sec("02", "四档年薪的 AI 用法", SEC["salary"]["lead"], SEC["salary"]["blocks"])

    md += ["## 03 GitHub 20 个项目：统一样题与排名",
           "检索日期 2026-12-17 03:45–03:50（上海时间）；查询词见 samples/verified-repos.json。每个项目都经 listCommits 取到默认分支最新 commit。", "",
           "### 统一样题",
           "输入：一个高试错场景（首测：装修开工前）的原始条款与避坑清单（合同示范文本条款 + 个人翻车记录，脱敏）→ 本地客户端协同远程大模型 + 本地模型 + 多智能体，生成防呆字段结构、条件校验公式、异常预警规则，并导出可导入飞书多维表格 / Notion / Excel 的模板包。", "",
           "**交付物**",
           "- template-pack/*.csv（每场景一份）", "- table-schema.json（字段约束）",
           "- platform-mapping.json（三平台字段类型与公式）", "- 校验报告（frictionless）与运行日志（checkpoint 记录）", "",
           "**通过标准**",
           "1. frictionless 校验：正常模板 0 错误；坏样例必须报出 constraint / type / unique / primary-key 错误",
           "2. 远程模型超时 → 自动换本地模型，流程不中断，日志可见 fallback",
           "3. 人工退回某一段 → 只重跑该段，其余字段不变（可比对 regen 标记）",
           "4. 三平台导入后字段类型一致（人工截图核对，未自动化）", "",
           "排除：microsoft/autogen（已 archived）、exceljs/exceljs（最近提交 2024-01-12）。实纳 20 个。", "",
           "| # | 项目 | commit | 日期 | ★ | 许可 | 适配/协同/追踪/维护 | 总分 | 状态 |",
           "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['rank']} | [{r['name']}](https://github.com/{r['name']}) | {r['sha']} | {r['date']} | {r['stars']} | {r['lic']} | {r['fit']}/{r['collab']}/{r['track']}/{r['maint']} | {r['score']} | {r['status']} |" for r in repos]
    md += ["", "### 试跑结果",
           "- LangGraph：实测通过（trials/t1_out.json，7 个 checkpoint，0.011 s，退回 C2 只重跑 C2）",
           "- instructor：实测受限（Schema 校验本地通过，真实 LLM 调用缺 Key）",
           "- n8n：实测受限（npm 2.50.14 可见，无 Docker 未启动）",
           "- frictionless：实测通过（trials/t3_out.json，4 套模板 29 行 0 错误，坏样例 6 处 4 类）", ""]
    for r in repos:
        md += [f"#### #{r['rank']:02d} {r['name']}", f"- 核心机制：{r['mech']}", f"- 可借用：{r['borrow']}",
               f"- 位置与调度：{r['where']}", f"- 证据：{r['ev']}", f"- 图：diagrams/repo-{r['rank']:02d}.svg",
               f"- 试跑：{BT}{r['cmd']}{BT}", ""]
    md += ["最值得移植：LangGraph checkpoint + interrupt 人工闸门（退回只重跑被退回段）。三分支总图：diagrams/branch-flows.svg。", ""]

    md += ["## 04 全球防呆样本", "手术室、驾驶舱、汽车工厂、SRE 值班室——他们不靠记性，靠外部化的检查单、闸门和复盘。", ""]
    for g in global_refs:
        md += [f"### {g['title']}（{g['cat']} · {g['year']}）", f"- 关键数字：{g['metric']} — {g['metricLabel']}"]
        md += [f"- {p}" for p in g["points"]]
        md += [f"- 对应这张表：{g['mapping']}", f"- 来源：{g['source']} ({g['url']})", ""]

    md += ["## 05 漏项检测器",
           "交互式防呆流程表：4 个场景切换、勾选实时计算遗漏风险成本、最该先补的 3 项、三平台字段结构、CSV 下载。数据全部在本地 JS 中计算，金额为示意估算。", ""]
    add_sec("06", "第一性原理 7 问", SEC["principles"]["lead"], SEC["principles"]["blocks"])
    md += ["## 07 7 天验证（建议值，不是市场数据）",
           "- 成功线：7 天咨询 ≥ 10 且成交 ≥ 3。",
           "- 止损线：7 天咨询 < 3，或首批买家提问 > 2 次 / 单。",
           "- 价格对照：同类样本 39.9 / 79 / 69 元（第三方榜单累计已售 ≈1.7 万 / 5,565 / 1,616）；通用 Excel 模板中位 3.43 元作对照；建议首发 29.9–39.9 元。",
           "- 7 天 0 成交的最坏结果：损失约 10–15 小时，可接受。", ""]
    add_sec("08", "100 倍能力提升分析（未改代码）", SEC["scale"]["lead"], SEC["scale"]["blocks"])
    md += ["## 09 20 项风险\n\n| # | 风险 | 做法 | 检测信号 |\n|---|---|---|---|"]
    md += [f"| {i + 1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(RISKS)]
    md += ["", "## 10 思维模型\n\n| # | 模型 | 落点 | 核对 |\n|---|---|---|---|"]
    md += [f"| {i + 1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(MODELS)]
    md += ["", "补充模型："] + [f"- {a}：{b}" for a, b in EXTRA]
    md += ["", "## 11 迭代记录", "共 10 轮，原始记录见 iterations/ROUND_LOG.md。", ""]
    md += [f"- R{x['r']} {x['title']}：{x['change']}（检查：{x['check']} → {x['result']}）" for x in sorted(ROUNDS, key=lambda x: x["r"])]
    md += ["", "## 12 设计校准：50 个 GitHub 高星设计项目 → 6 条规则", "",
           "- 参考仓库：samples/design-references.json（2026-12-17 通过 GitHub GraphQL API 扫描，星标为当时数值）",
           "- 规则：只动 transform/opacity；圆角同心 + 清楚边框；状态不只靠颜色；键盘与触控优先；图像必须带信息；动效有节制且可关闭。",
           "- 实现检查：0 个 transition: all 声明；0 个紫蓝渐变；0 个自动轮播；0 个无标签图标按钮；0 个外部字体依赖。",
           "- 参考 appleslides.com 的深色舞台、圆角卡片、侧栏目录和大幅图卡；不使用 Apple 商标或受版权保护的幻灯片图片。", ""]
    md += ["## 13 价值、有效性与数据口径", ""]
    md.append(render_blocks(VERIFY, md=True))
    return "\n".join(md)

def page():
    body = [
        rail_html(),
        '<main id="main">',
        hero_section(),
        detector_section(),
        workflow_section(),
        repos_section(),
        world_section(),
        validate_section(),
        why_section(),
        scale_section(),
        notes_section(),
        evidence_section(),
        '</main>',
        f'''<footer class="foot">
  <div class="wrap foot-in">
    <div><b>最贵的那一步</b><span>方向 06 · 2026-12-17 · 研究站，不是模板商城</span></div>
    <div class="foot-links"><a href="report.md">完整报告</a><a href="samples/ranked-repos.json">排名数据</a><a href="samples/design-references.json">50 个设计参考</a><a href="https://github.com/wulinjun007/sidebiz-06-high-stakes-workflow-templates" target="_blank" rel="noopener noreferrer">GitHub ↗</a><a href="#top">回到顶部 ↑</a></div>
  </div>
</footer>''',
    ]
    return f'''<!doctype html>
<html lang="zh-CN" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>最贵的那一步 · 高试错成本防呆流程表 — SIDEBIZ 06</title>
<meta name="description" content="装修、婚礼、跨部门上线、签证的防呆流程表：交互漏项检测器、20 个 GitHub 项目核验、全球防呆样本、7 天验证方案。">
<meta name="theme-color" content="#08080a">
<meta name="color-scheme" content="dark light">
<meta property="og:title" content="最贵的那一步 · 高试错成本防呆流程表">
<meta property="og:description" content="装修、婚礼、跨部门上线、签证的防漏检查表：交互漏项检测器、20 个 GitHub 项目核验、全球防呆样本、7 天验证。">
<meta property="og:type" content="website">
<meta property="og:url" content="https://wulinjun007.github.io/sidebiz-06-high-stakes-workflow-templates/">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%231d1d1f'/%3E%3Cpath d='M18 33l9 9 19-21' fill='none' stroke='%23f5f5f7' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
<link rel="stylesheet" href="styles.css">
<script>document.documentElement.classList.remove('no-js');document.documentElement.classList.add('js');</script>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
{"".join(body)}
<script src="data.js"></script>
<script src="assets-data-hero.js"></script>
<script src="assets-data-site.js"></script>
<script src="assets-data-war.js"></script>
<script src="app.js"></script>
</body>
</html>'''


if __name__ == "__main__":
    (ROOT / "diagrams" / "branch-flows.svg").write_text(branch_svg(), encoding="utf-8")
    (ROOT / "index.html").write_text(page(), encoding="utf-8")
    (ROOT / "report.md").write_text(build_md(), encoding="utf-8")
    print("built", len(repos), "repos;", (ROOT / "index.html").stat().st_size, "bytes index;",
          (ROOT / "report.md").stat().st_size, "bytes report")
