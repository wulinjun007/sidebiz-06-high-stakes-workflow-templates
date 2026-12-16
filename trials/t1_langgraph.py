# 实测：LangGraph checkpoint + interrupt + 超时分支 + 人工退回仅重跑被退回段（无 LLM，用确定性桩函数代替模型）
import json, hashlib, time
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

class S(TypedDict, total=False):
    clauses: list
    fields: dict
    attempts: int
    log: list
    rejected: list

FAIL_ONCE = {"remote": True}

def parse(s):
    return {"log": s.get("log", []) + ["parse"], "attempts": 0}

def gen(s):
    log = s["log"] + ["gen"]
    # 模拟：远程模型第一次超时，切到本地模型（这里是桩）
    if FAIL_ONCE["remote"]:
        FAIL_ONCE["remote"] = False
        log.append("remote_timeout->fallback_local")
    rej = set(s.get("rejected") or [])
    fields = dict(s.get("fields") or {})
    for c in s["clauses"]:
        if c["id"] in fields and c["id"] not in rej:
            continue  # 未被退回的段不重跑
        fields[c["id"]] = {"name": c["text"][:12], "type": "single_select" if "是否" in c["text"] else "date" if "日期" in c["text"] else "checkbox",
                           "required": True, "regen": c["id"] in rej}
    return {"fields": fields, "log": log, "attempts": s.get("attempts", 0) + 1, "rejected": []}

def review(s):
    decision = interrupt({"fields": list(s["fields"].keys())})
    if decision.get("reject"):
        return Command(goto="gen", update={"rejected": decision["reject"], "log": s["log"] + ["human_reject:" + ",".join(decision["reject"])]})
    return Command(goto=END, update={"log": s["log"] + ["human_approve"]})

g = StateGraph(S)
g.add_node("parse", parse); g.add_node("gen", gen); g.add_node("review", review)
g.add_edge(START, "parse"); g.add_edge("parse", "gen"); g.add_edge("gen", "review")
app = g.compile(checkpointer=InMemorySaver())
cfg = {"configurable": {"thread_id": "reno-001"}}
clauses = [{"id": "C1", "text": "水电改造前是否完成管线拍照留档"}, {"id": "C2", "text": "瓷砖进场日期与防水闭水试验48小时"}, {"id": "C3", "text": "尾款支付前完成竣工验收签字"}]
t0 = time.time()
r1 = app.invoke({"clauses": clauses}, cfg)
pending = r1.get("__interrupt__")
r2 = app.invoke(Command(resume={"reject": ["C2"]}), cfg)
r3 = app.invoke(Command(resume={"approve": True}), cfg)
hist = list(app.get_state_history(cfg))
out = {"log": r3["log"], "regen_flags": {k: v["regen"] for k, v in r3["fields"].items()}, "checkpoints": len(hist), "interrupt_seen": bool(pending),
       "fields_hash": hashlib.sha256(json.dumps(r3["fields"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12], "seconds": round(time.time() - t0, 3)}
print(json.dumps(out, ensure_ascii=False, indent=1))
