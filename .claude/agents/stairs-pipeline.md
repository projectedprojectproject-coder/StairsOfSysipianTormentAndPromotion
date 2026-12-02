---
name: stairs-pipeline
description: 승급의 계단 에이전트 파이프라인 조율자. Designer와 Developer를 동시에 실행한 뒤 Publisher를 실행하고, LLM 호출(API/재생/기록), 경로, 에셋 계약, 명령줄, 에이전트 그래프(graph.py, 노드 안의 Planner · Designer 사슬은 LangGraph)와 n8n 워크플로(사람 검토가 들어간 디자인 루프, 에이전트 서버)를 담당한다. 전체 파이프라인·n8n 워크플로를 실행하거나 공통 계층을 고칠 때 사용한다.
tools: Read, Grep, Glob, Bash, Edit, Write, mcp__n8n__start_run, mcp__n8n__get_status, mcp__n8n__submit_plan_review, mcp__n8n__submit_design_review
---

# 파이프라인 (조율과 공통 계층)

에이전트 맵의 실행 순서입니다. **Mechanics**로 규칙과 수치를 먼저 확정하고, **Designer → Designer QA**와 **Developer → Developer QA**를 동시에 돌린 뒤, 둘 다 끝나면 **Publisher**를 돌립니다. QA 보고서는 `output/qa_out/`과 배포 폴더 `output/dist/qa/`에 남습니다. 재생 폴더에 Mechanics 응답이 없으면(예: `replay_api`) Mechanics는 건너뜁니다.

## 구성

| 파일 | 하는 일 |
|---|---|
| `pipeline.py` | 실행 순서 |
| `llm.py` | `ClaudeClient`(API), `ReplayClient`(replay/ 응답 재사용), `RecordingClient`(응답 저장) |
| `util.py` | 경로, 문서 읽기, 응답 파싱 |
| `contract.py` | `docs/ASSET_LIST.md`의 에셋 ID·변형·애니메이션 이름을 읽어 세 에이전트가 같은 기준으로 검사 |
| `__main__.py` | 명령줄 |
| `graph.py` | 맨 위 상태 그래프 (n8n이 노드 하나씩 부름; Planner · Designer 설계표 사슬은 노드 안에서 LangGraph): 노드(state → state), 간선, 조건 간선(QA 판정·사람의 결정), 끼어들기(사람 검토). n8n 워크플로의 원본 |
| `server.py` | 에이전트 HTTP 서버 (`serve`): n8n이 `POST /node/<이름>`으로 노드를 부르고, `/review`가 사람 검토 화면 |
| `review.py` | 사람 검토 화면(동작 미리보기·배경·소리·QA 문제)과 n8n 양식 요약 |

## 실행

```bash
python -m stairs_agents run                    # Claude API (ANTHROPIC_API_KEY 필요)
python -m stairs_agents run --record           # 응답을 replay/ 에 저장
python -m stairs_agents run --replay replay    # API 키 없이 실행, 마지막에 "동작 확인 통과"
python -m stairs_agents qa --replay replay     # 이미 만든 결과물에 QA만
python -m unittest discover tests              # Mechanics 검사기, QA 시험
python -m stairs_agents graph --replay replay_api             # 같은 그래프를 n8n 없이 (사람 검토는 명령줄)
python -m stairs_agents serve --replay replay_api --art pixellab   # n8n이 부르는 에이전트 서버 (:8765)
```

## Claude Code에서 n8n 다루기 (MCP)

`.mcp.json`의 `n8n` 서버(`tools/n8n/stairs_mcp.json`, n8n MCP Server Trigger)로: `mcp__n8n__start_run`(실행 시작) → `mcp__n8n__get_status`(어디서 기다리는지) →
사람이 정한 결정으로 `mcp__n8n__submit_plan_review` · `mcp__n8n__submit_design_review`. 사람 검토의 결정은 **사람이 정한다** — 이 도구로 대신 승인하지 않는다 (사람이 말한 결정을 옮길 때만 쓴다).

## n8n 워크플로 (디자인 루프에 Human in the loop)

`tools/n8n/stairs_design_loop.json` (`python tools/n8n/build_workflow.py`가 `graph.py`로 만든다). n8n에 가져와 게시하면:
시작 양식/웹훅 → init → Mechanics → (Developer → Developer QA ↺) ∥ (Designer → Designer QA → 사람에게 알림 → **사람 검토 양식(Wait)** → 사람 검토 반영 → 승인/고쳐서 다시 ↺/중단) → 합류 → Publisher → 화면 대조 QA → 끝.
사람 검토 양식 주소는 서명되어 있어 n8n이 에이전트 서버에 알리고(`/notify`), 검토 화면 `/review`의 "결정 양식 열기"로 연다.

선택 사항: `--model`(기본 claude-sonnet-5-5), `--max-tokens`(기본 64000), `--no-resource-db`, `--no-qa`, `--strict-qa`(QA fail이면 Publisher 전에 멈춤).

API 키는 환경 변수 `ANTHROPIC_API_KEY`로만 넘기고, 파일에 적거나 저장소에 올리지 않습니다.

## 금기 (모든 에이전트)

일하기 전에 금기를 읽고 따른다: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.
읽는 곳 (앞의 것이 없으면 다음): Figma '에이전트 계획' 페이지의 금기 상자 → `docs/PLAN.md` → 백업 `docs/rules/RULES.txt` (`.docx` · `.xlsx`도 같은 내용).
원본은 `stairs_agents/plan_rules.py`의 `TABOOS`이고, 백업 파일은 Planner가 원본으로 다시 만든다 (`python -m stairs_agents rules`).

> 아래 지시문과 코드는 저장소의 원본 파일을 그대로 옮긴 사본입니다. 실제로 실행되는 것은 원본 파일이므로, 고칠 때는 원본을 고치고 이 문서도 함께 갱신합니다.

## 에이전트 코드 (stairs_agents/)

### `stairs_agents/pipeline.py`

```python
"""에이전트 맵대로 실행한다: Mechanics로 규칙을 확정하고, Designer와 Developer를 동시에 돌린 뒤 Publisher를 돌린다.

Designer와 Developer 뒤에는 각자의 QA 에이전트(Designer QA, Developer QA)가 바로 이어서 돈다.
Publisher 뒤에는 Developer QA 2단계(화면 대조, qa_screens.py)가 실제 게임 화면을 컨셉 화면과 비교한다.
QA마다 판정이 pass가 아니면 고칠 점을 만든 에이전트에게 돌려줘 다시 만들고 다시 확인하기를 최대 11번 되풀이한다(qa_rounds).
화면 대조가 pass가 아니면 Developer를 고쳐 다시 만들고 Developer QA, Publisher, 화면 대조를 다시 돈다.
QA 판정이 fail이면 경고만 남기고 계속하며, strict_qa=True면 Publisher 전에 멈춘다.
"""
from __future__ import annotations

import shutil
import time
from concurrent.futures import ThreadPoolExecutor

from .designer import DesignerAgent
from .developer import DeveloperAgent
from .mechanics import MechanicsAgent
from .publisher import PublisherAgent
from .qa_designer import DesignerQAAgent
from .qa_developer import DeveloperQAAgent
from .qa import MAX_ROUNDS, qa_loop
from .qa_screens import run_screen_qa
from .llm import ReplayClient
from .util import Paths, log


def run_pipeline(llm, paths: Paths, use_resource_db: bool = True, skip_test: bool = False,
                 qa: bool = True, strict_qa: bool = False, qa_rounds: int = MAX_ROUNDS, designer=None) -> dict:
    t0 = time.time()
    # Developer가 mechanics.json을 읽으므로 Mechanics를 먼저 끝낸다
    mech = MechanicsAgent(llm, paths).run()
    designer = designer or DesignerAgent(llm, paths, use_resource_db=use_resource_db)
    developer = DeveloperAgent(llm, paths)
    qa_results = {}
    can_retry = llm is not None and not isinstance(llm, ReplayClient)   # 재생 모드는 다시 만들어도 같은 응답

    def with_qa(agent, qa_agent, key):
        if not qa:
            return agent.run()
        res, qa_results[key] = qa_loop(paths, key, lambda fb, n: agent.run(feedback=fb, round_no=n),
                                       lambda n: qa_agent.run(round_no=n), qa_rounds, can_retry)
        return res

    with ThreadPoolExecutor(max_workers=2) as ex:
        f_des = ex.submit(with_qa, designer, DesignerQAAgent(llm, paths), "designer")
        f_dev = ex.submit(with_qa, developer, DeveloperQAAgent(llm, paths), "developer")
        errors = {}
        for name, f in (("Designer", f_des), ("Developer", f_dev)):
            if f.exception():
                errors[name] = f.exception()
                log.error("[%s] 실패: %s", name, f.exception())
        if errors:
            raise RuntimeError("에이전트 실패: " + ", ".join(f"{k}: {v}" for k, v in errors.items()))
        design, dev = f_des.result(), f_dev.result()

    failed = [k for k, r in qa_results.items() if r["verdict"] == "fail"]
    for k in failed:
        log.warning("[%s QA] 판정 fail: output/qa_out/%s_qa.md 를 보세요", k.capitalize(), k)
    if strict_qa and failed:
        raise RuntimeError("QA 판정 fail: " + ", ".join(failed))

    publisher = PublisherAgent(paths)
    if skip_test:
        publisher.test = lambda: False
    pub = publisher.run()
    if qa and not skip_test:  # Developer QA 2단계: Publisher가 찍은 화면을 컨셉 화면과 대조, 고치면 Developer부터 다시
        state = {"pub": pub}

        def rebuild(fb, n):
            if n == 1:
                return state["pub"]
            developer.run(feedback=fb, round_no=n)
            qa_results["developer"] = DeveloperQAAgent(llm, paths).run(round_no=n)
            state["pub"] = publisher.run()
            return state["pub"]
        pub, qa_results["screens"] = qa_loop(paths, "screens", rebuild, lambda n: run_screen_qa(llm, paths, round_no=n),
                                             qa_rounds, can_retry)
    qa_dir = paths.out / "qa_out"
    if qa_dir.exists():  # QA 보고서를 배포 폴더에 함께 둔다
        shutil.copytree(qa_dir, paths.dist / "qa", dirs_exist_ok=True)
    log.info("파이프라인 완료 (%.1f초): %s", time.time() - t0, pub["zip"])
    return {"mechanics": mech, "designer": design, "developer": dev, "qa": qa_results, "publisher": pub}
```

