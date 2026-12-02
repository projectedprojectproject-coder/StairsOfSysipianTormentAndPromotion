"""명령줄 실행.

  python -m stairs_agents run                       # Claude API로 실행 (ANTHROPIC_API_KEY 필요)
  python -m stairs_agents run --record              # API 응답을 replay/ 에 저장
  python -m stairs_agents run --replay replay       # 저장된 응답으로 실행 (API 키 불필요)
  python -m stairs_agents planner [--request "..."]  # 이번 계획 → output/plan/plan.json · docs/PLAN.md · Figma '에이전트 계획' 페이지 스크립트
                                                     #   (게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드를 바꾸는 일은 거절)
  python -m stairs_agents rules [--check]           # 금기와 규칙 백업 docs/rules/RULES.txt · .docx · .xlsx (Figma를 못 읽을 때)
  python -m stairs_agents qa-planner --replay replay # Planner QA: 계획의 규칙 · 짜임 · 순서 · 끝나는 조건
  python -m stairs_agents mechanics|designer|developer|publisher [...]   # 에이전트 하나만 실행
  python -m stairs_agents refactor [--target demo_api] [--measure-only]  # 리팩토링 하네스 1회: 코드 생성 기준 → 후보 → 기준·문법·동작 동일성 확인
  python -m stairs_agents qa --replay replay        # 이미 만든 결과물에 Designer QA, Developer QA만 실행
  python -m stairs_agents qa-designer|qa-developer  # QA 하나만
  python -m stairs_agents qa-sprite|qa-animation|qa-sound --replay replay  # Designer 하위 QA 하나만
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
    ap.add_argument("command", choices=["serve", "graph", "run", "planner", "qa-planner", "rules", "mechanics", "designer", "developer", "refactor", "publisher", "qa", "qa-designer", "qa-developer", "qa-screens", "qa-sprite", "qa-animation", "qa-sound"])
    ap.add_argument("--model", default=DEFAULT_MODEL, help=f"Claude 모델 (기본 {DEFAULT_MODEL})")
    ap.add_argument("--max-tokens", type=int, default=64000)
    ap.add_argument("--replay", help="저장된 응답 폴더로 실행 (API 호출 없음)")
    ap.add_argument("--record", action="store_true", help="API 응답을 --record-dir 에 저장")
    ap.add_argument("--record-dir", default=str(ROOT / "replay_api"), help="응답 저장 폴더 (기본 replay_api)")
    ap.add_argument("--no-resource-db", action="store_true", help="Designer가 원본 리소스 데이터베이스를 쓰지 않음")
    ap.add_argument("--out", default=str(ROOT / "output"), help="출력 폴더")
    ap.add_argument("--target", help="refactor: game.js가 있는 폴더 (기본 output/dev_out)")
    ap.add_argument("--measure-only", action="store_true", help="refactor: 코드 생성 기준만 재고 리팩토링은 하지 않음")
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
    if args.command in ("qa-sprite", "qa-animation", "qa-sound"):   # Designer 하위 QA 하나만
        from .qa_animation import AnimationQAAgent
        from .qa_sound import SoundQAAgent
        from .qa_sprite import SpriteQAAgent
        agent = {"qa-sprite": SpriteQAAgent, "qa-animation": AnimationQAAgent, "qa-sound": SoundQAAgent}[args.command]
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
    if args.command == "refactor":
        from .refactor import RefactorAgent, RefactorQAAgent
        target = (ROOT / args.target) if args.target and not Path(args.target).is_absolute() else (Path(args.target) if args.target else None)
        if args.measure_only:
            from . import codegen_metrics as cm
            r = cm.measure((target or paths.dev_out).joinpath("game.js").read_text(encoding="utf-8"))
            print(f"벌점 {r['penalty']}", r["metrics"]); [print(f"[{i['severity']}] {i['rule']} {i['target']}: {i['problem']}") for i in r["issues"]]
            return 0
        RefactorAgent(llm, paths, target).run()
        return 0 if RefactorQAAgent(paths, target).run()["verdict"] in ("pass", "skipped", "reverted") else 1
    result = run_pipeline(llm, paths, use_resource_db=not args.no_resource_db, qa=not args.no_qa, strict_qa=args.strict_qa,
                          qa_rounds=args.qa_rounds, designer=make_designer())
    return 0 if result["publisher"]["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
