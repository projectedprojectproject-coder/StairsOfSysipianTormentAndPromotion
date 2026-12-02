"""에이전트 HTTP 서버 — n8n 워크플로(tools/n8n/stairs_design_loop.json)가 그래프 노드(graph.py)를 부르는 곳.

  python -m stairs_agents serve --port 8765 [--replay replay_api] [--art pixellab]

  POST /node/<이름>   본문 = state(JSON) → 그 노드를 돌린 새 state. 이름: init, plan, mechanics, design, design_qa, developer,
                      developer_qa, publisher, screens_qa, finish
  POST /node/plan_review   본문 = {"run_id" 또는 "state", "form": n8n 계획 사람 검토 양식의 답} → route가 정해진 state
  GET  /plan               계획 사람 검토 화면 (할 일 표 · Planner QA 문제 · 결정 양식 열기)
  POST /node/human_review  본문 = {"state": Designer QA 뒤의 state, "form": n8n 사람 검토 양식의 답} → route가 정해진 state
  POST /notify        본문 = {"run_id", "form_url"} — n8n이 사람 검토 양식의 주소($execution.resumeFormUrl, 서명 포함)를 알린다.
                      검토 화면에 "결정 양식 열기" 단추로 나오고 로그에 찍힌다. 돌려줌: 모아 둔 state (Wait 노드 양식이 쓴다)
  GET  /review[?round=N]   사람 검토 화면 (동작 미리보기·배경·소리·QA 문제)
  GET  /files/<경로>        output/design_out 의 파일 (검토 화면과 n8n 양식의 그림·소리)
  GET  /thumb/<시트>.png    시트 미리보기 (동작마다 첫 프레임, n8n 양식의 그림)
  GET  /n8n/<이름>.json     n8n에 가져올 워크플로 (tools/n8n/cloud/, n8n Cloud의 Import from URL)
  GET  /health · /graph    상태 확인 · 그래프 모양(노드·간선·조건 간선·끼어들기)
  GET  /status             마지막 실행: run_id · 지나온 노드 · 기다리는 사람 검토(plan / design / 없음) · 계획 할 일 · QA 판정
  POST /submit/plan        본문 = {"decision": 승인|고쳐서 다시 짜기|중단 (approve|revise|stop), "notes", "drop", "use_qa"}
  POST /submit/design      본문 = {"decision": 승인|고쳐서 다시 만들기|중단, "sprite", "animation", "sound", "use_qa"}
                           — 기다리는 n8n 양식(서명된 주소)에 대신 낸다. n8n MCP 도구(tools/n8n/stairs_mcp.json)가 부른다

한 번에 한 노드씩 돌도록 노드마다 잠근다 (같은 출력 폴더를 쓰는 디자인·개발 갈래는 서로 다른 잠금이라 동시에 돈다).
run_id마다 마지막 state를 서버가 모아 둔다 (STORE, output/graph_runs/<run_id>_state.json). 노드를 부를 때 본문에 없는 키는
모아 둔 것으로 채운다 — 디자인 갈래와 개발 갈래가 합류(n8n Merge)할 때 다른 갈래의 결과(design · dev)를 잃지 않는다.
사람 검토(human_review)는 본문에 {"run_id", "form"}만 보내도 된다.

밖에서 부를 때 (n8n Cloud → 터널 → 이 서버): 환경 변수 STAIRS_AGENT_TOKEN을 두면 모든 POST와 GET /status는
머리글 X-Stairs-Token이 같아야 한다 (n8n의 Header Auth 자격 증명). 검토 화면 · 그림 · /n8n/*.json은 읽기만이라 열어 둔다.
STAIRS_HOST(기본 127.0.0.1) · STAIRS_PUBLIC_URL(검토 화면 링크에 쓰는 바깥 주소)도 환경 변수로 바꾼다.
"""
from __future__ import annotations

import hmac
import json
import mimetypes
import os
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import graph
from .review import page_html, thumb_png
from .util import log

LOCKS = {"design": threading.Lock(), "dev": threading.Lock(), "main": threading.Lock()}
LOCK_OF = {"design": "design", "design_qa": "design", "human_review": "design", "developer": "dev", "developer_qa": "dev"}
LAST = {}   # 마지막 디자인 상태 (검토 화면용)
STORE: dict[str, dict] = {}
STORE_LOCK = threading.Lock()
WAIT: dict = {}   # 지금 기다리는 사람 검토 {"kind": "plan"|"design", "run_id", "round", "form_url"} — /notify가 채우고, 검토 노드가 돌면 비운다
LAST_RUN: dict = {}
TOKEN = {"value": ""}   # STAIRS_AGENT_TOKEN (serve가 채운다). 비어 있으면 검사하지 않는다 (localhost)
CLOUD_DIR = Path(__file__).resolve().parents[1] / "tools" / "n8n" / "cloud"
# 양식의 결정 칸 (n8n Wait 양식의 선택지와 같아야 한다)
DECIDE = {"plan": {"approve": "승인", "revise": "고쳐서 다시 짜기", "stop": "중단"},
          "design": {"approve": "승인", "revise": "고쳐서 다시 만들기", "stop": "중단"}}


