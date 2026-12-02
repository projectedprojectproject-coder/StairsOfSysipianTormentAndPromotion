"""stairs_agents/graph.py(LangGraph 꼴 상태 그래프)를 n8n 워크플로 JSON으로 만든다 → tools/n8n/stairs_design_loop.json

  python tools/n8n/build_workflow.py [--agent-url http://127.0.0.1:8765] [--check]

n8n Cloud 판 (터널 → 토큰을 검사하는 두 번째 에이전트 서버) → tools/n8n/cloud/ (기본 사본 · share/n8n은 건드리지 않음):
  python tools/n8n/build_workflow.py --agent-url <터널> --public-agent-url <터널> --auth-credential "Stairs agent token[:id]" \
      --n8n-url https://<작업 공간>.app.n8n.cloud [--mcp-bearer-credential "이름[:id]"]
  --auth-credential: 에이전트 서버를 부르는 HTTP 노드가 모두 Header Auth 자격 증명(머리글 X-Stairs-Token)을 쓴다
  --public-agent-url: init 본문의 agent_url(검토 화면 링크)만 바꾼다. 노드가 부르는 주소는 --agent-url

n8n 노드와 그래프의 대응:
  START                → 시작 양식(Form Trigger) · 시작 웹훅(Webhook POST /webhook/stairs-start)
  에이전트 노드        → HTTP Request (POST <agent-url>/node/<이름>, 본문 = state, 응답 = 새 state)
  조건 간선            → Switch (state.design.route · state.dev.route)
  끼어들기 human_review → HTTP POST /notify(서명된 양식 주소를 알림) → Wait (양식 제출로 다시 시작: 사람 검토 양식)
                         → HTTP POST /node/human_review
  끼어들기 plan_review  → HTTP POST /notify(kind=plan) → Wait (계획 사람 검토 양식) → HTTP POST /node/plan_review → Switch (state.planning.route)
  JOIN                 → Merge (두 갈래가 다 올 때까지 기다림)
개발 갈래가 위에 있어 n8n이 먼저 돌고(v1 실행 순서), 디자인 갈래는 사람 검토에서 멈췄다가 양식을 내면 이어 간다.
--check: 저장된 JSON이 지금 그래프로 만든 것과 같은지 (다르면 종료 코드 1)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from stairs_agents import graph  # noqa: E402

OUT = Path(__file__).resolve().parent / "stairs_design_loop.json"
CLOUD_DIR = Path(__file__).resolve().parent / "cloud"   # n8n Cloud 판 (에이전트 서버가 GET /n8n/<이름>.json 으로 내준다)
F = graph.FORM
PF = graph.PLAN_FORM
SHIFT = 900   # 계획 루프 자리만큼 Mechanics부터 오른쪽으로


def credential(spec):
    """'이름' 또는 '이름:id' → n8n 자격 증명 참조 {"name", "id"?} (없으면 None)"""
    if not spec:
        return None
    name, _, cid = spec.partition(":")
    return {"id": cid, "name": name} if cid else {"name": name}


def with_auth(node, auth):
    """에이전트 서버를 부르는 HTTP 노드에 Header Auth 자격 증명(X-Stairs-Token)을 붙인다. auth가 없으면 그대로"""
    if auth:
        node["parameters"] = {**node["parameters"], "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth"}
        node["credentials"] = {"httpHeaderAuth": dict(auth)}
    return node


def http(name, node, url, body, pos, note=""):
    return {"parameters": {"method": "POST", "url": f"{url}/node/{node}", "sendBody": True, "specifyBody": "json",
                           "jsonBody": body, "options": {"timeout": 3600000}},
            "name": name, "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": pos, "notes": note,
            "id": f"stairs-{node}-{pos[0]}-{pos[1]}"}


STATE = "={{ JSON.stringify($json) }}"


def switch(name, key, routes, pos):
    rules = [{"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
                             "conditions": [{"id": f"{name}-{r}", "leftValue": f"={{{{ $json.{key} }}}}", "rightValue": r,
                                             "operator": {"type": "string", "operation": "equals"}}], "combinator": "and"},
              "renameOutput": True, "outputKey": label} for r, label in routes]
    return {"parameters": {"rules": {"values": rules}, "options": {}}, "name": name, "type": "n8n-nodes-base.switch", "typeVersion": 3.2,
            "position": pos, "id": f"stairs-switch-{key}"}


def build(url: str, public_url: str | None = None, auth: dict | None = None) -> dict:
    """url: 노드가 부르는 에이전트 서버. public_url: 검토 화면 링크에 쓰는 바깥 주소 (기본 url). auth: Header Auth 자격 증명 참조"""
    public_url = public_url or url
    n = []
    n.append({"parameters": {"formTitle": "승급의 계단 — 에이전트 파이프라인 시작",
                             "formDescription": "Planner → Planner QA → 계획 사람 검토 → Mechanics → (Designer 디자인 루프 + 사람 검토) ∥ (Developer 개발 루프) → Publisher. 에이전트 서버: " + url,
                             "formFields": {"values": [{"fieldLabel": "최대 반복", "fieldType": "number", "placeholder": "3 (1~11)"},
                                                       {"fieldLabel": "요청", "fieldType": "textarea", "placeholder": "Planner에게: 이번에 할 일 (게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없음)"},
                                                       {"fieldLabel": "Publisher 동작 확인", "fieldType": "dropdown",
                                                        "fieldOptions": {"values": [{"option": "예"}, {"option": "아니오"}]}}]},
                             "options": {}},
              "name": "시작 양식", "type": "n8n-nodes-base.formTrigger", "typeVersion": 2.2, "position": [0, 300], "webhookId": "stairs-start-form",
              "id": "stairs-start-form"})
    n.append({"parameters": {"httpMethod": "POST", "path": "stairs-start", "options": {}}, "name": "시작 웹훅", "type": "n8n-nodes-base.webhook",
              "typeVersion": 2, "position": [0, 500], "webhookId": "stairs-start-webhook", "id": "stairs-start-webhook"})
    init_body = ("={{ JSON.stringify({ max_rounds: $json.body?.max_rounds ?? $json['최대 반복'] ?? 3, "
                 "publisher_test: $json.body?.publisher_test ?? ($json['Publisher 동작 확인'] !== '아니오'), "
                 f"request: $json.body?.request ?? $json['요청'] ?? '', agent_url: '{public_url}' }}) }}}}")
    n.append(http("준비 (init)", "init", url, init_body, [240, 400], "state를 만든다: run_id, max_rounds"))
    n.append(http("Planner", "plan", url, STATE, [420, 400], "안은 LangGraph: 영역 4개를 Send로 동시에 → 합치기 → 순서. 이번 계획 → plan.json · docs/PLAN.md · 금기 백업 docs/rules/RULES.*. 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드를 바꾸는 일은 거절"))
    n.append(http("Mechanics", "mechanics", url, STATE, [600, 400], "기획서 04 → mechanics.json (계획이 승인된 뒤)"))
    # 개발 갈래 (위, 자동 루프)
    n.append(http("Developer", "developer", url, STATE, [760, 160], "index.html · game.js · sprite_definition.json. STAIRS_KEEP_DEV=1이면 Claude를 부르지 않고 지금 게임 코드(Unity 판의 웹 사본)를 그대로 쓴다"))
    n.append(http("Developer QA", "developer_qa", url, STATE, [1000, 160], "판정이 pass가 아니면 고칠 점과 함께 Developer로. 최대 반복을 다 쓰면(또는 재생 모드면) 통과로 넘어간다"))
    n.append(switch("개발 판정", "dev.route", [("pass", "통과"), ("revise", "다시")], [1240, 160]))
    # 디자인 갈래 (아래, 사람이 들어간 루프)
    n.append(http("Designer (Sprite ∥ Sounds → Animation)", "design", url, STATE, [760, 640],
                  "Designer 조율자 (--art pixellab): 설계표 사슬(LangGraph: 지시 → 설계표 → 코드 관문 → 고쳐 쓰기) → 승인된 에셋은 얼림(data/approved) → Sprite ∥ Sounds → Animation → 같은 몸(경쟁 사원 · 행인은 주인공의 정장 색만 바꿈) → 컷신 그림 → 마무리(승인 파일 · 예전 크기 · 장애물 돌기 · 효과음 음높이)"))
    n.append(http("Designer QA (+ Sprite · Animation · Sounds · Ratio QA)", "design_qa", url, STATE, [1000, 640],
                  "공통 규칙 + 하위 QA 넷: Sprite · Animation · Sounds · Ratio(머리:몸 1:4, 게임 속 크기). 사람 검토 양식에 넣을 요약(review_html)과 검토 화면 주소(review_url)를 만든다. Designer가 끝나지 못했으면 검사 대신 그 오류를 사람 검토에 올린다 (고쳐서 다시 → Designer부터, Planner는 다시 하지 않음)"))
    n.append({"parameters": {"method": "POST", "url": f"{url}/notify", "sendBody": True, "specifyBody": "json",
                             "jsonBody": "={{ JSON.stringify({ run_id: $json.run_id, form_url: $execution.resumeFormUrl }) }}", "options": {"timeout": 60000}},
              "name": "사람에게 알림", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [1120, 820], "id": "stairs-notify",
              "notes": "서명된 사람 검토 양식 주소($execution.resumeFormUrl)를 에이전트 서버에 알린다 → 검토 화면의 '결정 양식 열기'. "
                       "Slack·메일 노드를 여기에 더 이어도 된다"})
    n.append({"parameters": {"resume": "form", "formTitle": "디자인 사람 검토",
                             "formDescription": "={{ '<b>' + $json.design.round + '번째</b> 디자인 결과를 보고 결정한다. Designer QA 판정: <b>' + $json.design.verdict + '</b>. "
                                                "<a href=\"' + $json.design.review_url + '\" target=\"_blank\">검토 화면 (동작·소리)</a>' }}",
                             "formFields": {"values": [
                                 {"fieldLabel": "미리보기", "fieldType": "html", "html": "={{ $json.design.review_html }}"},
                                 {"fieldLabel": F["decision"], "fieldType": "dropdown", "requiredField": True,
                                  "fieldOptions": {"values": [{"option": k} for k in graph.DECISIONS]}},
                                 {"fieldLabel": F["sprite"], "fieldType": "textarea", "placeholder": "player: 머리가 몸에 비해 너무 큼"},
                                 {"fieldLabel": F["animation"], "fieldType": "textarea", "placeholder": "rival walk: 무릎이 거꾸로 굽음"},
                                 {"fieldLabel": F["sound"], "fieldType": "textarea", "placeholder": "sfx_hit: 음악에 묻혀 안 들림"},
                                 {"fieldLabel": F["use_qa"], "fieldType": "dropdown", "fieldOptions": {"values": [{"option": "예"}, {"option": "아니오"}]}}]},
                             "options": {}},
              "name": "사람 검토 (Human in the loop)", "type": "n8n-nodes-base.wait", "typeVersion": 1.1, "position": [1240, 640],
              "webhookId": "stairs-human-review", "id": "stairs-human-review",
              "notes": "여기서 멈춘다. 양식을 내면 이어 간다: 승인 → 합류, 고쳐서 다시 만들기 → Designer, 중단 → 끝"})
    n.append(http("사람 검토 반영", "human_review", url,
                  "={{ JSON.stringify({ run_id: $('준비 (init)').first().json.run_id, form: $json }) }}", [1480, 640],
                  "사람의 고칠 점을 [스프라이트]·[애니메이션]·[사운드] 표시로 바꿔 QA 고칠 점과 함께 다음 차례에"))
    n.append(switch("사람의 결정", "design.route", [("approve", "승인"), ("revise", "고쳐서 다시"), ("stop", "중단")], [1720, 640]))
    # 합류와 마무리
    n.append({"parameters": {"mode": "chooseBranch", "numberInputs": 2, "chooseBranchMode": "waitForAll", "output": "specifiedInput", "useDataOfInput": 2},
              "name": "합류 (JOIN)", "type": "n8n-nodes-base.merge", "typeVersion": 3.2, "position": [1980, 400], "id": "stairs-join"})
    n.append(http("Publisher", "publisher", url, STATE, [2220, 400], "정의에 맞추기(밀도 · 빠진 동작 · 빠진 그림과 소리는 PixelLab 이전 파일로) → 변환 · 연결 · Playwright 동작 확인 · zip"))
    n.append(http("화면 대조 QA", "screens_qa", url, STATE, [2460, 400], "Publisher 화면 ↔ 컨셉 05"))
    n.append(http("끝 (finish)", "finish", url, STATE, [2700, 400], "output/graph_runs/<run_id>.json"))
    n.append(http("중단 (finish)", "finish", url, "={{ JSON.stringify({ run_id: $json.run_id }) }}", [1980, 820], "사람이 중단을 골랐거나 최대 반복을 다 씀"))

    for x in n:   # 계획 루프 자리를 비운다
        if x["position"][0] >= 600:
            x["position"] = [x["position"][0] + SHIFT, x["position"][1]]
    # 계획 루프 (사람이 들어감): Planner → Planner QA → 알림 → 계획 사람 검토(Wait) → 반영 → 계획 결정
    n.append(http("Planner QA", "plan_qa", url, STATE, [600, 400], "규칙(얼린 셋) · 짜임 · 순서 · 끝나는 조건 · 지난 QA 문제. 계획 검토 양식 요약(planning.review_html)"))
    n.append({"parameters": {"method": "POST", "url": f"{url}/notify", "sendBody": True, "specifyBody": "json",
                             "jsonBody": "={{ JSON.stringify({ run_id: $json.run_id, kind: 'plan', form_url: $execution.resumeFormUrl }) }}", "options": {"timeout": 60000}},
              "name": "계획 검토 알림", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "position": [780, 560], "id": "stairs-notify-plan",
              "notes": "서명된 계획 검토 양식 주소를 에이전트 서버에 알린다 → GET /plan 의 '결정 양식 열기'"})
    n.append({"parameters": {"resume": "form", "formTitle": "계획 사람 검토",
                             "formDescription": "={{ '<b>' + $json.planning.round + '번째</b> 계획. Planner QA 판정: <b>' + $json.planning.verdict + '</b>. "
                                                "게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 (사람의 고칠 점도 다시 검사한다)' }}",
                             "formFields": {"values": [
                                 {"fieldLabel": "계획", "fieldType": "html", "html": "={{ $json.planning.review_html }}"},
                                 {"fieldLabel": PF["decision"], "fieldType": "dropdown", "requiredField": True,
                                  "fieldOptions": {"values": [{"option": k} for k in graph.PLAN_DECISIONS]}},
                                 {"fieldLabel": PF["notes"], "fieldType": "textarea", "placeholder": "T2: 막기 프레임만이 아니라 걷기 프레임도"},
                                 {"fieldLabel": PF["drop"], "fieldType": "text", "placeholder": "T4, T6"},
                                 {"fieldLabel": PF["use_qa"], "fieldType": "dropdown", "fieldOptions": {"values": [{"option": "예"}, {"option": "아니오"}]}}]},
                             "options": {}},
              "name": "계획 사람 검토 (Human in the loop)", "type": "n8n-nodes-base.wait", "typeVersion": 1.1, "position": [960, 560],
              "webhookId": "stairs-plan-review", "id": "stairs-plan-review",
              "notes": "여기서 멈춘다. 승인 → Mechanics (뺄 일은 바로 뺌), 고쳐서 다시 짜기 → Planner, 중단 → 끝"})
    n.append(http("계획 검토 반영", "plan_review", url,
                  "={{ JSON.stringify({ run_id: $('준비 (init)').first().json.run_id, form: $json }) }}", [1140, 560],
                  "사람의 고칠 점 · 뺄 일 + Planner QA 고칠 점을 다음 계획에"))
    n.append(switch("계획 결정", "planning.route", [("approve", "승인"), ("revise", "고쳐서 다시"), ("stop", "중단")], [1320, 400]))

    for x in n:
        if x["type"] == "n8n-nodes-base.httpRequest":   # 모두 에이전트 서버를 부른다 (/node/* · /notify)
            with_auth(x, auth)

    def to(*names):
        return [{"node": x, "type": "main", "index": i} for x, i in names]
    c = {
        "시작 양식": {"main": [to(("준비 (init)", 0))]},
        "시작 웹훅": {"main": [to(("준비 (init)", 0))]},
        "준비 (init)": {"main": [to(("Planner", 0))]},
        "Planner": {"main": [to(("Planner QA", 0))]},
        "Planner QA": {"main": [to(("계획 검토 알림", 0))]},
        "계획 검토 알림": {"main": [to(("계획 사람 검토 (Human in the loop)", 0))]},
        "계획 사람 검토 (Human in the loop)": {"main": [to(("계획 검토 반영", 0))]},
        "계획 검토 반영": {"main": [to(("계획 결정", 0))]},
        "계획 결정": {"main": [to(("Mechanics", 0)), to(("Planner", 0)), to(("중단 (finish)", 0))]},
        "Mechanics": {"main": [to(("Developer", 0), ("Designer (Sprite ∥ Sounds → Animation)", 0))]},
        "Developer": {"main": [to(("Developer QA", 0))]},
        "Developer QA": {"main": [to(("개발 판정", 0))]},
        "개발 판정": {"main": [to(("합류 (JOIN)", 0)), to(("Developer", 0))]},
        "Designer (Sprite ∥ Sounds → Animation)": {"main": [to(("Designer QA (+ Sprite · Animation · Sounds · Ratio QA)", 0))]},
        "Designer QA (+ Sprite · Animation · Sounds · Ratio QA)": {"main": [to(("사람에게 알림", 0))]},
        "사람에게 알림": {"main": [to(("사람 검토 (Human in the loop)", 0))]},
        "사람 검토 (Human in the loop)": {"main": [to(("사람 검토 반영", 0))]},
        "사람 검토 반영": {"main": [to(("사람의 결정", 0))]},
        "사람의 결정": {"main": [to(("합류 (JOIN)", 1)), to(("Designer (Sprite ∥ Sounds → Animation)", 0)), to(("중단 (finish)", 0))]},
        "합류 (JOIN)": {"main": [to(("Publisher", 0))]},
        "Publisher": {"main": [to(("화면 대조 QA", 0))]},
        "화면 대조 QA": {"main": [to(("끝 (finish)", 0))]},
    }
    return {"name": "승급의 계단 — 에이전트 그래프 (계획 · 디자인 루프 Human in the loop)", "nodes": n, "connections": c,
            "settings": {"executionOrder": "v1"}, "pinData": {}, "active": False, "id": "stairsDesignLoop01",
            "meta": {"source": "tools/n8n/build_workflow.py ← stairs_agents/graph.py", "graph_nodes": list(graph.NODES),
                     "interrupts": sorted(graph.INTERRUPTS)}}


MCP_OUT = Path(__file__).resolve().parent / "stairs_mcp.json"
SHARE_OUT = Path(__file__).resolve().parents[2] / "share" / "n8n" / "stairs_design_loop.json"
MCP_PATH = "stairs"   # Claude Code가 붙는 주소: <n8n>/mcp/stairs


def tool(name, desc, method, url, body=None, ph=(), pos=(0, 0)):
    """HTTP Request 도구 노드 하나 = MCP 도구 하나 (노드 이름이 도구 이름). ph의 칸은 $fromAI()로 — MCP에 이름 있는 인자로 보인다"""
    p = {"descriptionType": "manual", "toolDescription": desc, "method": method, "url": url, "options": {}}
    if ph:
        args = ", ".join(f'"{n}": $fromAI("{n}", {json.dumps(d, ensure_ascii=False)}, "{t}")' for n, d, t in ph)
        p.update({"sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify({ " + args + " }) }}"})
    return {"parameters": p, "name": name, "type": "n8n-nodes-base.httpRequestTool", "typeVersion": 4.2,
            "position": list(pos), "id": f"stairs-mcp-{name}"}


def build_mcp(agent: str, n8n: str, auth: dict | None = None, bearer: dict | None = None) -> dict:
    """Claude Code ↔ n8n: MCP Server Trigger 워크플로. Claude Code(.mcp.json의 n8n)가 이 도구로 실행을 시작하고, 상태를 보고, 사람 검토를 낸다.
    금기는 그대로: 계획 고칠 점도 Planner 규칙 검사를 거친다"""
    taboo = " 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 (docs/rules/RULES.txt) — 그것을 바꾸라는 요청·고칠 점은 거절된다."
    nodes = [{"parameters": {"authentication": "bearerAuth" if bearer else "none", "path": MCP_PATH, "requireExecuteAccess": False,
                             "instructions": "승급의 계단 에이전트 그래프(n8n 워크플로 stairsDesignLoop01)를 다룬다. start_run으로 시작하고, get_status로 "
                                             "어디서 사람 검토를 기다리는지 보고, submit_plan_review · submit_design_review로 결정한다." + taboo},
              "name": "MCP Server (승급의 계단)", "type": "@n8n/n8n-nodes-langchain.mcpTrigger", "typeVersion": 2,
              "position": [0, 0], "webhookId": "stairs-mcp", "id": "stairs-mcp-trigger"}]
    nodes += [
        tool("start_run", "에이전트 그래프 실행을 시작한다 (n8n 시작 웹훅): Planner → Planner QA → 계획 사람 검토에서 멈춘다." + taboo,
             "POST", f"{n8n}/webhook/stairs-start",
             None,
             [("request", "Planner에게 주는 사람의 요청 (없으면 빈 문자열)", "string"), ("max_rounds", "계획 · 디자인 · 개발 루프 최대 반복 1~11 (보통 3)", "number"),
              ("publisher_test", "Publisher의 Playwright 동작 확인을 할지 (true/false, 오래 걸림)", "boolean")], (-300, 260)),
        tool("get_status", "마지막 실행의 상태: 지나온 노드, 기다리는 사람 검토(plan / design / 없음), 계획 할 일, Planner QA · Designer QA 판정과 문제, Publisher 결과.",
             "GET", f"{agent}/status", pos=(-100, 260)),
        tool("submit_plan_review", "기다리는 계획 사람 검토에 결정을 낸다. approve(승인 → Mechanics) · revise(고쳐서 다시 짜기 → Planner) · stop(중단)." + taboo,
             "POST", f"{agent}/submit/plan", None,
             [("decision", "approve | revise | stop", "string"), ("notes", "계획 고칠 점 (revise일 때, 없으면 빈 문자열)", "string"),
              ("drop", "뺄 일의 id, 쉼표로 (예: T4, T6 — 없으면 빈 문자열)", "string")], (100, 260)),
        tool("submit_design_review", "기다리는 디자인 사람 검토에 결정을 낸다. approve(승인 → Publisher) · revise(고쳐서 다시 만들기 → Designer) · stop(중단)."
             " 고칠 점은 한 줄에 '에셋 이름: 문제'." + taboo,
             "POST", f"{agent}/submit/design", None,
             [("decision", "approve | revise | stop", "string"), ("sprite", "스프라이트 고칠 점 (없으면 빈 문자열)", "string"),
              ("animation", "애니메이션 고칠 점 (없으면 빈 문자열)", "string"), ("sound", "사운드 고칠 점 (없으면 빈 문자열)", "string")], (300, 260)),
    ]
    if bearer:   # MCP 클라이언트(Claude Code)가 Authorization: Bearer <토큰>을 보낸다
        nodes[0]["credentials"] = {"httpBearerAuth": dict(bearer)}
    for x in nodes[1:]:
        if x["parameters"]["url"].startswith(agent):   # 에이전트 서버를 부르는 도구만 (start_run은 n8n 웹훅)
            with_auth(x, auth)
    con = {n["name"]: {"ai_tool": [[{"node": "MCP Server (승급의 계단)", "type": "ai_tool", "index": 0}]]} for n in nodes[1:]}
    return {"name": "승급의 계단 — MCP 서버 (Claude Code ↔ n8n)", "nodes": nodes, "connections": con,
            "settings": {"executionOrder": "v1"}, "pinData": {}, "active": False, "id": "stairsMcp01",
            "meta": {"source": "tools/n8n/build_workflow.py", "mcp_url": f"{n8n}/mcp/{MCP_PATH}"}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent-url", default="http://127.0.0.1:8765")
    ap.add_argument("--n8n-url", default="http://localhost:5678", help="MCP 도구가 부르는 n8n 주소 (시작 웹훅)")
    ap.add_argument("--public-agent-url", help="init 본문의 agent_url(검토 화면 링크)만. 노드가 부르는 주소는 --agent-url")
    ap.add_argument("--auth-credential", metavar="NAME[:ID]", help="에이전트 서버를 부르는 HTTP 노드가 쓸 Header Auth 자격 증명")
    ap.add_argument("--mcp-bearer-credential", metavar="NAME[:ID]", help="MCP Server Trigger의 Bearer Auth 자격 증명")
    ap.add_argument("--out", help=f"기본 {OUT.name} (Cloud 판이면 cloud/{OUT.name})")
    ap.add_argument("--mcp-out", help=f"기본 {MCP_OUT.name} (Cloud 판이면 cloud/{MCP_OUT.name})")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cloud = bool(a.public_agent_url or a.auth_credential or a.mcp_bearer_credential)
    out = Path(a.out) if a.out else (CLOUD_DIR / OUT.name if cloud else OUT)
    mcp_out = Path(a.mcp_out) if a.mcp_out else (CLOUD_DIR / MCP_OUT.name if cloud else MCP_OUT)
    if cloud and {out.resolve(), mcp_out.resolve()} & {OUT.resolve(), MCP_OUT.resolve(), SHARE_OUT.resolve()}:
        ap.error("Cloud 판은 기본 사본(tools/n8n/*.json · share/n8n) 위에 쓰지 않는다 — --out · --mcp-out 을 tools/n8n/cloud/ 로")
    auth = credential(a.auth_credential)
    agent = a.agent_url.rstrip("/")
    loop = build(agent, (a.public_agent_url or "").rstrip("/") or None, auth)
    outs = {out: loop, mcp_out: build_mcp(agent, a.n8n_url.rstrip("/"), auth, credential(a.mcp_bearer_credential))}
    if out == OUT:
        outs[SHARE_OUT] = loop  # 나눠 주는 사본 (share/n8n, 읽는 법은 그 폴더의 README)
    bad = 0
    for path, wf in outs.items():
        text = json.dumps(wf, ensure_ascii=False, indent=1) + "\n"
        if a.check:
            same = path.exists() and path.read_text(encoding="utf-8") == text
            print(("같음: " if same else "다름: python tools/n8n/build_workflow.py 로 다시 만든다 — ") + path.name)
            bad += not same
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print("saved", path)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