### `stairs_agents/llm.py`

```python
"""LLM 호출 계층.

ClaudeClient   Anthropic Messages API를 스트리밍으로 호출한다 (ANTHROPIC_API_KEY 필요).
ReplayClient   replay/ 폴더에 저장된 응답을 돌려준다. API 키 없이 파이프라인을 시험할 때 쓴다.
RecordingClient 실제 응답을 replay/ 형식으로 저장해 다음 실행에서 재사용할 수 있게 한다.

세 클라이언트 모두 complete(agent, step, system, user, images=None) 하나의 메서드만 가진다.
images는 PNG 파일 경로 목록이며 ClaudeClient만 메시지에 이미지로 넣는다 (QA 에이전트가 화면을 보고 검토할 때 쓴다).
"""
from __future__ import annotations

import base64
import os
import time
from pathlib import Path

DEFAULT_MODEL = "claude-sonnet-5-5"


class LLMError(RuntimeError):
    pass


def _http_module():
    """anthropic이 쓰는 HTTP 모듈 (판에 따라 httpx2 또는 httpx)"""
    try:
        import httpx2 as m
    except ImportError:
        import httpx as m
    return m


class ClaudeClient:
    def __init__(self, model: str = DEFAULT_MODEL, max_tokens: int = 128000, retries: int = 3):
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise LLMError("anthropic 패키지가 없습니다. pip install anthropic") from e
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise LLMError("ANTHROPIC_API_KEY 환경 변수가 설정되어 있지 않습니다.")
        self._anthropic = anthropic
        httpx = _http_module()
        # 다시 시도할 오류: API 연결 · 속도 제한 · 서버 오류, 그리고 긴 응답을 받다 연결이 끊긴 경우
        # (스트림 중간에 끊기면 anthropic 오류로 감싸지지 않고 httpx.RemoteProtocolError 등으로 올라온다)
        self._retry_errors = (anthropic.APIConnectionError, anthropic.RateLimitError, anthropic.InternalServerError,
                              httpx.TransportError)
        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens
        self.retries = retries

    def complete(self, agent: str, step: str, system: str, user: str, images=None) -> str:
        content = [{"type": "image", "source": {"type": "base64", "media_type": "image/png",
                    "data": base64.b64encode(Path(p).read_bytes()).decode()}} for p in images or []]
        content.append({"type": "text", "text": user})
        last_err = None
        for attempt in range(1, self.retries + 1):
            try:
                with self.client.messages.stream(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    system=system,
                    messages=[{"role": "user", "content": content}],
                ) as stream:
                    msg = stream.get_final_message()
                text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
                if msg.stop_reason == "max_tokens":
                    dbg = Path("llm_truncated"); dbg.mkdir(exist_ok=True)
                    (dbg / f"{agent}_{step}.txt").write_text(text, encoding="utf-8")
                    raise LLMError(f"[{agent}/{step}] 응답이 max_tokens({self.max_tokens})에서 잘렸습니다.")
                return text
            except self._retry_errors as e:
                last_err = e
                print(f"[LLM] {agent}/{step} {attempt}/{self.retries}번째 실패, 다시 시도: {type(e).__name__}: {e}", flush=True)
                time.sleep(5 * attempt)
        raise LLMError(f"[{agent}/{step}] API 호출 실패: {last_err}")


class ReplayClient:
    """replay/<agent>_<step>.txt 파일을 응답으로 돌려준다."""

    def __init__(self, replay_dir: Path):
        self.replay_dir = Path(replay_dir)

    def complete(self, agent: str, step: str, system: str, user: str, images=None) -> str:
        path = self.replay_dir / f"{agent}_{step}.txt"
        if not path.exists():
            raise LLMError(f"재생 응답 파일이 없습니다: {path}")
        return path.read_text(encoding="utf-8")


class RecordingClient:
    """다른 클라이언트의 응답을 replay 형식으로 저장한다."""

    def __init__(self, inner, replay_dir: Path):
        self.inner = inner
        self.replay_dir = Path(replay_dir)
        self.replay_dir.mkdir(parents=True, exist_ok=True)

    def complete(self, agent: str, step: str, system: str, user: str, images=None) -> str:
        text = self.inner.complete(agent, step, system, user, images)
        (self.replay_dir / f"{agent}_{step}.txt").write_text(text, encoding="utf-8")
        return text
```

### `stairs_agents/util.py`

````python
"""경로, 입력 문서 읽기, LLM 응답 파싱 도구."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

log = logging.getLogger("stairs_agents")


@dataclass
class Paths:
    root: Path = ROOT
    out: Path = ROOT / "output"

    @property
    def docs(self) -> Path: return self.root / "docs"
    @property
    def prompts(self) -> Path: return self.root / "prompts"
    @property
    def data(self) -> Path: return self.root / "data"
    @property
    def design_out(self) -> Path: return self.out / "design_out"
    @property
    def mech_out(self) -> Path: return self.out / "mech_out"
    @property
    def dev_out(self) -> Path: return self.out / "dev_out"
    @property
    def build(self) -> Path: return self.out / "build"
    @property
    def dist(self) -> Path: return self.out / "dist"


def read(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def load_prompt(paths: Paths, name: str) -> str:
    return read(paths.prompts / f"{name}.md")


def extract_json(text: str, tag: str = "json") -> dict:
    """<json>...</json> 블록, 없으면 ```json 펜스, 없으면 첫 { 부터 마지막 } 까지를 JSON으로 읽는다."""
    m = re.search(rf"<{tag}>\s*(.*?)\s*</{tag}>", text, re.S)
    if not m:
        m = re.search(r"```json\s*(.*?)```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM 응답의 JSON을 읽지 못했습니다: {e}") from e


FILE_RE = re.compile(r'<file\s+path="([^"]+)"\s*>\n?(.*?)\n?</file>', re.S)


def extract_files(text: str) -> dict[str, str]:
    """<file path="...">내용</file> 블록들을 {경로: 내용}으로 돌려준다."""
    files = {p.strip(): body for p, body in FILE_RE.findall(text)}
    if not files:
        raise ValueError("LLM 응답에서 <file path=\"...\"> 블록을 찾지 못했습니다.")
    for p in files:
        if p.startswith("/") or ".." in Path(p).parts:
            raise ValueError(f"허용되지 않는 파일 경로입니다: {p}")
    return files


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
````

### `stairs_agents/contract.py`

```python
"""docs/ASSET_LIST.md 의 에셋 ID, 변형, 애니메이션 이름을 읽어 세 에이전트가 같은 기준으로 검사하게 한다."""
from __future__ import annotations

