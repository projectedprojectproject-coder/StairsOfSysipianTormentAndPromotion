"""n8n Cloud 판 워크플로: 에이전트 서버를 부르는 노드가 모두 Header Auth 자격 증명을 쓰고, 기본 사본 위에 쓰지 않는다"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "n8n"))
import build_workflow  # noqa: E402

TUNNEL = "https://example.trycloudflare.com"
AUTH = build_workflow.credential("Stairs agent token:abc123")


def test_cloud_loop_uses_header_auth_and_public_url():
    wf = build_workflow.build("http://10.0.0.1:8766", TUNNEL, AUTH)
    https = [n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.httpRequest"]
    assert len(https) >= 10
    for n in https:
        assert n["parameters"]["authentication"] == "genericCredentialType"
        assert n["parameters"]["genericAuthType"] == "httpHeaderAuth"
        assert n["credentials"] == {"httpHeaderAuth": {"id": "abc123", "name": "Stairs agent token"}}
        assert n["parameters"]["url"].startswith("http://10.0.0.1:8766/")   # 노드는 --agent-url로
    init = next(n for n in https if n["name"] == "준비 (init)")
    assert f"agent_url: '{TUNNEL}'" in init["parameters"]["jsonBody"]          # 링크는 --public-agent-url로
    assert build_workflow.credential("이름") == {"name": "이름"}


def test_default_build_has_no_auth():
    wf = build_workflow.build("http://127.0.0.1:8765")
    assert not any("credentials" in n or "authentication" in n["parameters"]
                   for n in wf["nodes"] if n["type"] == "n8n-nodes-base.httpRequest")


def test_cloud_mcp_auth_only_on_agent_tools_and_bearer_trigger():
    wf = build_workflow.build_mcp(TUNNEL, "https://x.app.n8n.cloud", AUTH, build_workflow.credential("Stairs MCP"))
    trig = wf["nodes"][0]
    assert trig["parameters"]["authentication"] == "bearerAuth" and trig["credentials"] == {"httpBearerAuth": {"name": "Stairs MCP"}}
    tools = {n["name"]: n for n in wf["nodes"][1:]}
    assert "credentials" not in tools["start_run"]
    assert all(tools[k]["credentials"]["httpHeaderAuth"]["name"] == "Stairs agent token"
               for k in ("get_status", "submit_plan_review", "submit_design_review"))


def test_cli_cloud_build_writes_only_given_paths_and_refuses_defaults(tmp_path):
    script = str(ROOT / "tools" / "n8n" / "build_workflow.py")
    loop, mcp = tmp_path / "loop.json", tmp_path / "mcp.json"
    r = subprocess.run([sys.executable, script, "--agent-url", TUNNEL, "--public-agent-url", TUNNEL,
                        "--auth-credential", "Stairs agent token", "--out", str(loop), "--mcp-out", str(mcp)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.loads(loop.read_text(encoding="utf-8"))["nodes"][2]["credentials"]["httpHeaderAuth"]["name"] == "Stairs agent token"
    assert mcp.exists()
    r = subprocess.run([sys.executable, script, "--auth-credential", "x", "--out", str(build_workflow.OUT)], capture_output=True, text=True)
    assert r.returncode != 0
    r = subprocess.run([sys.executable, script, "--check"], capture_output=True, text=True)
    assert r.returncode == 0
