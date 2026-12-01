"""Claude Code ↔ n8n (MCP): n8n MCP 워크플로의 모양, 에이전트 서버의 /status · /submit (n8n 양식을 가짜 서버로)"""
import json
import subprocess
import sys
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "n8n"))
import build_workflow  # noqa: E402

from stairs_agents import graph, server  # noqa: E402
from stairs_agents.util import Paths  # noqa: E402


def test_mcp_workflow_exposes_four_tools_to_the_trigger():
    wf = build_workflow.build_mcp("http://127.0.0.1:8765", "http://localhost:5678")
    trig = next(n for n in wf["nodes"] if n["type"] == "@n8n/n8n-nodes-langchain.mcpTrigger")
    assert trig["parameters"]["path"] == "stairs" and trig["typeVersion"] >= 2
    tools = {n["name"]: n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.httpRequestTool"}
    assert set(tools) == {"start_run", "get_status", "submit_plan_review", "submit_design_review"}
    for name in tools:   # 도구는 모두 MCP 트리거에 ai_tool로 붙는다
        assert wf["connections"][name]["ai_tool"][0][0]["node"] == trig["name"]
    assert tools["start_run"]["parameters"]["url"].endswith("/webhook/stairs-start")
    assert '$fromAI("decision"' in tools["submit_plan_review"]["parameters"]["jsonBody"]
    assert all("바꿀 수 없다" in tools[n]["parameters"]["toolDescription"] for n in ("start_run", "submit_plan_review", "submit_design_review"))
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "n8n" / "build_workflow.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    mcp = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert mcp["n8n"]["url"].endswith("/mcp/stairs")


class FakeForm(BaseHTTPRequestHandler):
    got = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8")
        FakeForm.got.append(body)
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b'{"redirectURL":"ok"}')


def post(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_submit_review_through_agent_server(tmp_path):
    form = ThreadingHTTPServer(("127.0.0.1", 0), FakeForm); threading.Thread(target=form.serve_forever, daemon=True).start()
    ctx = graph.Context(None, Paths(out=tmp_path), make_designer=None, base_url="http://127.0.0.1:0")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(ctx)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_port}"
    try:
        server.WAIT.clear()
        code, r = post(base + "/submit/plan", {"decision": "approve"})
        assert code == 409   # 기다리는 검토가 없으면 내지 않는다
        # n8n이 계획 검토 양식 주소를 알린다
        post(base + "/notify", {"run_id": "r1", "kind": "plan", "form_url": f"http://127.0.0.1:{form.server_port}/form-waiting/1?signature=x"})
        st = json.loads(urllib.request.urlopen(base + "/status").read())
        assert st["waiting_for"] == "plan" and st["run_id"] == "r1" and "submit_plan_review" in st["how_to_answer"]
        assert post(base + "/submit/design", {"decision": "approve"})[0] == 409   # 다른 검토는 안 됨
        assert post(base + "/submit/plan", {"decision": "maybe"})[0] == 400        # 읽지 못한 결정은 내지 않는다
        code, r = post(base + "/submit/plan", {"decision": "revise", "notes": "T2에 걷기 프레임도", "drop": ["T4", "T6"]})
        assert code == 200 and r["decision"] == "고쳐서 다시 짜기"
        sent = FakeForm.got[-1]
        assert 'name="field-1"\r\n\r\n고쳐서 다시 짜기' in sent and "T2에 걷기 프레임도" in sent and "T4, T6" in sent
    finally:
        srv.shutdown(); form.shutdown(); server.WAIT.clear()