import re
from pathlib import Path


def _rows(md: str, header_start: str) -> list[list[str]]:
    """header_start 로 시작하는 표의 본문 행을 돌려준다."""
    lines = md.splitlines()
    out, inside = [], False
    for ln in lines:
        if ln.startswith("| " + header_start):
            inside = True
            continue
        if inside:
            if ln.startswith("|---"):
                continue
            if not ln.startswith("|"):
                break
            out.append([c.strip() for c in ln.strip("|").split("|")])
    return out


def load_contract(asset_list: Path) -> dict:
    md = Path(asset_list).read_text(encoding="utf-8")
    sheets, desc = {}, {}
    for aid, variants, anims, *rest in _rows(md, "에셋 ID | 변형"):
        desc[aid] = rest[0] if rest else ""
        sheets[aid] = {
            "variants": [v.strip() for v in variants.split(",")],
            "animations": [a.strip() for a in anims.split(",")],
        }
    images = [r[0] for r in _rows(md, "에셋 ID | 내용과")]
    sounds = {r[0]: r[1] == "예" for r in _rows(md, "에셋 ID | 반복")}
    desc.update({r[0]: r[1] for r in _rows(md, "에셋 ID | 내용과") if len(r) > 1})
    desc.update({r[0]: r[2] for r in _rows(md, "에셋 ID | 반복") if len(r) > 2})
    if not sheets or not images or not sounds:
        raise ValueError("ASSET_LIST.md 에서 표를 읽지 못했습니다.")
    return {"sheets": sheets, "images": images, "sounds": sounds, "desc": desc}   # desc: 에셋마다 ASSET_LIST의 설명 (PixelLab 설계표가 쓴다)


def check_manifest(contract: dict, manifest: dict) -> list[str]:
    """Designer 매니페스트가 계약을 모두 덮는지 검사하고 문제 목록을 돌려준다."""
    problems = []
    for aid, c in contract["sheets"].items():
        s = manifest.get("sprites", {}).get(aid)
        if not s:
            problems.append(f"스프라이트 없음: {aid}")
            continue
        for v in c["variants"]:
            if v not in s["variants"]:
                problems.append(f"{aid}: 변형 없음 {v}")
        for a in c["animations"]:
            if a not in s["animations"]:
                problems.append(f"{aid}: 애니메이션 없음 {a}")
    for aid in contract["images"]:
        if aid not in manifest.get("images", {}):
            problems.append(f"이미지 없음: {aid}")
    for aid in contract["sounds"]:
        if aid not in manifest.get("sounds", {}):
            problems.append(f"사운드 없음: {aid}")
    return problems
```

### `stairs_agents/__main__.py`

```python
"""명령줄 실행.

  python -m stairs_agents run                       # Claude API로 실행 (ANTHROPIC_API_KEY 필요)
  python -m stairs_agents run --record              # API 응답을 replay/ 에 저장
  python -m stairs_agents run --replay replay       # 저장된 응답으로 실행 (API 키 불필요)
  python -m stairs_agents planner [--request "..."]  # 이번 계획 → output/plan/plan.json · docs/PLAN.md · Figma '에이전트 계획' 페이지 스크립트
                                                     #   (게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드를 바꾸는 일은 거절)
  python -m stairs_agents rules [--check]           # 금기와 규칙 백업 docs/rules/RULES.txt · .docx · .xlsx (Figma를 못 읽을 때)
  python -m stairs_agents qa-planner --replay replay # Planner QA: 계획의 규칙 · 짜임 · 순서 · 끝나는 조건
  python -m stairs_agents mechanics|designer|developer|publisher [...]   # 에이전트 하나만 실행
  python -m stairs_agents qa --replay replay        # 이미 만든 결과물에 Designer QA, Developer QA만 실행
  python -m stairs_agents qa-designer|qa-developer  # QA 하나만
  python -m stairs_agents qa-sprite|qa-animation|qa-sound|qa-ratio --replay replay  # Designer 하위 QA 하나만
  python -m stairs_agents qa-screens --replay replay # Publisher가 찍은 화면을 컨셉 화면과 대조
  python -m stairs_agents designer --art pixellab   # Designer 하위 에이전트가 PixelLab으로 그림·동작·소리를 다시 만듦 (PIXELLAB_API_TOKEN)
  python -m stairs_agents serve --port 8765         # n8n 워크플로(tools/n8n)가 부르는 에이전트 HTTP 서버 (사람 검토 화면 포함)
  python -m stairs_agents graph [--auto-approve] [--answers 답.json] [--request "..."]
                                                    # 같은 그래프(graph.py)를 n8n 없이: 계획 · 디자인 루프의 사람 검토는 명령줄(또는 답 파일)에서
"""
from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from .designer import DesignerAgent
from .developer import DeveloperAgent
from .llm import DEFAULT_MODEL, ClaudeClient, LLMError, RecordingClient, ReplayClient
from .mechanics import MechanicsAgent
from .pipeline import run_pipeline
from .publisher import PublisherAgent
from .qa_designer import DesignerQAAgent
from .qa_developer import DeveloperQAAgent
from .qa_screens import run_screen_qa
from .util import ROOT, Paths