def submit_form(url: str, fields: list) -> tuple[int, str]:
    """n8n Wait 양식에 UTF-8 multipart로 낸다 (field-0은 미리보기라 비운다)"""
    import urllib.error
    import urllib.request
    import uuid
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8") for k, v in fields)
    req = urllib.request.Request(url, data=body + f"--{b}--\r\n".encode(), method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()[:300].decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode("utf-8", "replace")


def status(paths) -> dict:
    """마지막 실행의 요약 (MCP get_status 도구가 읽는다)"""
    rid = LAST_RUN.get("run_id")
    st = _stored(paths, rid) if rid else {}
    pl, d = st.get("planning", {}), st.get("design", {})
    out = {"run_id": rid, "nodes": [x.get("node") for x in st.get("log", [])], "result": st.get("result"),
           "waiting_for": WAIT.get("kind") or None, "waiting_round": WAIT.get("round"),
           "plan": {"round": pl.get("round"), "qa_verdict": pl.get("verdict"), "decision": pl.get("route"),
                    "tasks": st.get("plan", {}).get("list", []), "qa_issues": pl.get("issues", [])[:10]},
           "design": {"round": d.get("round"), "qa_verdict": d.get("verdict"), "decision": d.get("route"),
                      "qa_issues": [f"[{i.get('severity')}] {i.get('asset')}: {i.get('problem')}" for i in d.get("issues", [])[:15]]},
           "dev": {k: v for k, v in st.get("dev", {}).items() if k in ("round", "verdict", "route")},
           "publisher": st.get("publisher"), "screens": st.get("screens"),
           "taboos": "게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 (docs/rules/RULES.txt)"}
    if WAIT.get("kind") == "plan":
        out["how_to_answer"] = "submit_plan_review: decision = approve | revise | stop (+ notes, drop)"
    elif WAIT.get("kind") == "design":
        out["how_to_answer"] = "submit_design_review: decision = approve | revise | stop (+ sprite, animation, sound)"
    return out


def _stored(paths, rid):
    if rid in STORE:
        return STORE[rid]
    f = paths.out / "graph_runs" / f"{rid}_state.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _remember(paths, st):
    rid = st.get("run_id")
    if not rid:
        return
    with STORE_LOCK:
        STORE[rid] = {**STORE.get(rid, {}), **st}
        f = paths.out / "graph_runs" / f"{rid}_state.json"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(STORE[rid], ensure_ascii=False), encoding="utf-8")


