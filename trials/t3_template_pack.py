# 生成可导入模板包 + frictionless 校验（实测，本地无需 Key）
import json, csv, time, hashlib
from pathlib import Path
from frictionless import Resource, Schema, validate
ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "samples"; P = S / "template-pack"; P.mkdir(parents=True, exist_ok=True)
# 风险成本为示意估算（推断），用于排序与演示，不是市场或理赔数据
SCENES = {
 "renovation": {"label": "装修开工", "items": [
  ["设计","量房复尺与图纸签字","合同",6000,"图纸未签字即施工，返工责任不清"],
  ["合同","增项单价与上限写入合同","合同",12000,"增项无上限是常见超支来源"],
  ["水电","管线走向拍照留档(封槽前)","现场",5000,"后期打孔击穿水管"],
  ["防水","闭水试验48小时+签字","验收",15000,"渗漏到楼下，拆砖重做"],
  ["瓷砖","进场开箱验色号批次","验收",4000,"色差批次混贴"],
  ["吊顶","检修口位置预留","现场",2500,"设备无法检修"],
  ["付款","按节点付款不超进度","资金",20000,"预付过多，停工无制约"],
  ["收尾","竣工验收+保修单","验收",8000,"保修期内推诿"]]},
 "wedding": {"label": "婚礼筹备", "items": [
  ["预算","总预算与各项上限","资金",10000,"后期加项失控"],
  ["场地","场地合同含延时/取消条款","合同",15000,"改期定金不退"],
  ["供应商","四大金刚到场时间书面确认","合同",6000,"摄像迟到错过仪式"],
  ["流程","当日分钟级流程表+负责人","现场",3000,"环节空档"],
  ["彩排","前一天彩排走位","现场",2000,"入场音乐错位"],
  ["物资","戒指/证件/红包清单交接人","现场",5000,"关键物品遗落"],
  ["备案","雨天/停电备选方案","风险",8000,"户外仪式无备选"]]},
 "launch": {"label": "跨部门上线", "items": [
  ["范围","需求冻结与变更流程","合同",30000,"临上线插需求"],
  ["测试","回归用例通过率门槛","验收",50000,"线上事故"],
  ["灰度","灰度比例与观察指标","风险",40000,"全量后才发现问题"],
  ["回滚","回滚预案演练过一次","风险",80000,"回滚脚本从未跑过"],
  ["通知","客服/运营话术同步","现场",8000,"用户咨询无人能答"],
  ["权限","上线窗口与审批人在线","合同",10000,"卡审批延误"],
  ["监控","告警阈值与值班表","风险",30000,"凌晨故障无人响应"]]},
 "visa": {"label": "签证/留学递签", "items": [
  ["材料","护照有效期>6个月","材料",3000,"拒收重约"],
  ["材料","资金证明冻结期满足要求","材料",8000,"拒签影响后续记录"],
  ["材料","在职/在读证明含联系人","材料",2000,"核查失败"],
  ["翻译","非英文材料翻译件","材料",1500,"补材料延误"],
  ["预约","递签预约与机票不早于结果","资金",6000,"机票作废"],
  ["表格","申请表与材料信息一致","验收",8000,"信息不一致被拒"],
  ["行程","行程单与酒店可取消","资金",2500,"取消费损失"]]}
}
schema = {"fields": [
 {"name":"id","type":"string","constraints":{"required":True,"unique":True,"pattern":"^[A-Z]{2}-\\d{2}$"}},
 {"name":"stage","type":"string","constraints":{"required":True}},
 {"name":"item","type":"string","constraints":{"required":True,"minLength":4}},
 {"name":"kind","type":"string","constraints":{"required":True,"enum":["合同","现场","验收","资金","风险","材料"]}},
 {"name":"status","type":"string","constraints":{"required":True,"enum":["未开始","进行中","已完成","已退回"]}},
 {"name":"risk_cost_cny","type":"integer","constraints":{"required":True,"minimum":0}},
 {"name":"evidence","type":"string"},
 {"name":"due","type":"date"},
 {"name":"why","type":"string"}], "primaryKey":["id"]}
(S/"table-schema.json").write_text(json.dumps(schema, ensure_ascii=False, indent=1), encoding="utf-8")
pref = {"renovation":"RN","wedding":"WD","launch":"LC","visa":"VS"}
t0 = time.perf_counter(); report = {}
for k, sc in SCENES.items():
    fp = P / f"{k}.csv"
    with fp.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow([x["name"] for x in schema["fields"]])
        for i, (st, it, kind, cost, why) in enumerate(sc["items"], 1):
            w.writerow([f"{pref[k]}-{i:02d}", st, it, kind, "未开始", cost, "", "2027-01-15", why])
    rep = validate(Resource(path=fp.name, basepath=str(P), schema=Schema.from_descriptor(schema)))
    report[k] = {"rows": len(sc["items"]), "valid": rep.valid, "errors": len(rep.flatten(["type"]))}
gen_s = time.perf_counter() - t0
bad = P / "_bad_example.csv"
with bad.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow([x["name"] for x in schema["fields"]])
    w.writerow(["RN-01","防水","闭水","验收","done",-5,"","2027-13-40",""])
    w.writerow(["RN-01","付款","按节点付款","资金","未开始",20000,"","2027-01-15",""])
brep = validate(Resource(path=bad.name, basepath=str(P), schema=Schema.from_descriptor(schema)))
report["_bad_example"] = {"valid": brep.valid, "error_types": sorted(set(t[0] for t in brep.flatten(["type"]))), "error_msgs": [t[0] for t in brep.flatten(["type","message"])][:8], "first_msgs":[t[1][:90] for t in brep.flatten(["type","message"])][:6]}
# 平台字段映射（文档口径；导入需本人在飞书/Notion 中确认）
mapping = {"feishu_bitable": {"status":"单选 SingleSelect","risk_cost_cny":"数字 Number","due":"日期 DateTime","evidence":"附件 Attachment","kind":"单选 SingleSelect","遗漏风险":"公式 Formula: IF([status]!=\"已完成\",[risk_cost_cny],0)"},
           "notion": {"status":"Status","risk_cost_cny":"Number","due":"Date","evidence":"Files & media","kind":"Select","遗漏风险":"Formula: if(prop(\"status\") != \"已完成\", prop(\"risk_cost_cny\"), 0)"},
           "excel": {"status":"数据验证-序列","risk_cost_cny":"数据验证-整数>=0","due":"数据验证-日期","遗漏风险":"=IF(E2<>\"已完成\",F2,0)","条件格式":"遗漏风险>=10000 标红"}}
(S/"platform-mapping.json").write_text(json.dumps(mapping, ensure_ascii=False, indent=1), encoding="utf-8")
(S/"scenes.json").write_text(json.dumps(SCENES, ensure_ascii=False), encoding="utf-8")
report["_timing_s"] = round(gen_s, 3)
report["_pack_bytes"] = sum(p.stat().st_size for p in P.glob("*.csv"))
print(json.dumps(report, ensure_ascii=False, indent=1))
