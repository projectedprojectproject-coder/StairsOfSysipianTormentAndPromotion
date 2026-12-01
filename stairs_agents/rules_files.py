"""금기와 규칙의 백업 파일 — Figma를 못 읽을 때(요금제 한도 등)에도 에이전트가 금기를 읽게.

Planner가 계획을 저장할 때마다 plan_rules.py(원본)로 같은 내용을 세 형식으로 쓴다:
  docs/rules/RULES.txt    사람·에이전트가 바로 읽는 글 (한 줄에 금기 하나: "[영역키] 금기")
  docs/rules/RULES.docx   Word 문서 (금기 표)
  docs/rules/RULES.xlsx   Excel (시트: 금기 · 해도 되는 것 · 영역 · 에이전트)
read_rules(경로)는 어느 형식이든 다시 읽어 {"taboos", "allowed"}로 돌려주고, check_rules()는 세 파일이 원본과 같은지 본다 (Planner QA가 확인).
원본은 언제나 plan_rules.TABOOS다 — 파일이 고쳐져 있으면 따르지 않고 문제로 보고한다.

  python -m stairs_agents rules          # 세 파일 다시 쓰기
  python -m stairs_agents rules --check  # 원본과 같은지만
"""
from __future__ import annotations

import re
from pathlib import Path

from .plan_rules import AGENTS, ALLOWED, AREAS, FROZEN, TABOOS

NAMES = {"gameplay_mechanics": "게임플레이 메카닉", "character_design": "캐릭터 디자인", "storyboard": "스토리보드"}
FILES = ("RULES.txt", "RULES.docx", "RULES.xlsx")
TITLE = "승급의 계단 — 금기와 규칙 (Planner 백업)"
INTRO = [
    "이 파일은 stairs_agents/plan_rules.py(원본)에서 Planner가 만든 백업이다. Figma '에이전트 계획' 페이지를 읽지 못할 때 이 파일을 읽는다.",
    "모든 에이전트(Planner, Planner QA, Mechanics, Designer › Sprite · Animation · Sounds, Developer, Publisher, QA)는 일하기 전에 금기를 읽고 따른다.",
    "금기를 바꾸는 일은 계획에 넣지 않는다. 사람 검토의 고칠 점도 금기를 넘지 못한다. 이 파일을 고쳐도 원본이 이긴다 (Planner QA가 다르면 문제로 보고).",
]
CHECKS = [
    "일마다 touches(건드리는 영역)를 적는다. 얼린 영역(gameplay_mechanics · character_design · storyboard)을 적으면 그 일은 거절한다.",
    "영역을 다르게 적어도, 제목·내용에 '바꾸는 말'(바꾼다 · 늘린다 · 줄인다 · 추가 · 삭제 …)과 '얼린 대상'(판정 · 하트 · 위협 · 머리 모양 · 정장 색 · 컷신 순서 · 자막 …)이 함께 있으면 거절한다.",
    "Figma나 파일에서 읽은 계획에도 원본 금기를 다시 붙이고 다시 검사한다 (planner.from_figma).",
]


def rules_dir(paths) -> Path:
    """기본 출력 폴더면 저장소의 docs/rules, 아니면(시험 등) 출력 폴더 안 plan/rules"""
    default = Path(paths.out).resolve() == (Path(paths.root) / "output").resolve()
    return (Path(paths.docs) / "rules") if default else (Path(paths.out) / "plan" / "rules")


def _txt() -> str:
    out = [TITLE, "=" * 40, ""] + INTRO + ["", "## 금기 — 바꿀 수 없는 것", ""]
    for a, ts in TABOOS.items():
        out += [f"### {NAMES[a]} ({a}) — {FROZEN[a].split(' — ', 1)[1]}"] + [f"[{a}] {t}" for t in ts] + [""]
    out += ["## 해도 되는 것 (기획서를 그대로 따르는 일)", ""] + [f"[allowed] {t}" for t in ALLOWED]
    out += ["", "## 검사 방법 (plan_rules.py)", ""] + [f"- {t}" for t in CHECKS]
    out += ["", "## 영역 (touches에 쓰는 이름)", ""] + [f"- {k}: {v}" + ("  ← 얼린 영역 (쓰면 거절)" if k in FROZEN else "") for k, v in AREAS.items()]
    out += ["", "## 에이전트 (agent에 쓰는 이름)", "", ", ".join(AGENTS), ""]
    return "\n".join(out)


def _docx(path: Path):
    from docx import Document
    from docx.shared import Pt, RGBColor
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Malgun Gothic"; st.font.size = Pt(10)
    st.element.rPr.rFonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", "Malgun Gothic")
    d.add_heading(TITLE, 0)
    for t in INTRO:
        d.add_paragraph(t)
    d.add_heading("금기 — 바꿀 수 없는 것", 1)
    tb = d.add_table(rows=1, cols=3); tb.style = "Table Grid"
    for c, h in zip(tb.rows[0].cells, ("영역 키", "영역", "금기")):
        c.text = h; c.paragraphs[0].runs[0].bold = True
    for a, ts in TABOOS.items():
        for t in ts:
            r = tb.add_row().cells; r[0].text = a; r[1].text = NAMES[a]; r[2].text = t
    d.add_heading("해도 되는 것", 1)
    for t in ALLOWED:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("검사 방법", 1)
    for t in CHECKS:
        d.add_paragraph(t, style="List Bullet")
    d.add_heading("영역 (touches)", 1)
    for k, v in AREAS.items():
        p = d.add_paragraph(f"{k}: {v}", style="List Bullet")
        if k in FROZEN:
            p.runs[0].font.color.rgb = RGBColor(0xA1, 0x3D, 0x3D)
    d.add_heading("에이전트", 1)
    d.add_paragraph(", ".join(AGENTS))
    d.core_properties.title = TITLE
    d.save(path)