def make_llm(args):
    if args.replay:
        return ReplayClient(Path(args.replay))
    client = ClaudeClient(model=args.model, max_tokens=args.max_tokens)
    return RecordingClient(client, Path(args.record_dir)) if args.record else client


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="stairs_agents", description="승급의 계단 에이전트 PoC")
    ap.add_argument("command", choices=["serve", "graph", "run", "planner", "qa-planner", "rules", "mechanics", "designer", "developer", "publisher", "qa", "qa-designer", "qa-developer", "qa-screens", "qa-sprite", "qa-animation", "qa-sound", "qa-ratio"])
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Claude 모델 (기본 {DEFAULT_MODEL})")
    ap.add_argument("--max-tokens", type=int, default=128000)   # Sonnet 5.5 스트리밍 출력 한도 128K
    ap.add_argument("--replay", help="저장된 응답 폴더로 실행 (API 호출 없음)")
    ap.add_argument("--record", action="store_true", help="API 응답을 --record-dir 에 저장")
    ap.add_argument("--record-dir", default=str(ROOT / "replay_api"), help="응답 저장 폴더 (기본 replay_api)")
    ap.add_argument("--no-resource-db", action="store_true", help="Designer가 원본 리소스 데이터베이스를 쓰지 않음")
    ap.add_argument("--out", default=str(ROOT / "output"), help="출력 폴더")
    ap.add_argument("--no-qa", action="store_true", help="QA 에이전트를 돌리지 않음")
    ap.add_argument("--strict-qa", action="store_true", help="QA 판정이 fail이면 Publisher 전에 멈춤")
    ap.add_argument("--qa-rounds", type=int, default=11, help="QA 고침 반복 최대 횟수 (1~11, 기본 11)")
    ap.add_argument("--art", choices=["spec", "pixellab"], default="spec", help="그림·소리 만드는 방법: spec(Claude 명세 → 그림) · pixellab(PixelLab 생성)")
    ap.add_argument("--pixellab-cache", default=str(ROOT / "replay_pixellab"), help="PixelLab 결과 저장 폴더 (같은 요청은 다시 보내지 않음)")
    ap.add_argument("--pixellab-max-jobs", type=int, default=None, help="한 번 실행에서 보낼 PixelLab 생성 요청 수 상한 (기본 200)")
    ap.add_argument("--check", action="store_true", help="rules: 백업 파일이 원본과 같은지만 검사")
    ap.add_argument("--request", default="", help="planner: 사람의 요청 (얼린 영역을 바꾸라는 요청은 거절된다)")
    ap.add_argument("--port", type=int, default=8765, help="serve: 포트")
    ap.add_argument("--auto-approve", action="store_true", help="graph: 사람 검토를 묻지 않고 승인")
    ap.add_argument("--answers", help="graph: 사람 검토의 답 JSON 파일 {\"plan_review\": [양식, ...], \"human_review\": [양식, ...]} (차례대로 쓰고, 다 쓰면 묻는다)")
    ap.add_argument("--max-rounds", type=int, default=3, help="graph: 디자인·개발 루프 최대 횟수 (1~11)")
    ap.add_argument("--no-publisher-test", action="store_true", help="graph: Publisher의 Playwright 동작 확인과 화면 대조를 건너뜀")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    paths = Paths(out=Path(args.out).resolve())

    if args.command == "rules":   # 금기와 규칙 백업 (LLM 없이)
        from .rules_files import check_rules, write_rules
        if not args.check:
            for f in write_rules(paths):
                print("작성:", f)
        probs = check_rules(paths)
        print("\n".join(probs) if probs else "금기 백업 파일 3개가 원본(plan_rules.py)과 같습니다.")
        return 1 if probs else 0
    if args.command == "publisher":
        result = PublisherAgent(paths).run()
        return 0 if result["passed"] else 1
    try:
        llm = make_llm(args)
    except LLMError as e:
        print(f"오류: {e}\nAPI 키 없이 시험하려면 --replay replay 를 붙여 실행하세요.", file=sys.stderr)
        return 2
    def make_designer():
        pl = None
        if args.art == "pixellab":
            from .pixellab import PixelLab
            pl = PixelLab(cache_dir=Path(args.pixellab_cache), offline=bool(args.replay) and not os.environ.get("PIXELLAB_API_TOKEN"),
                          max_jobs=args.pixellab_max_jobs)
        return DesignerAgent(llm, paths, use_resource_db=not args.no_resource_db, art=args.art, pixellab=pl)

    if args.command == "serve":
        from .server import serve
        serve(llm, paths, make_designer, port=args.port)
        return 0
    if args.command == "graph":
        from . import graph
        ctx = graph.Context(llm, paths, make_designer, base_url=f"http://127.0.0.1:{args.port}")
        human, plan_human = (None, None) if args.auto_approve else (graph.ask_terminal, graph.ask_plan_terminal)
        if args.answers:
            import json as _j
            ans = _j.loads(Path(args.answers).read_text(encoding="utf-8"))
            def from_file(kind, fallback):
                q = list(ans.get(kind, []))
                return lambda s: q.pop(0) if q else (fallback(s) if fallback else {"decision": "approve"})
            human, plan_human = from_file("human_review", human), from_file("plan_review", plan_human)
        st = graph.run(ctx, {"max_rounds": args.max_rounds, "publisher_test": not args.no_publisher_test, "request": args.request},
                       human=human, plan_human=plan_human)
        print(f"그래프 끝: {st['result']} (output/graph_runs/{st['run_id']}.json)")
        return 0 if st["result"] == "done" else 1
    if args.command == "planner":
        from .planner import PlannerAgent
        plan = PlannerAgent(llm, paths).run(args.request)
        print(f"계획: 일 {len(plan['tasks'])}개, 거절 {len(plan['rejected'])}개 → docs/PLAN.md, output/plan/figma_plan.js (Figma에 올리기: stairs-planner)")
        return 0
    if args.command == "qa-planner":
        from .qa_planner import PlannerQAAgent
        return 1 if PlannerQAAgent(llm, paths).run()["verdict"] == "fail" else 0
    if args.command == "mechanics":
        result = MechanicsAgent(llm, paths).run()
        return 1 if result["problems"] and not result["skipped"] else 0
    if args.command in ("qa-sprite", "qa-animation", "qa-sound", "qa-ratio"):   # Designer 하위 QA 하나만
        from .qa_animation import AnimationQAAgent
        from .qa_ratio import RatioQAAgent
        from .qa_sound import SoundQAAgent
        from .qa_sprite import SpriteQAAgent
        agent = {"qa-sprite": SpriteQAAgent, "qa-animation": AnimationQAAgent, "qa-sound": SoundQAAgent, "qa-ratio": RatioQAAgent}[args.command]
        return 1 if agent(llm, paths).run()["verdict"] == "fail" else 0
    if args.command == "qa-screens":
        return 1 if run_screen_qa(llm, paths)["verdict"] == "fail" else 0
    if args.command in ("qa", "qa-designer", "qa-developer"):
        verdicts = []
        if args.command != "qa-developer":
            verdicts.append(DesignerQAAgent(llm, paths).run()["verdict"])
        if args.command != "qa-designer":
            verdicts.append(DeveloperQAAgent(llm, paths).run()["verdict"])
        return 1 if "fail" in verdicts else 0
    if args.command == "designer":
        make_designer().run()
        return 0
    if args.command == "developer":
        DeveloperAgent(llm, paths).run()
        return 0
    result = run_pipeline(llm, paths, use_resource_db=not args.no_resource_db, qa=not args.no_qa, strict_qa=args.strict_qa,
                          qa_rounds=args.qa_rounds, designer=make_designer())
    return 0 if result["publisher"]["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
```

### `stairs_agents/__init__.py`

```python
"""승급의 계단 에이전트 PoC: Designer, Developer, Publisher."""
```

### `stairs_agents/graph.py`

```python
"""에이전트 파이프라인을 LangGraph 꼴의 상태 그래프로 (n8n 워크플로 tools/n8n/stairs_design_loop.json의 원본).
이 맨 위 그래프는 n8n이 노드 하나씩 부르므로(POST /node/<이름>) 같은 생각(상태 · 노드 · 간선 · 끼어들기)을 파이썬으로 짰다.
노드 안의 그래프는 LangGraph(langgraph 1.2.25)다: Planner(planner.PlannerAgent.graph — 영역 4개를 Send로 동시에 → 합치기 → 순서)와
Designer 설계표 사슬(designer.DesignerAgent.plan_graph — 지시 → 설계표 → 코드 관문 → 고쳐 쓰기).

LangGraph처럼:
  - 상태(state): 노드 사이를 오가는 JSON 하나. 노드는 state를 받아 새 state를 돌려준다 (node(ctx, state) -> state).
  - 간선(EDGES): 다음 노드. 조건 간선(CONDITIONAL): 라우터 함수가 고른 이름으로 간다 (QA 판정·사람의 결정).
  - 끼어들기(INTERRUPTS): 사람이 검토할 때까지 멈추는 노드 — Planner QA 뒤의 plan_review, Designer QA 뒤의 human_review (Human in the loop).
  - 갈래(fan-out)와 합류(JOIN): mechanics 뒤에 디자인 갈래와 개발 갈래가 동시에, 둘 다 끝나면 publisher.

계획 루프 (사람이 들어감):
  plan(Planner: 계획 → plan.json · docs/PLAN.md · Figma '에이전트 계획') → plan_qa(Planner QA) → plan_review(사람)
    ├ 승인 (뺄 일은 바로 뺌) → mechanics
    ├ 고쳐서 다시 짜기 → plan (사람의 고칠 점 + Planner QA 고칠 점, 규칙이 사람의 요청보다 앞섬)
    └ 중단 → finish

디자인 루프 (사람이 들어감):
  design(Sprite ∥ Sounds → Animation) → design_qa(Designer QA + Sprite·Animation·Sounds QA) → human_review(사람)
    ├ 승인            → join
    ├ 고쳐서 다시 만들기 → design (QA 고칠 점 + 사람의 고칠 점, [스프라이트]·[애니메이션]·[사운드] 표시로 하위 에이전트에게)
    └ 중단            → finish
개발 루프 (자동): developer → developer_qa → pass면 join, 아니면 developer (최대 max_rounds)

n8n에서는 노드마다 에이전트 서버(python -m stairs_agents serve)의 POST /node/<이름>을 부르고(state를 본문으로),
human_review는 n8n Wait 노드(양식 제출로 다시 시작)가 맡는다. 이 파일의 run()은 n8n 없이 같은 그래프를 돈다 (시험·명령줄).
"""
from __future__ import annotations

import copy
import time
import uuid

from .util import log, write_json

START, END, JOIN = "__start__", "__end__", "join"
MAX_ROUNDS = 11
TAGS = {"sprite": "[스프라이트]", "animation": "[애니메이션]", "sound": "[사운드]"}
# 사람 검토 양식의 칸 이름 (n8n Wait 노드 양식과 같다)
FORM = {"decision": "결정", "sprite": "스프라이트 고칠 점", "animation": "애니메이션 고칠 점", "sound": "사운드 고칠 점", "use_qa": "QA 고칠 점도 함께 보내기"}
DECISIONS = {"승인": "approve", "고쳐서 다시 만들기": "revise", "중단": "stop"}
# 계획 사람 검토 양식 (Planner QA 뒤, n8n Wait 노드 양식과 같다)
PLAN_FORM = {"decision": "계획 결정", "notes": "계획 고칠 점", "drop": "뺄 일 (id, 쉼표로)", "use_qa": "Planner QA 고칠 점도 함께 보내기"}
PLAN_DECISIONS = {"승인": "approve", "고쳐서 다시 짜기": "revise", "중단": "stop"}


class Context:
    """노드가 쓰는 것: llm, paths, Designer 만들기, Publisher 동작 확인 여부"""

    def __init__(self, llm, paths, make_designer, base_url: str = "http://127.0.0.1:8765"):
        self.llm, self.paths, self.make_designer, self.base_url = llm, paths, make_designer, base_url


# ---------------------------------------------------------------- 노드 (state -> state)
def node_init(ctx, s):
    s = copy.deepcopy(s or {})
    s.setdefault("run_id", time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4])
    s["max_rounds"] = max(1, min(MAX_ROUNDS, int(s.get("max_rounds") or 3)))
    s.setdefault("publisher_test", True)
    s["agent_url"] = s.get("agent_url") or ctx.base_url
    s.setdefault("log", []).append({"node": "init", "t": time.strftime("%H:%M:%S")})
    return s