def make_handler(ctx: graph.Context):
    class H(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            log.debug("[서버] " + fmt, *a)

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else (body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode())
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "*"); self.end_headers(); self.wfile.write(data)

        def _authorized(self) -> bool:
            want = TOKEN["value"]
            if not want or hmac.compare_digest(self.headers.get("X-Stairs-Token", ""), want):
                return True
            self._send(401, {"error": "X-Stairs-Token이 맞지 않음"})
            return False

        def do_GET(self):
            u = urlparse(self.path); q = parse_qs(u.query)
            if u.path.startswith("/n8n/") and u.path.endswith(".json"):
                f = CLOUD_DIR / Path(unquote(u.path[5:])).name
                return self._send(200, f.read_bytes()) if f.is_file() else self._send(404, {"error": "없음"})
            if u.path == "/status" and not self._authorized():
                return
            if u.path == "/health":
                return self._send(200, {"ok": True, "nodes": list(graph.NODES)})
            if u.path == "/status":
                return self._send(200, status(ctx.paths))
            if u.path == "/graph":
                return self._send(200, {"nodes": list(graph.NODES), "edges": graph.EDGES, "interrupts": sorted(graph.INTERRUPTS),
                                        "conditional": {k: v[1] for k, v in graph.CONDITIONAL.items()}})
            if u.path == "/plan":
                pl = LAST.get("planning") or {}
                link = f"<p><a href='{pl['form_url']}'>결정 양식 열기</a></p>" if pl.get("form_url") else "<p>n8n 계획 검토 양식이 아직 없음</p>"
                body = graph.plan_form_html(ctx.paths, pl) if pl else "<p>아직 계획 없음</p>"
                return self._send(200, f"<!doctype html><meta charset=utf-8><title>계획 사람 검토</title><h1>계획 사람 검토</h1>{body}{link}", "text/html; charset=utf-8")
            if u.path == "/review":
                d = LAST.get("design")
                if d and q.get("round") and str(d.get("round")) != q["round"][0]:
                    d = {**d, "round": q["round"][0]}
                return self._send(200, page_html(ctx.paths, ctx.base_url, d), "text/html; charset=utf-8")
            if u.path.startswith("/thumb/") and u.path.endswith(".png"):
                b = thumb_png(ctx.paths, unquote(u.path[7:-4]))
                return self._send(200, b, "image/png") if b else self._send(404, {"error": "없음"})
            if u.path.startswith("/files/"):
                root = ctx.paths.design_out.resolve()
                f = (root / unquote(u.path[7:])).resolve()
                if root not in f.parents or not f.is_file():
                    return self._send(404, {"error": "없음"})
                return self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")
            self._send(404, {"error": u.path})

        def do_POST(self):
            u = urlparse(self.path)
            if not self._authorized():
                return
            if u.path == "/notify":
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                st = {"run_id": body.get("run_id"), **_stored(ctx.paths, body.get("run_id"))}
                key = "planning" if body.get("kind") == "plan" else "design"
                d = dict(st.get(key, {})); d["form_url"] = body.get("form_url"); st[key] = d
                _remember(ctx.paths, st); LAST[key] = d
                WAIT.clear(); WAIT.update({"kind": "plan" if key == "planning" else "design", "run_id": st.get("run_id"),
                                           "round": d.get("round"), "form_url": body.get("form_url")})
                LAST_RUN["run_id"] = st.get("run_id")
                if key == "planning":
                    log.info("[서버] 계획 사람 검토를 기다림 (%s번째): 검토 화면 %s/plan · 결정 양식 %s", d.get("round"), ctx.base_url, d.get("form_url"))
                    return self._send(200, st)
                log.info("[서버] 사람 검토를 기다림 (%s번째): 검토 화면 %s · 결정 양식 %s", d.get("round"), d.get("review_url"), d.get("form_url"))
                return self._send(200, st)
            if u.path in ("/submit/plan", "/submit/design"):
                kind = u.path.rsplit("/", 1)[1]
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                if WAIT.get("kind") != kind or not WAIT.get("form_url"):
                    return self._send(409, {"error": f"지금 {kind} 사람 검토를 기다리지 않음", "waiting_for": WAIT.get("kind")})
                raw = str(body.get("decision") or "").strip()
                dec = DECIDE[kind].get(raw.lower()) or (raw if raw in DECIDE[kind].values() else None)
                if dec is None:
                    return self._send(400, {"error": f"결정을 읽지 못함: {raw!r}", "choices": list(DECIDE[kind]) + list(DECIDE[kind].values())})
                qa = "아니오" if body.get("use_qa") in (False, "false", "아니오", "no") else "예"
                if kind == "plan":
                    drop = body.get("drop") or ""
                    fields = [("field-1", dec), ("field-2", body.get("notes") or ""), ("field-3", ", ".join(drop) if isinstance(drop, list) else drop), ("field-4", qa)]
                else:
                    fields = [("field-1", dec), ("field-2", body.get("sprite") or ""), ("field-3", body.get("animation") or ""),
                              ("field-4", body.get("sound") or ""), ("field-5", qa)]
                url, rid = WAIT["form_url"], WAIT.get("run_id")
                code, text = submit_form(url, fields)
                log.info("[서버] %s 사람 검토를 대신 냄 (%s): %s → n8n %s", kind, rid, dec, code)
                return self._send(200 if code == 200 else 502, {"ok": code == 200, "kind": kind, "decision": dec, "run_id": rid, "n8n": text})
            if not u.path.startswith("/node/"):
                return self._send(404, {"error": u.path})
            name = u.path[6:]
            if name not in graph.NODES:
                return self._send(404, {"error": f"노드 없음: {name}"})
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                rid = body.get("run_id") or (body.get("state") or {}).get("run_id")
                with LOCKS[LOCK_OF.get(name, "main")]:
                    if name in ("human_review", "plan_review"):
                        state = {**_stored(ctx.paths, rid), **(body.get("state") or {})} if rid else (body.get("state") or {})
                        st = graph.NODES[name](ctx, state, body.get("form") or {})
                    else:
                        st = graph.NODES[name](ctx, {**_stored(ctx.paths, rid), **body} if rid else body)
                _remember(ctx.paths, st)
                if st.get("run_id"):
                    LAST_RUN["run_id"] = st["run_id"]
                if name in ("plan_review", "human_review") and WAIT.get("kind") == ("plan" if name == "plan_review" else "design"):
                    WAIT.clear()
                for key in ("design", "planning"):
                    if key in st:
                        LAST[key] = st[key]
                self._send(200, st)
            except Exception as e:   # n8n에 오류를 그대로 보여 준다
                log.error("[서버] %s 실패: %s", name, e)
                self._send(500, {"error": f"{type(e).__name__}: {e}", "node": name, "trace": traceback.format_exc()[-2000:]})
    return H


def serve(llm, paths, make_designer, port: int = 8765, host: str = "127.0.0.1"):
    host = os.environ.get("STAIRS_HOST") or host
    TOKEN["value"] = os.environ.get("STAIRS_AGENT_TOKEN", "")
    ctx = graph.Context(llm, paths, make_designer, base_url=(os.environ.get("STAIRS_PUBLIC_URL") or f"http://{host}:{port}").rstrip("/"))
    srv = ThreadingHTTPServer((host, port), make_handler(ctx))
    log.info("에이전트 서버: http://%s:%d (노드 %s, 사람 검토 화면 /review)", host, port, ", ".join(graph.NODES))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return srv
