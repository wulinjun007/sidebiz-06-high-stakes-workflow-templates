# 部分实测：instructor 依赖的 Pydantic 校验与“错误回灌重试”文本；真实 LLM 调用缺 Key → 实测受限
import json, instructor
from pydantic import BaseModel, field_validator, ValidationError
from typing import Literal, List

class Field(BaseModel):
    name: str
    type: Literal["checkbox", "single_select", "date", "number", "formula", "text"]
    required: bool
    risk_cost_cny: int
    @field_validator("risk_cost_cny")
    @classmethod
    def pos(cls, v):
        if v < 0: raise ValueError("风险成本不能为负")
        return v

class Template(BaseModel):
    scene: str
    fields: List[Field]
    @field_validator("fields")
    @classmethod
    def need_gate(cls, v):
        if not any(f.type == "checkbox" and f.required for f in v):
            raise ValueError("至少需要 1 个必填 checkbox 作为防呆闸门")
        return v

good = {"scene": "装修", "fields": [{"name": "闭水试验48h", "type": "checkbox", "required": True, "risk_cost_cny": 8000}]}
bad = {"scene": "装修", "fields": [{"name": "闭水试验", "type": "bool", "required": False, "risk_cost_cny": -1}]}
res = {"instructor_version": instructor.__version__, "good_ok": bool(Template.model_validate(good))}
try:
    Template.model_validate(bad)
except ValidationError as e:
    res["bad_errors"] = [x["msg"] for x in e.errors()]
res["json_schema_keys"] = list(Template.model_json_schema()["$defs"]["Field"]["properties"].keys())
res["llm_call"] = "实测受限：本机无 OPENAI_API_KEY / 无 Ollama 服务，未发起 instructor.from_provider(...).create(response_model=Template, max_retries=2)"
print(json.dumps(res, ensure_ascii=False, indent=1))