def _xlsx(path: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active; ws.title = "금기"
    ws.append(["영역 키", "영역", "금기"])
    for a, ts in TABOOS.items():
        for t in ts:
            ws.append([a, NAMES[a], t])
    ws2 = wb.create_sheet("해도 되는 것"); ws2.append(["해도 되는 것"]); [ws2.append([t]) for t in ALLOWED]
    ws3 = wb.create_sheet("영역"); ws3.append(["영역 키", "설명", "얼림"])
    for k, v in AREAS.items():
        ws3.append([k, v, "얼림 (쓰면 거절)" if k in FROZEN else ""])
    ws4 = wb.create_sheet("에이전트"); ws4.append(["에이전트"]); [ws4.append([a]) for a in AGENTS]
    ws5 = wb.create_sheet("읽는 법"); [ws5.append([t]) for t in [TITLE] + INTRO + CHECKS]
    for s, widths in ((ws, (22, 18, 120)), (ws2, (110,)), (ws3, (22, 90, 18)), (ws4, (24,)), (ws5, (140,))):
        for i, w in enumerate(widths):
            s.column_dimensions[chr(65 + i)].width = w
        for c in s[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="A13D3D" if s is ws else "5A5F66")
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.save(path)


def write_rules(paths) -> list[Path]:
    d = rules_dir(paths); d.mkdir(parents=True, exist_ok=True)
    (d / "RULES.txt").write_text(_txt(), encoding="utf-8")
    out = [d / "RULES.txt"]
    for name, fn in (("RULES.docx", _docx), ("RULES.xlsx", _xlsx)):
        try:
            f = d / name
            if f.exists():   # 내용이 원본과 같으면 다시 쓰지 않는다 (docx · xlsx는 쓸 때마다 시각이 바뀌어 git에 차이가 생김)
                try:
                    got = read_rules(f)
                    if got["taboos"] == TABOOS and got["allowed"] == ALLOWED:
                        out.append(f); continue
                except Exception:
                    pass
            fn(f); out.append(f)
        except ImportError:   # python-docx · openpyxl이 없으면 txt만 (requirements.txt에 있다)
            pass
    return out


def read_rules(path) -> dict:
    """백업 파일 하나 → {"taboos": {영역키: [금기...]}, "allowed": [...]}"""
    path = Path(path); tab, allowed = {a: [] for a in TABOOS}, []
    if path.suffix == ".txt":
        for ln in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\[(\w+)\] (.+)$", ln.strip())
            if m and m.group(1) in tab:
                tab[m.group(1)].append(m.group(2))
            elif m and m.group(1) == "allowed":
                allowed.append(m.group(2))
    elif path.suffix == ".xlsx":
        from openpyxl import load_workbook
        wb = load_workbook(path, read_only=True)
        try:
            for a, _, t in list(wb["금기"].iter_rows(min_row=2, values_only=True)):
                if a in tab and t:
                    tab[a].append(str(t))
            allowed = [str(r[0]) for r in wb["해도 되는 것"].iter_rows(min_row=2, values_only=True) if r[0]]
        finally:
            wb.close()   # 읽기 전용은 파일을 열어 둔다 (Windows에서 지우거나 다시 쓰지 못함)
    elif path.suffix == ".docx":
        from docx import Document
        d = Document(path)
        for row in d.tables[0].rows[1:]:
            a, _, t = (c.text for c in row.cells)
            if a in tab:
                tab[a].append(t)
        ps = d.paragraphs
        i = next(i for i, p in enumerate(ps) if p.style.name.startswith("Heading") and p.text == "해도 되는 것")
        for p in ps[i + 1:]:
            if p.style.name.startswith("Heading"):
                break
            allowed.append(p.text)
    else:
        raise ValueError(f"읽을 수 없는 형식: {path}")
    return {"taboos": tab, "allowed": allowed}


def check_rules(paths) -> list[str]:
    """세 백업 파일이 원본(plan_rules)과 같은지. 다른 점 목록 (빈 목록이면 같음)"""
    d, probs = rules_dir(paths), []
    for name in FILES:
        f = d / name
        if not f.exists():
            probs.append(f"{name} 없음 (python -m stairs_agents rules 로 만든다)"); continue
        try:
            got = read_rules(f)
        except Exception as e:   # 깨진 파일
            probs.append(f"{name} 을 읽지 못함: {e}"); continue
        for a, ts in TABOOS.items():
            if got["taboos"].get(a) != ts:
                probs.append(f"{name} 의 {NAMES[a]} 금기가 원본과 다름 ({len(got['taboos'].get(a) or [])}줄 / 원본 {len(ts)}줄)")
        if got["allowed"] != ALLOWED:
            probs.append(f"{name} 의 '해도 되는 것'이 원본과 다름")
    return probs


def backup_text(paths) -> str:
    """에이전트 요청에 붙일 금기 (백업 파일에서). 파일이 원본과 다르거나 없으면 원본으로"""
    d = rules_dir(paths)
    for name in FILES:
        f = d / name
        if f.exists():
            try:
                got = read_rules(f)
            except Exception:
                continue
            if all(got["taboos"].get(a) == ts for a, ts in TABOOS.items()):
                return f"# 금기와 규칙 (백업 {f.name})\n" + "\n".join(f"- [{NAMES[a]}] {t}" for a, ts in got["taboos"].items() for t in ts)
    return "# 금기와 규칙 (plan_rules.py 원본)\n" + "\n".join(f"- [{NAMES[a]}] {t}" for a, ts in TABOOS.items() for t in ts)