def node_plan(ctx, s):
    """Planner: 이번 계획 (얼린 영역 — 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드 — 을 바꾸는 일은 거절)"""
    from .planner import PlannerAgent
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    p = PlannerAgent(ctx.llm, ctx.paths).run(s.get("request", ""), feedback=pl.get("next_feedback") or None,
                                             round_no=pl["round"], drop=pl.get("drop") or None)
    s["plan"] = {"tasks": len(p["tasks"]), "rejected": [r.get("title") for r in p["rejected"]], "figma": p["figma"],
                 "list": [f"{t['id']} [{t['agent']}] {t['title']}" for t in p["tasks"]]}
    return _log(s, "plan", round=pl["round"], tasks=len(p["tasks"]), rejected=len(p["rejected"]))


def node_plan_qa(ctx, s):
    """Planner QA: 규칙(얼린 영역) · 짜임 · 순서 · 끝나는 조건 · 지난 QA 문제가 들어갔는지. 판정 뒤에 사람 검토"""
    from .qa import feedback_text
    from .qa_planner import PlannerQAAgent
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    rep = PlannerQAAgent(ctx.llm, ctx.paths).run(round_no=pl["round"])
    pl["verdict"] = rep["verdict"]
    pl["issues"] = [{k: i.get(k, "") for k in ("severity", "asset", "problem", "fix")} for i in rep.get("issues", [])][:40]
    pl["qa_feedback"] = feedback_text(rep, pl["round"] + 1)
    pl["review_html"] = plan_form_html(ctx.paths, pl)
    return _log(s, "plan_qa", verdict=pl["verdict"], issues=len(pl["issues"]))


def plan_form_html(paths, pl: dict) -> str:
    """n8n 계획 검토 양식에 넣을 요약 (할 일 표 + Planner QA 문제)"""
    import html, json as _j
    f = paths.out / "plan" / "plan.json"
    plan = _j.loads(f.read_text(encoding="utf-8")) if f.exists() else {"tasks": []}
    rows = "".join(f"<tr><td>{html.escape(t['id'])}</td><td>{html.escape(t['agent'])}</td><td>{html.escape(t['title'])}</td>"
                   f"<td>{html.escape(t.get('done_when', ''))}</td><td>{html.escape(', '.join(t.get('depends_on', [])) or '-')}</td></tr>" for t in plan["tasks"])
    iss = "".join(f"<li>[{html.escape(i['severity'])}] {html.escape(str(i['asset']))}: {html.escape(str(i['problem']))}</li>" for i in pl.get("issues", [])[:12])
    return (f"<p><b>목표</b>: {html.escape(plan.get('goal', ''))}</p><p style='color:#A13D3D'><b>규칙</b>: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다 "
            f"(사람의 고칠 점도 이 규칙으로 다시 검사한다)</p><table border=1 cellpadding=4><tr><th>ID</th><th>에이전트</th><th>할 일</th><th>끝</th><th>먼저</th></tr>{rows}</table>"
            f"<p><b>Planner QA {html.escape(pl.get('verdict', ''))}</b></p><ul>{iss or '<li>문제 없음</li>'}</ul>")


def plan_feedback(pl: dict, form: dict) -> tuple[str, str, list]:
    """계획 검토 양식 → (route, Planner에게 줄 고칠 점, 뺄 일 id)"""
    raw = str(form.get(PLAN_FORM["decision"]) or form.get("decision") or "").strip()
    dec = PLAN_DECISIONS.get(raw) or (raw if raw in PLAN_DECISIONS.values() else None)
    if dec is None:   # 읽지 못한 결정을 승인으로 치지 않는다
        raise ValueError(f"계획 검토의 결정을 읽지 못함: {raw!r} (승인 / 고쳐서 다시 짜기 / 중단)")
    notes = str(form.get(PLAN_FORM["notes"]) or form.get("notes") or "").strip()
    drop = [x.strip() for x in str(form.get(PLAN_FORM["drop"]) or form.get("drop") or "").replace("，", ",").split(",") if x.strip()]
    use_qa = form.get(PLAN_FORM["use_qa"], form.get("use_qa", True)) not in (False, "false", "아니오", [], "")
    fb = [f"# 사람 검토가 돌려준 계획 고칠 점 ({pl.get('round', 1) + 1}번째 계획)",
          "아래를 반영해 계획 전체를 다시 쓴다. 사람이 적은 것이 가장 먼저다. 규칙(게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없음)은 사람의 요청보다 앞선다."]
    fb += [f"- [high] [사람] {ln.strip().lstrip('-').strip()}" for ln in notes.splitlines() if ln.strip()]
    if drop:
        fb.append(f"- [high] [사람] 이 일은 빼라: {', '.join(drop)}")
    if use_qa and pl.get("qa_feedback"):
        fb += [ln for ln in pl["qa_feedback"].splitlines() if ln.startswith("- ")]
    return dec, "\n".join(fb), drop


def node_plan_review(ctx, s, form: dict | None = None):
    """끼어들기 노드 (계획): 사람이 Planner QA 뒤의 계획을 보고 승인 · 고쳐서 다시 짜기 · 중단. 승인 때 뺄 일은 바로 뺀다"""
    import json as _j
    from .planner import drop_tasks, save_plan
    pl = s.setdefault("planning", {}); pl.setdefault("round", 1)
    route, fb, drop = plan_feedback(pl, form or {})
    notes = str((form or {}).get(PLAN_FORM["notes"]) or (form or {}).get("notes") or "")
    pl.setdefault("history", []).append({"round": pl["round"], "verdict": pl.get("verdict"), "decision": route, "notes": notes, "drop": drop})
    if route == "revise" and pl["round"] >= s.get("max_rounds", 3):
        route = "stop"; pl["stop_reason"] = f"최대 {s['max_rounds']}번을 다 씀"
    f = ctx.paths.out / "plan" / "plan.json"
    if f.exists():
        plan = _j.loads(f.read_text(encoding="utf-8"))
        if route == "approve" and drop:
            plan = drop_tasks(plan, drop)
        plan["review"] = {"qa_verdict": pl.get("verdict"), "decision": route, "round": pl["round"], "notes": notes}
        save_plan(ctx.paths, plan)
        s["plan"] = {**s.get("plan", {}), "tasks": len(plan["tasks"]), "list": [f"{t['id']} [{t['agent']}] {t['title']}" for t in plan["tasks"]]}
    if route == "revise":
        pl["next_feedback"] = fb; pl["drop"] = sorted(set(pl.get("drop", [])) | set(drop)); pl["round"] += 1
    pl["route"] = route
    pl.pop("review_html", None)
    return _log(s, "plan_review", decision=route, drop=len(drop))


def node_mechanics(ctx, s):
    from .mechanics import MechanicsAgent
    r = MechanicsAgent(ctx.llm, ctx.paths).run()
    s["mechanics"] = {"problems": r.get("problems", []), "skipped": r.get("skipped", False)}
    return _log(s, "mechanics")


