"""n8n 맵 폴더를 만든다: 워크플로 JSON · README(영어 · 한국어 · 중국어) · 에이전트 맵 PNG · 오프라인 페이지(n8n_map.html).

  python tools/n8n/export_map.py                                   # share/n8n + share/n8n.zip
  python tools/n8n/export_map.py --out "<Unity 판>/PlayNow_Windows/N8N map"   # 실행 파일 옆에

- JSON은 tools/n8n/stairs_design_loop.json (build_workflow.py가 만든 것) 그대로.
- README는 share/n8n/README*.md 가 원본이다.
- n8n_map.html은 공유 페이지(share/page/index.html)에 JSON을 안에 넣고 문서 머리를 붙인 것 — 인터넷 없이 파일로 열린다
  (글꼴만 인터넷에서, 없으면 시스템 글꼴).
"""
from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARE = ROOT / "share" / "n8n"
MAP_VERSION = "v10"
MAP_SRC = ROOT / "agent_map" / f"승급의계단_에이전트맵_{MAP_VERSION}.png"
MAP_NAME = f"agent_map_{MAP_VERSION}.png"   # 페이지가 부르는 이름 (어느 컴퓨터에서나 깨지지 않게 영문)
READMES = ("README.md", "README.ko.md", "README.zh.md")


def offline_page() -> str:
    page = (ROOT / "share" / "page" / "index.html").read_text(encoding="utf-8")
    wf = (ROOT / "tools" / "n8n" / "stairs_design_loop.json").read_text(encoding="utf-8").replace("</", "<\\/")
    head = ('<!doctype html>\n<html lang="ko">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n</head>\n<body>\n')
    return (head + page + f'\n<script type="application/json" id="wf">{wf}</script>\n</body>\n</html>\n').replace(
        "<script>\nconst T = {", '<script type="module">\nconst T = {', 1)   # module: JSON 블록이 읽힌 뒤에 돈다


def export(out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    files = {"stairs_design_loop.json": ROOT / "tools" / "n8n" / "stairs_design_loop.json", MAP_NAME: MAP_SRC}
    files |= {r: SHARE / r for r in READMES}
    written = []
    for name, src in files.items():
        dst = out / name
        if src.resolve() != dst.resolve():
            shutil.copyfile(src, dst)
        written.append(dst)
    (out / "n8n_map.html").write_text(offline_page(), encoding="utf-8")
    written.append(out / "n8n_map.html")
    return written


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(SHARE), help="만들 폴더 (기본 share/n8n)")
    ap.add_argument("--zip", help="zip도 만든다 (기본: --out이 share/n8n이면 share/n8n.zip)")
    a = ap.parse_args()
    out = Path(a.out)
    files = export(out)
    for f in files:
        print("saved", f)
    z = Path(a.zip) if a.zip else (SHARE.with_suffix(".zip") if out.resolve() == SHARE.resolve() else None)
    if z:
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in files:
                zf.write(f, f"{out.name}/{f.name}")
        print("saved", z)
    return 0


if __name__ == "__main__":
    sys.exit(main())
