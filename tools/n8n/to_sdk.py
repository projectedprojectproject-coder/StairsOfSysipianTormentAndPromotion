"""n8n 워크플로 JSON → n8n Workflow SDK 코드 (n8n Cloud의 MCP 도구 create_workflow_from_code · update_workflow가 받는 꼴).

  python tools/n8n/to_sdk.py tools/n8n/cloud/stairs_design_loop.json > out.js

- 노드마다 node()/trigger() 하나, 스위치는 switchCase() + onCase(출력 번호, 다음 노드), 합류는 merge() + .input(번호).
- 자격 증명 이름이 있는 노드는 newCredential('<이름>') — n8n에서 그 이름의 자격 증명을 만들어 고른다 (값은 사람이 넣는다).
- 간선은 하나씩 .add(보내는 노드).to(받는 노드) 로 잇는다 (되돌아가는 간선 · 갈래 · 합류를 그대로).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TRIGGERS = {"n8n-nodes-base.formTrigger", "n8n-nodes-base.webhook", "n8n-nodes-base.manualTrigger", "@n8n/n8n-nodes-langchain.mcpTrigger"}


def var(name: str, used: set) -> str:
    base = re.sub(r"[^0-9A-Za-z_]", "_", name).strip("_") or "n"
    base = "n_" + base if base[0].isdigit() else base
    v, k = base, 2
    while v in used:
        v, k = f"{base}_{k}", k + 1
    used.add(v)
    return v


def to_sdk(wf: dict) -> str:
    used: set = set()
    names = {n["name"]: var("node_" + n["id"], used) for n in wf["nodes"]}
    out = ["import { workflow, node, trigger, switchCase, merge, newCredential } from '@n8n/workflow-sdk';", ""]
    for n in wf["nodes"]:
        cfg = {"name": n["name"], "parameters": n.get("parameters", {}), "position": n["position"]}
        if n["type"] == "n8n-nodes-base.merge" and isinstance(cfg["parameters"].get("useDataOfInput"), int):
            cfg["parameters"] = {**cfg["parameters"], "useDataOfInput": str(cfg["parameters"]["useDataOfInput"])}   # SDK는 문자열로 받는다
        for k in ("notes", "webhookId"):
            if n.get(k):
                cfg[k] = n[k]
        creds = ""
        if n.get("credentials"):
            parts = [f"{json.dumps(t)}: newCredential({json.dumps(c['name'], ensure_ascii=False)})" for t, c in n["credentials"].items()]
            creds = ", credentials: { " + ", ".join(parts) + " }"
        body = json.dumps(cfg, ensure_ascii=False)[:-1] + creds + "}"
        if n["type"] == "n8n-nodes-base.switch":
            out.append(f"const {names[n['name']]} = switchCase({{ version: {n['typeVersion']}, config: {body} }});")
        elif n["type"] == "n8n-nodes-base.merge":
            out.append(f"const {names[n['name']]} = merge({{ version: {n['typeVersion']}, config: {body} }});")
        else:
            fn = "trigger" if n["type"] in TRIGGERS else "node"
            out.append(f"const {names[n['name']]} = {fn}({{ type: {json.dumps(n['type'])}, version: {n['typeVersion']}, config: {body} }});")
    types = {n["name"]: n["type"] for n in wf["nodes"]}
    chain = [f"export default workflow({json.dumps(wf.get('id', 'wf'))}, {json.dumps(wf['name'], ensure_ascii=False)})"]
    for src, c in wf["connections"].items():
        for i, outs in enumerate(c.get("main", [])):
            for t in outs or []:
                dst = names[t["node"]] + (f".input({t['index']})" if types[t["node"]] == "n8n-nodes-base.merge" else "")
                if types[src] == "n8n-nodes-base.switch":
                    chain.append(f"  .add({names[src]}.onCase({i}, {dst}))")
                else:
                    chain.append(f"  .add({names[src]}).to({dst})")
    return "\n".join(out) + "\n\n" + "\n".join(chain) + ";\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(to_sdk(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