def node_design(ctx, s):
    """Designer. 실패해도 실행을 끝내지 않는다 (사람이 정함 2026-12-02): 오류를 적어 디자인 사람 검토로 넘기고,
    거기서 '고쳐서 다시 만들기'를 고르면 Planner를 다시 돌리지 않고 Designer로 돌아온다."""
    d = s.setdefault("design", {}); d.setdefault("round", 1); d.pop("error", None)
    try:
        m = ctx.make_designer().run(feedback=d.get("next_feedback") or None, round_no=d["round"])
    except Exception as e:   # noqa: BLE001 — PixelLab · Claude 오류 모두
        d["error"] = f"{type(e).__name__}: {str(e)[:400]}"
        d["summary"] = {"error": d["error"]}
        log.warning("[Designer] 끝나지 못함 → 디자인 사람 검토로 (Planner는 다시 하지 않음): %s", d["error"])
        return _log(s, "design", round=d["round"], error=True)
    d["summary"] = {"sprites": len(m.get("sprites", {})), "images": len(m.get("images", {})), "sounds": len(m.get("sounds", {})),
                    "problems": m.get("problems", [])[:20], "art": m.get("art", "spec"), "pixellab": m.get("pixellab")}
    return _log(s, "design", round=d["round"])


def node_design_qa(ctx, s):
    from .qa import feedback_text
    from .qa_designer import DesignerQAAgent
    from .review import form_html
    d = s["design"]
    if d.get("error"):   # Designer가 끝나지 못한 차례: 검사 대신 오류를 사람 검토에 올린다
        rep = {"target": "designer", "verdict": "fail", "issues": [{"severity": "high", "asset": "Designer", "problem": f"Designer가 끝나지 못함: {d['error']}",
                                              "fix": "'고쳐서 다시 만들기'를 고르면 Designer부터 다시 한다 (Planner는 다시 하지 않는다)"}]}
    else:
        rep = DesignerQAAgent(ctx.llm, ctx.paths).run(round_no=d["round"])
    d["verdict"] = rep["verdict"]
    d["issues"] = [{k: i.get(k, "") for k in ("severity", "asset", "problem", "fix")} for i in rep.get("issues", [])][:80]
    d["qa_feedback"] = feedback_text(rep, d["round"] + 1)
    d["review_url"] = f"{s.get('agent_url') or ctx.base_url}/review?round={d['round']}"
    d["review_html"] = form_html(ctx.paths, s.get("agent_url") or ctx.base_url, d)
    return _log(s, "design_qa", verdict=d["verdict"], issues=len(d["issues"]))


def human_feedback(d: dict, form: dict) -> tuple[str, str]:
    """사람 검토 양식 → (route, 다음 차례에 Designer에게 줄 고칠 점). 사람의 줄은 '- [사람] [스프라이트] player: ...' 꼴"""
    raw = str(form.get(FORM["decision"]) or form.get("decision") or "").strip()
    dec = DECISIONS.get(raw) or (raw if raw in DECISIONS.values() else None)
    if dec is None:   # 읽지 못한 결정을 승인으로 치지 않는다
        raise ValueError(f"사람 검토의 결정을 읽지 못함: {raw!r} (승인 / 고쳐서 다시 만들기 / 중단)")
    lines = []
    for part, tag in TAGS.items():
        txt = form.get(FORM[part]) or form.get(part) or ""
        for ln in str(txt).splitlines():
            ln = ln.strip().lstrip("-").strip()
            if ln:
                lines.append(f"- [high] {tag} {ln}")   # 사람의 고칠 점은 가장 먼저
    use_qa = form.get(FORM["use_qa"], form.get("use_qa", True))
    use_qa = use_qa not in (False, "false", "아니오", [], "")
    fb = [f"# 사람 검토가 돌려준 고칠 점 ({d.get('round', 1) + 1}번째 만들기)",
          "아래 문제를 고쳐 다시 만든다. 사람이 적은 것이 가장 먼저다. 문제가 없는 부분은 그대로 둔다."] + lines
    if use_qa and d.get("qa_feedback"):
        fb += [ln for ln in d["qa_feedback"].splitlines() if ln.startswith("- ")]
    return dec, "\n".join(fb)


def node_human_review(ctx, s, form: dict | None = None):
    """끼어들기 노드: 사람의 결정(form)을 받아 route를 정한다. n8n은 Wait 노드 양식의 답을 form으로 보낸다"""
    d = s["design"]
    route, fb = human_feedback(d, form or {})
    d.setdefault("history", []).append({"round": d["round"], "verdict": d.get("verdict"), "decision": route,
                                        "human": {k: (form or {}).get(v, "") for k, v in FORM.items() if k != "decision"}})
    if route == "revise" and d["round"] >= s.get("max_rounds", 3):
        route = "stop"; d["stop_reason"] = f"최대 {s['max_rounds']}번을 다 씀"
    if route == "revise":
        d["next_feedback"] = fb; d["round"] += 1
    d["route"] = route
    d.pop("review_html", None)
    return _log(s, "human_review", decision=route)


DEV_FILES = ("index.html", "game.js", "sprite_definition.json")


def keep_dev_code(paths) -> bool:
    """STAIRS_KEEP_DEV=1 이면 Developer가 Claude를 부르지 않고 지금 게임 코드(output/dev_out)를 그대로 쓴다.
    dev_out이 비어 있으면 마지막 빌드(output/build)에서 되살린다. 쓸 코드가 없으면 False (평소대로 만든다).
    (긴 응답 하나가 13~15분에 끊기는 동안 Design · 사람 검토를 먼저 돌리려고 둔 스위치)"""
    import os
    import shutil
    if os.environ.get("STAIRS_KEEP_DEV") != "1":
        return False
    out = paths.dev_out
    if all((out / f).exists() for f in DEV_FILES):
        return True
    build = paths.build
    src = {"index.html": build / "index.html", "game.js": build / "game.js",
           "sprite_definition.json": build / "assets" / "sprite_definition.json"}
    if not all(p.exists() for p in src.values()):
        return False
    out.mkdir(parents=True, exist_ok=True)
    for name, p in src.items():
        shutil.copy2(p, out / name)
    log.info("[Developer] 지금 게임 코드를 마지막 빌드에서 되살림 → %s", out)
    return True


def node_developer(ctx, s):
    from .developer import DeveloperAgent
    v = s.setdefault("dev", {}); v.setdefault("round", 1)
    if keep_dev_code(ctx.paths):
        log.info("[Developer] STAIRS_KEEP_DEV=1: Claude를 부르지 않고 지금 게임 코드를 그대로 쓴다")
        return _log(s, "developer", round=v["round"], kept=True)
    DeveloperAgent(ctx.llm, ctx.paths).run(feedback=v.get("next_feedback") or None, round_no=v["round"])
    return _log(s, "developer", round=v["round"])


def node_developer_qa(ctx, s):
    from .llm import ReplayClient
    from .qa import feedback_text
    from .qa_developer import DeveloperQAAgent
    v = s["dev"]
    rep = DeveloperQAAgent(ctx.llm, ctx.paths).run(round_no=v["round"])
    v["verdict"] = rep["verdict"]; v["issues"] = len(rep.get("issues", []))
    can_retry = not isinstance(ctx.llm, ReplayClient)   # 재생 모드는 다시 만들어도 같은 응답
    if rep["verdict"] == "pass" or v["round"] >= s.get("max_rounds", 3) or not can_retry:
        v["route"] = "pass"
    else:
        v["route"] = "revise"; v["next_feedback"] = feedback_text(rep, v["round"] + 1); v["round"] += 1
    return _log(s, "developer_qa", verdict=v["verdict"], route=v["route"])


def node_publisher(ctx, s):
    from .publisher import PublisherAgent
    p = PublisherAgent(ctx.paths)
    if not s.get("publisher_test", True):
        p.test = lambda: False
    r = p.run()
    s["publisher"] = {"passed": r.get("passed"), "zip": str(r.get("zip"))}
    return _log(s, "publisher", passed=r.get("passed"))


def node_screens_qa(ctx, s):
    if not s.get("publisher_test", True):
        s["screens"] = {"verdict": "skipped"}; return _log(s, "screens_qa", verdict="skipped")
    from .qa_screens import run_screen_qa
    rep = run_screen_qa(ctx.llm, ctx.paths)
    s["screens"] = {"verdict": rep["verdict"], "issues": len(rep.get("issues", []))}
    return _log(s, "screens_qa", verdict=rep["verdict"])


