"""Designer 하위 QA(Sprite QA · Animation QA · Sounds QA)가 함께 쓰는 것.

Designer 결과물(output/design_out/design_manifest.json)을 검사기가 읽는 에셋 폴더 꼴(sprite_definition.json)로 임시 폴더에 펼치고,
tools/qa/ 의 검사기(sprite_real_qa.py · joint_qa.py · sound_qa.py)를 돌려 그 문제를 QA 보고서 항목으로 옮긴다.
검사기는 게임 판(demo_api/assets)에도 같은 것을 쓴다 (tools/qa/run_all.py).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .util import Paths

TOOLS = Path(__file__).resolve().parents[1] / "tools" / "qa"


def stage(paths: Paths) -> Path | None:
    """design_out을 검사기용 에셋 폴더로 (파일 사본 + sprite_definition.json). design_out이 없으면 None"""
    man_path = paths.design_out / "design_manifest.json"
    if not man_path.exists():
        return None
    man = json.loads(man_path.read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp(prefix="stairs_designer_qa_"))
    for sec in ("sprites", "images"):
        for m in man.get(sec, {}).values():
            if (paths.design_out / m["file"]).exists():
                shutil.copy(paths.design_out / m["file"], tmp / m["file"])
    sounds = {}
    for sid, m in man.get("sounds", {}).items():
        f = m.get("file") or (m.get("files") or {}).get("ogg")
        if f and (paths.design_out / f).exists():
            shutil.copy(paths.design_out / f, tmp / Path(f).name)
            sounds[sid] = {"loop": bool(m.get("loop")), "file": Path(f).name}
    d = {"pixel_scale": man.get("pixel_scale", 2), "sprites": man.get("sprites", {}), "images": man.get("images", {}), "sounds": sounds}
    (tmp / "sprite_definition.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    game = paths.dev_out / "game.js"
    if game.exists():
        shutil.copy(game, tmp.parent / f"{tmp.name}_game.js")
    return tmp


def run_tool(script: str, assets: Path, *extra: str) -> tuple[int, list[str], list[str]]:
    """검사기를 돌려 (문제 수, 문제 줄들, 요약 줄들)"""
    p = subprocess.run([sys.executable, str(TOOLS / script), str(assets), *extra], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    text = p.stdout + p.stderr
    m = re.search(r"문제 (\d+)개", text)
    n = int(m.group(1)) if m else (1 if p.returncode else 0)
    head, _, tail = text.partition(f"문제 {n}개") if m else (text, "", "")
    issues = [ln.strip() for ln in tail.splitlines() if ln.strip() and ln.strip() != "없음"]
    if not m and p.returncode:
        issues = [ln for ln in text.splitlines()[-5:] if ln.strip()]
    return n, issues, [ln for ln in head.splitlines() if ln.strip()]


def to_report(rep, tag: str, n: int, issues: list[str], summary: list[str], sev_rules: list[tuple[str, str]], fix: str) -> None:
    """검사기 결과를 QAReport에: 문제마다 하나씩 (대상 이름 앞에 [스프라이트] 같은 표시 → Designer가 하위 에이전트에게 나눠 준다)"""
    rep.metrics["검사기"] = " / ".join(summary)
    rep.check(f"{tag} 검사기", n == 0, f"문제 {n}개", "mid", tag, fix)
    for ln in dict.fromkeys(issues):   # 같은 문장(예: 두 손 모두 팔 길이를 넘음)은 한 번만
        asset, _, problem = ln.partition(": ")
        sev = next((s for pat, s in sev_rules if re.search(pat, ln)), "mid")
        rep.issues.append({"source": "규칙", "asset": f"{tag} {asset}", "severity": sev, "problem": problem or ln, "fix": fix})