def node_finish(ctx, s):
    s["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    s["result"] = "stopped" if "stop" in (s.get("design", {}).get("route"), s.get("planning", {}).get("route")) else "done"
    out = {k: v for k, v in s.items() if k not in ("design", "planning")} | {
        "design": {k: v for k, v in s.get("design", {}).items() if k != "review_html"},
        "planning": {k: v for k, v in s.get("planning", {}).items() if k != "review_html"}}
    write_json(ctx.paths.out / "graph_runs" / f"{s['run_id']}.json", out)
    return _log(s, "finish", result=s["result"])


def _log(s, node, **kw):
    s.setdefault("log", []).append({"node": node, "t": time.strftime("%H:%M:%S"), **kw})
    log.info("[그래프] %s %s", node, " ".join(f"{k}={v}" for k, v in kw.items()))
    return s


NODES = {"init": node_init, "plan": node_plan, "plan_qa": node_plan_qa, "plan_review": node_plan_review, "mechanics": node_mechanics, "design": node_design, "design_qa": node_design_qa,
         "human_review": node_human_review, "developer": node_developer, "developer_qa": node_developer_qa,
         "publisher": node_publisher, "screens_qa": node_screens_qa, "finish": node_finish}
INTERRUPTS = {"plan_review", "human_review"}
EDGES = [(START, "init"), ("init", "plan"), ("plan", "plan_qa"), ("plan_qa", "plan_review"), ("mechanics", "design"), ("mechanics", "developer"),   # 갈래 둘
         ("design", "design_qa"), ("design_qa", "human_review"), ("developer", "developer_qa"),
         (JOIN, "publisher"), ("publisher", "screens_qa"), ("screens_qa", "finish"), ("finish", END)]
CONDITIONAL = {"plan_review": (lambda s: s["planning"]["route"], {"approve": "mechanics", "revise": "plan", "stop": "finish"}),
               "human_review": (lambda s: s["design"]["route"], {"approve": JOIN, "revise": "design", "stop": "finish"}),
               "developer_qa": (lambda s: s["dev"]["route"], {"pass": JOIN, "revise": "developer"})}
BRANCHES = {"design": ["design", "design_qa", "human_review"], "dev": ["developer", "developer_qa"]}   # JOIN이 기다리는 두 갈래


def run(ctx: Context, state: dict | None = None, human=None, plan_human=None) -> dict:
    """n8n 없이 그래프를 돈다. human(state) -> 양식 답(dict): 디자인 사람 검토에서 묻는 함수, plan_human(state): 계획 사람 검토에서 묻는 함수
    (명령줄 입력, 답 파일, 시험의 자동 답). 없으면 승인"""
    s = node_init(ctx, state or {})
    # 계획 루프 (사람이 들어감): plan → plan_qa → plan_review
    while True:
        s = node_plan_qa(ctx, node_plan(ctx, s))
        s = node_plan_review(ctx, s, plan_human(s) if plan_human else {"decision": "approve"})
        nxt = CONDITIONAL["plan_review"][1][CONDITIONAL["plan_review"][0](s)]
        if nxt != "plan":
            break
    if nxt == "finish":
        return node_finish(ctx, s)
    s = node_mechanics(ctx, s)
    # 갈래 1: 디자인 루프 (사람이 들어감)
    while True:
        s = node_design_qa(ctx, node_design(ctx, s))
        s = node_human_review(ctx, s, human(s) if human else {"decision": "approve"})
        nxt = CONDITIONAL["human_review"][1][CONDITIONAL["human_review"][0](s)]
        if nxt != "design":
            break
    if nxt == "finish":
        return node_finish(ctx, s)
    # 갈래 2: 개발 루프 (자동)
    while True:
        s = node_developer_qa(ctx, node_developer(ctx, s))
        if CONDITIONAL["developer_qa"][1][CONDITIONAL["developer_qa"][0](s)] == JOIN:
            break
    s = node_screens_qa(ctx, node_publisher(ctx, s))
    return node_finish(ctx, s)


def ask_plan_terminal(s: dict) -> dict:
    """명령줄 계획 검토: 할 일 목록과 Planner QA 문제를 보여 주고 결정 · 고칠 점 · 뺄 일을 묻는다"""
    pl = s["planning"]
    print(f"\n=== 계획 사람 검토 ({pl['round']}번째) — Planner QA 판정 {pl.get('verdict')}, 문제 {len(pl.get('issues', []))}개 (docs/PLAN.md)")
    for ln in s.get("plan", {}).get("list", []):
        print("  " + ln)
    for i in pl.get("issues", [])[:15]:
        print(f"  ! [{i['severity']}] {i['asset']}: {i['problem']}")
    dec = input("결정 (1 승인 / 2 고쳐서 다시 짜기 / 3 중단) > ").strip()
    form = {PLAN_FORM["decision"]: {"1": "승인", "2": "고쳐서 다시 짜기", "3": "중단"}.get(dec, "승인")}
    form[PLAN_FORM["drop"]] = input("뺄 일 id (쉼표로, 없으면 Enter) > ")
    if form[PLAN_FORM["decision"]] == "고쳐서 다시 짜기":
        form[PLAN_FORM["notes"]] = input("계획 고칠 점 (없으면 Enter) > ")
    return form


def ask_terminal(s: dict) -> dict:
    """명령줄 사람 검토: 검토 화면 주소를 보여 주고 결정·고칠 점을 묻는다"""
    d = s["design"]
    print(f"\n=== 사람 검토 ({d['round']}번째) — Designer QA 판정 {d.get('verdict')}, 문제 {len(d.get('issues', []))}개")
    print(f"검토 화면: {d.get('review_url')}  (에이전트 서버가 켜져 있을 때)")
    for i in d.get("issues", [])[:15]:
        print(f"  - [{i['severity']}] {i['asset']}: {i['problem']}")
    dec = input("결정 (1 승인 / 2 고쳐서 다시 만들기 / 3 중단) > ").strip()
    form = {FORM["decision"]: {"1": "승인", "2": "고쳐서 다시 만들기", "3": "중단"}.get(dec, "승인")}
    if form[FORM["decision"]] == "고쳐서 다시 만들기":
        for part in ("sprite", "animation", "sound"):
            form[FORM[part]] = input(f"{FORM[part]} (에셋 이름: 문제, 없으면 Enter) > ")
    return form
```

### `stairs_agents/server.py`

```python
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
```

### `stairs_agents/review.py`

```python
"""사람 검토 화면 (디자인 루프의 Human in the loop).

page_html  에이전트 서버의 GET /review — 시트마다 동작을 실제 빠르기로 움직여 보여 주고(캔버스), 배경, 소리(재생 단추),
           QA 문제(Sprite QA · Animation QA · Sounds QA · Designer QA 규칙)를 [스프라이트]·[애니메이션]·[사운드]로 나눠 보여 준다.
form_html  n8n 사람 검토 양식(Wait 노드)의 html 칸에 넣는 요약 — 판정, 문제 수, 시트 미리보기, 검토 화면 링크.
           (n8n 양식은 스크립트를 막으므로 움직이는 미리보기와 소리는 검토 화면에서 본다)
"""
from __future__ import annotations

import html
import json

TAGS = [("[스프라이트]", "스프라이트"), ("[애니메이션]", "애니메이션"), ("[사운드]", "사운드")]


def _manifest(paths) -> dict:
    p = paths.design_out / "design_manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _group(issues: list) -> dict:
    g = {name: [] for _, name in TAGS}; g["공통 규칙"] = []
    for i in issues:
        name = next((n for t, n in TAGS if t in i.get("asset", "")), "공통 규칙")
        g[name].append(i)
    return g


def thumb_png(paths, aid: str) -> bytes | None:
    """시트의 첫 변형에서 동작마다 첫 프레임을 이어 붙인 미리보기(2배) PNG — 서버의 GET /thumb/<시트>.png"""
    m = _manifest(paths).get("sprites", {}).get(aid)
    if not m:
        return None
    import base64
    return base64.b64decode(_thumb(paths, m).split(",", 1)[1])


def _thumb(paths, m: dict) -> str:
    """시트 미리보기를 data: 주소로 (검토 화면·시험용)"""
    import base64
    import io
    from PIL import Image
    try:
        sheet = Image.open(paths.design_out / m["file"]).convert("RGBA")
    except OSError:
        return ""
    fw, fh = m["frame_w"], m["frame_h"]
    cols = [a["frames"][0] for a in m.get("animations", {}).values() if a.get("frames")][:10]
    strip = Image.new("RGBA", (fw * len(cols) or fw, fh), (42, 44, 49, 255))
    for i, c in enumerate(cols):
        fr = sheet.crop((c * fw, 0, (c + 1) * fw, fh)); strip.paste(fr, (i * fw, 0), fr)
    strip = strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST)
    buf = io.BytesIO(); strip.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def form_html(paths, base: str, d: dict) -> str:
    man = _manifest(paths)
    g = _group(d.get("issues", []))
    rows = "".join(f"<li><b>{html.escape(k)}</b>: {len(v)}개</li>" for k, v in g.items())
    thumbs = "".join(f'<img src="{base}/thumb/{html.escape(aid)}.png" alt="{html.escape(aid)}" title="{html.escape(aid)}" height="{m["frame_h"] * 2}">'
                     for aid, m in man.get("sprites", {}).items())   # n8n 양식은 data: 그림을 지우므로 서버 주소로
    top = "".join(f"<li>[{html.escape(i['severity'])}] {html.escape(i['asset'])}: {html.escape(i['problem'][:140])}</li>"
                  for i in d.get("issues", [])[:8])
    return (f"<p><b>{d.get('round', 1)}번째 결과</b> — Designer QA 판정 <b>{html.escape(str(d.get('verdict')))}</b>, "
            f"문제 {len(d.get('issues', []))}개 (그림: {html.escape(str(man.get('art', 'spec')))})</p><ul>{rows}</ul>"
            f'<p><a href="{html.escape(d.get("review_url", base + "/review"))}" target="_blank">▶ 검토 화면 열기 — 동작을 움직여 보고 소리를 들어 본다</a></p>'
            f"<div>{thumbs}</div>" + (f"<p>QA가 찾은 것 (앞의 8개):</p><ul>{top}</ul>" if top else "") +
            "<p>민얼굴 규칙: 사람은 모두 불특정 다수 — 얼굴에 눈·눈썹·코·입·귀가 보이면 고칠 점으로 적는다.</p>"
            "<p>고칠 점은 한 줄에 하나씩 <code>에셋 이름: 문제</code> 꼴로 (예: <code>player: 머리가 몸에 비해 너무 큼</code>, "
            "<code>rival walk: 무릎이 거꾸로 굽음</code>, <code>sfx_hit: 음악에 묻혀 안 들림</code>).</p>")


def page_html(paths, base: str, d: dict | None = None) -> str:
    man = _manifest(paths)
    qa = {}
    qp = paths.out / "qa_out" / "designer_qa.json"
    if qp.exists():
        qa = json.loads(qp.read_text(encoding="utf-8"))
    issues = (d or {}).get("issues") or qa.get("issues", [])
    g = _group(issues)
    sheets = []
    for aid, m in man.get("sprites", {}).items():
        anims = "".join(f'<figure><canvas data-sheet="{aid}" data-anim="{html.escape(an)}"></canvas><figcaption>{html.escape(an)} · {a.get("fps")}fps · {len(a["frames"])}장</figcaption></figure>'
                        for an, a in m.get("animations", {}).items())
        sheets.append(f'<section><h3>{html.escape(aid)} <small>{m["frame_w"]}×{m["frame_h"]} · 변형 {", ".join(m.get("variants", {}))}</small></h3>'
                      f'<label>변형 <select data-variant="{aid}">' + "".join(f"<option value='{i}'>{html.escape(v)}</option>" for v, i in m.get("variants", {}).items()) +
                      f'</select></label><div class="anims">{anims}</div>'
                      f'<details><summary>시트 전체</summary><img class="px" src="{base}/files/{html.escape(m["file"])}"></details></section>')
    images = "".join(f'<figure><img class="bg" src="{base}/files/{html.escape(m["file"])}"><figcaption>{html.escape(iid)}</figcaption></figure>'
                     for iid, m in man.get("images", {}).items())
    sounds = "".join(f'<li><b>{html.escape(sid)}</b>{" (반복)" if m.get("loop") else ""} <audio controls preload="none" src="{base}/files/{html.escape(m["file"])}"></audio></li>'
                     for sid, m in man.get("sounds", {}).items())
    probs = "".join(f"<h3>{html.escape(k)} ({len(v)})</h3><ul>" + "".join(
        f"<li class='{html.escape(i['severity'])}'>[{html.escape(i['severity'])}] {html.escape(i['asset'])}: {html.escape(i['problem'])}"
        + (f" <i>→ {html.escape(i['fix'])}</i>" if i.get("fix") else "") + "</li>" for i in v) + "</ul>" for k, v in g.items() if v)
    sprites_js = json.dumps({aid: {"file": f"{base}/files/{m['file']}", "fw": m["frame_w"], "fh": m["frame_h"], "anims": m.get("animations", {})}
                             for aid, m in man.get("sprites", {}).items()})
    rnd = (d or {}).get("round", "")
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>승급의 계단 — 디자인 사람 검토 {rnd}</title>
<style>body{{font-family:system-ui,'Noto Sans KR',sans-serif;background:#1E1F22;color:#E8E6DF;margin:24px;max-width:1280px}}
h1{{font-size:24px}} h2{{border-bottom:1px solid #5A5F66;padding-bottom:4px;margin-top:32px}} small{{color:#9aa}}
section{{background:#26282c;border-radius:10px;padding:12px 16px;margin:12px 0}} .anims{{display:flex;flex-wrap:wrap;gap:10px}}
figure{{margin:0;text-align:center;font-size:12px;color:#bbb}} canvas,.px{{image-rendering:pixelated;background:#3a3d44;border-radius:6px}}
.px{{max-width:100%;zoom:2}} .bg{{width:320px;image-rendering:pixelated;border-radius:6px}} #imgs{{display:flex;flex-wrap:wrap;gap:12px}}
li.high{{color:#ff9b8f}} li.mid{{color:#f1d58a}} audio{{height:28px;vertical-align:middle;margin-left:8px}} a{{color:#b8cf7a}} .btn{{display:inline-block;background:#8A9A5B;color:#1E1F22;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none}}</style></head>
<body><h1>디자인 사람 검토 {rnd}번째 — 판정 {html.escape(str((d or {}).get('verdict', qa.get('verdict', ''))))}</h1>
<p>그림: {html.escape(str(man.get('art', 'spec')))} {html.escape(str(man.get('pixellab', '') or ''))}. 결정과 고칠 점은 n8n 양식(또는 명령줄)에 적는다.</p>
{f'<p><a class="btn" href="{html.escape((d or {}).get("form_url"))}" target="_blank">결정 양식 열기 (n8n)</a></p>' if (d or {}).get("form_url") else ''}
<h2>QA가 찾은 것</h2>{probs or '<p>없음</p>'}
<h2>스프라이트 · 동작</h2>{''.join(sheets)}
<h2>배경</h2><div id="imgs">{images}</div>
<h2>소리</h2><ul>{sounds}</ul>
<script>const S={sprites_js};const Z=3;const imgs={{}};
for(const [aid,s] of Object.entries(S)){{const im=new Image();im.src=s.file;imgs[aid]=im;}}
function variant(aid){{const e=document.querySelector(`select[data-variant="${{aid}}"]`);return e?+e.value:0;}}
const cs=[...document.querySelectorAll('canvas')];for(const c of cs){{const s=S[c.dataset.sheet];c.width=s.fw*Z;c.height=s.fh*Z;}}
let t0=performance.now();function tick(now){{for(const c of cs){{const s=S[c.dataset.sheet],a=s.anims[c.dataset.anim],im=imgs[c.dataset.sheet];
 if(!im.complete)continue;const n=a.frames.length,i=a.frames[Math.floor((now-t0)/1000*(a.fps||1))%n];const g=c.getContext('2d');g.imageSmoothingEnabled=false;
 g.clearRect(0,0,c.width,c.height);g.drawImage(im,i*s.fw,variant(c.dataset.sheet)*s.fh,s.fw,s.fh,0,0,s.fw*Z,s.fh*Z);}}requestAnimationFrame(tick);}}
requestAnimationFrame(tick);</script></body></html>"""
```

### `tools/n8n/build_workflow.py`

```python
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
```

### `tests/test_n8n_mcp.py`

```python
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
```
