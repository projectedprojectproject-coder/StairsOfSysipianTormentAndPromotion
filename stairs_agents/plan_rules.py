"""Planner의 규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다.

계획의 일(task)마다 `touches`(건드리는 영역)를 적는다. 영역은 AREAS 중에서만.
- FROZEN 영역(gameplay_mechanics · character_design · storyboard)을 건드리는 일은 계획에 넣지 않는다 (거절, 이유를 남김)
- 영역을 다르게 적어도, 일의 제목·내용에 '바꾸는 말'과 '얼린 대상'이 함께 있으면 거절한다
  (예: "패링 판정 시간을 늘린다", "주인공 머리 모양을 바꾼다", "엔딩 컷신 순서를 바꾼다")
- 기획서(docs/GDD.md)·mechanics.json·CUTSCENES 대본·캐릭터 설정을 '그대로 따르는' 일은 괜찮다 (예: 기획서대로 그림 품질을 고친다)
"""
from __future__ import annotations

import re

FROZEN = {
    "gameplay_mechanics": "게임플레이 메카닉 — 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙 (기획서 04, mechanics.json, game.js CONFIG)",
    "character_design": "캐릭터 디자인 — 사람의 생김새·체형(PR #5 디자인 참고 비율, 약 3.5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03 캐릭터 디자인)",
    "storyboard": "스토리보드 — 이야기의 큰 줄기(기승전결: 입사 → 구조조정 통보 → 간부 승급 → 명단 → CEO → 다시 1층)와 결과 화면 판정 문구 (기획서 02 스토리)",
}
# 금기 (Taboos): 얼린 영역마다 '하면 안 되는 것'을 구체적으로. Figma · docs/PLAN.md · 에이전트 요청에 계획과 늘 함께 붙는다
# (기획서 docs/GDD.md 02 · 03 · 04, game.js CONFIG · CUTSCENES 그대로)
TABOOS = {
    "gameplay_mechanics": [
        "조작을 바꾸지 않는다: ←/→ 계단 오르기, Q/E 왼쪽·오른쪽 패링, 이동과 패링 동시 입력",
        "기획서 04 수치를 바꾸지 않는다: 하트 3 · 남은 일수 최대 30일(1일 ≈ 0.33초) · 계단 1칸 +1일 · 패링 성공 +1.5일 · 패링 판정 0.20초 · 공격 예고 1.0초",
        "위협 4종과 나오는 층을 바꾸지 않는다: 서류 1층~ · 경쟁 사원 21층~(1번 막으면 퇴장) · 결재판 41층~(좌우 동시) · 전화기 61층~ — 새 위협·장애물을 더하거나 빼지 않는다",
        "레벨 진행을 바꾸지 않는다: 승급 20 · 40 · 60 · 100층, 60층 노말 엔딩, 100층 CEO 엔딩 뒤 1층부터 순환",
        "승급 층은 오르는 순간 하트 1 회복 · 직급 상승뿐이다 — 승급 심사 · 쉬어 가는 층 · 공격 없는 층 · 시험 같은 장치를 넣지 않는다 (요청하지 않은 기능)",
        "점수 · 콤보 배수 · 게임 오버 조건(남은 일수 0 또는 하트 0 = 구조조정) · 모드(보통 · 무한 · 연습) 규칙을 바꾸지 않는다",
    ],
    "character_design": [
        "사람은 모두 PR #5 디자인 참고 시트(data/design_reference/characters)의 비율 — 주인공 · 경쟁 사원 약 3.5등신, 단순한 픽셀 실루엣 (사람이 정함 2026-12-02, 이전 4~5등신) — 체형 비율을 바꾸지 않는다",
        "사람은 모두 민얼굴(불특정 다수): 눈 · 코 · 입 · 귀를 그리지 않는다, 표정 대신 자세로 마음을 보인다",
        "직급은 정장 색과 사원증으로만 구분한다 — 직급별 정장 색 · 사원증 · 머리 모양 · 옷차림을 바꾸지 않는다",
        "주인공 · 경쟁 사원 · 행인은 같은 몸(주인공의 몸 · 머리 · 머리 모양)이고 정장 색으로만 다르다 — 경쟁 사원 빨간 정장 #A13D3D, 행인 회색 정장 (디자인 통일, 2026-12-02)",
        "주인공 · 경쟁 사원 · 직원 · 행인의 생김새를 새로 정하지 않는다 (같은 디자인 안에서 깨진 프레임만 고친다)",
    ],
    "storyboard": [
        "이야기(기승전결)를 바꾸지 않는다: 입사 → 구조조정 1개월 통보 → 60층 간부 승급(노말 엔딩) → 명단에 남아 있음을 앎 → 100층 CEO → 체제는 그대로, 1층부터 다시",
        "컷신(intro · runstart · ending)은 다시 만들 수 있지만 이야기의 큰 줄기는 그대로 둔다 — 컷신이 다른 이야기를 하게 만들지 않는다",
        "긴 컷신 · 튜토리얼을 넣지 않는다 (기획서 00 '하지 않을 것')",
        "결과 화면의 판정 문구(구조조정 대상 · 승급 · 노말 엔딩 · CEO 취임)를 바꾸지 않는다",
    ],
}
ALLOWED = [
    "같은 디자인 안에서 깨진 프레임 · 잘림 · 이음매 · 해상도를 고친다 (컷신 픽셀 늘리기 포함)",
    "컷신(intro · runstart · ending)을 다시 만든다: 그림을 게임 아트 그림체(16비트 픽셀 · 03 팔레트 · 이목구비 없는 민얼굴 사람)로, 장면 구성 · 순서 · 길이 · 자막 · 카메라 · 소리 신호도 바꿀 수 있다 — 이야기의 큰 줄기만 그대로",
    "사람 그림을 민얼굴 규칙대로 고친다 (이목구비를 없앤다)",
    "기획서와 다르게 동작하는 버그를 기획서대로 고친다",
    "소리의 역할은 그대로 두고 크기 · 구별 · 찢어짐을 고친다",
    "QA 검사기 · 시험 · 문서 · 빌드 · 도구를 고친다",
]


def taboo_lines() -> list[str]:
    """금기를 한 줄씩 (영역 이름을 앞에)"""
    names = {"gameplay_mechanics": "게임플레이 메카닉", "character_design": "캐릭터 디자인", "storyboard": "스토리보드"}
    return [f"[{names[a]}] {t}" for a, ts in TABOOS.items() for t in ts]


AGENTS = ["mechanics", "designer_sprite", "designer_animation", "designer_sound", "developer", "publisher", "qa"]
AREAS = {
    "art_quality": "그림 품질 (기존 디자인 안에서: 깨진 프레임·잘림·색·해상도)",
    "animation_quality": "애니메이션 품질 (기존 동작 안에서: 관절·이음매·프레임 튐)",
    "sound_quality": "소리 품질 (들리는 크기·찢어짐·구별 — 소리의 역할은 그대로)",
    "bugfix": "버그 고침 (기획서와 다르게 동작하는 것을 기획서대로)",
    "performance": "성능",
    "ui_polish": "화면 다듬기 (배치·글자 — 화면 구성은 기획서 05 그대로)",
    "cutscene": "컷신 (그림·장면 구성·순서·길이·자막·카메라를 다시 만들 수 있음 — 이야기의 큰 줄기는 그대로)",
    "qa": "QA 검사기·시험",
    "docs": "문서",
    "build": "빌드·배포 (웹 판·Unity 판)",
    "tooling": "도구·파이프라인 (에이전트·n8n·PixelLab 연결)",
}
AREAS.update({k: v for k, v in FROZEN.items()})

# 바꾸는 말 (한국어 활용형까지: 바꾼다·바꿀·늘린·줄인 …). '수정·고침'은 기획서대로 되돌리는 버그 고침에도 쓰여서 넣지 않는다
CHANGE = (r"(바꾸|바꿔|바꾼|바꿀|바꿈|바뀌|바뀐|변경|(?<!구조)조정|늘리|늘려|늘린|늘릴|늘림|줄이|줄여|줄인|줄일|줄임|키우|키워|키운|키움|추가|더하|더한|없애|없앤|없앨|없앰|삭제|빼고|뺀다|뺄|"
          r"새로 (만들|만든|정하|정한|짜|짠|쓰|쓴)|다시 (정하|정한|짜|짠|쓰|쓴)|교체|re-?balance|tweak|change|modify|alter|replace|redesign|rewrite|add |remove )")
SUBJECT = {
    "gameplay_mechanics": r"(메카닉|게임 ?규칙|판정|수치|난이도|밸런스|남은 일수|D-day|하트|점수|콤보|배수|속도|타이밍|패링 시간|막기 시간|위협|장애물 ?(종류|순서|층|개수)|나오는 층|레벨 진행|층 구성|승급 ?(조건|층)|모드 규칙|CONFIG|mechanics\.json|조작|입력 키)",
    "character_design": r"(캐릭터 ?(디자인|외형|생김새)|외형|생김새|체형|등신|얼굴|이목구비|민얼굴|표정|(?<![가-힣])(눈|코|입|귀|눈썹)(?=[과와을를이가·,\s]|$)|머리 ?(모양|색|스타일)|헤어|정장 ?색|직급 ?색|옷차림|의상|복장)",
    "storyboard": r"(스토리보드|스토리|줄거리|이야기|기승전결|결말)",
}
# 절(clause) 나누기: 문장 부호와 이음말(…고 · …며 · …지만 · …면서) 뒤에서 자른다. 바꾸는 말과 얼린 대상이 같은 절에 있을 때만 본다
CLAUSE = r"(?<!\d)\.|\.(?!\d)|[,;:\n()]+|(?:고|며|지만|면서)\s+"   # 0.3초 같은 숫자의 점에서는 자르지 않는다
# 그대로 두는 절 ("순서는 바꾸지 않는다" · "그대로 둔다" · "유지한다")은 바꾸는 일이 아니다
KEEP = r"(지\s*않|지\s*말|그대로|유지|건드리지|손대지)"
# 민얼굴 규칙을 따르는 절 (이목구비를 없앤다 · 민얼굴로 그린다)은 캐릭터 디자인을 바꾸는 일이 아니다. '민얼굴을 없앤다'는 해당하지 않는다
FACELESS = r"((이목구비|눈\s*·?\s*코|(?<!민)얼굴\s*(요소|픽셀|부위))[^.]{0,20}(없애|없앤|없앨|지우|지운|빼|없이|없는)|민얼굴\s*(로|으로|대로|규칙|화))"


# 요청하지 않은 승급 심사 장치 (바꾸는 말이 없어도 거절한다 — '넣지 않는다'처럼 그대로 두는 절은 괜찮다)
NO_REVIEW = r"(승급\s*심사|심사\s*층|쉬어\s*가는\s*(층|지점)|휴식\s*층|공격\s*없는\s*층|review\s*floor)"


def _clauses(text: str) -> list[str]:
    return [c.strip() for c in re.split(CLAUSE, text) if c and c.strip()]


def check_task(task: dict) -> list[str]:
    """일 하나가 규칙을 어기면 이유 목록 (없으면 빈 목록)"""
    why = []
    if task.get("agent") not in AGENTS:
        why.append(f"알 수 없는 에이전트 '{task.get('agent')}' ({', '.join(AGENTS)} 중에서)")
    touches = task.get("touches") or []
    for t in touches:
        if t in FROZEN:
            why.append(f"얼린 영역 '{t}'을 건드림 — {FROZEN[t]}")
        elif t not in AREAS:
            why.append(f"알 수 없는 영역 '{t}' (AREAS 중에서 적는다)")
    if not touches:
        why.append("touches(건드리는 영역)가 없음")
    text = " . ".join(str(task.get(k, "")) for k in ("title", "detail", "done_when"))
    hit = {}
    for c in _clauses(text):
        if re.search(KEEP, c):
            continue
        m = re.search(NO_REVIEW, c, re.I)
        if m and "no_review" not in hit:
            hit["no_review"] = m.group(0)
        if not re.search(CHANGE, c, re.I):
            continue
        for area, pat in SUBJECT.items():
            m = re.search(pat, c, re.I)
            if not m or area in hit:
                continue
            if area == "character_design" and re.search(FACELESS, c):
                continue
            hit[area] = m.group(0)
    for area, word in hit.items():
        if area == "no_review":
            why.append(f"'{word}' — 요청하지 않은 승급 심사 장치는 넣지 않는다 (승급 층은 하트 1 회복 · 직급 상승뿐)")
        else:
            why.append(f"'{word}'을(를) 바꾸는 일 — {FROZEN[area]}는 바꿀 수 없다")
    return why


def enforce(plan: dict) -> dict:
    """규칙을 어기는 일은 tasks에서 빼서 rejected로 (이유와 함께). 다른 일이 그 일에 기대면 그 기대도 뺀다"""
    ok, rejected = [], list(plan.get("rejected", []))
    for t in plan.get("tasks", []):
        why = check_task(t)
        (rejected.append({**t, "why": why}) if why else ok.append(t))
    gone = {t.get("id") for t in rejected}
    for t in ok:
        t["depends_on"] = [d for d in t.get("depends_on", []) if d not in gone]
    return {**plan, "tasks": ok, "rejected": rejected, "rules": {"frozen": FROZEN, "areas": {k: v for k, v in AREAS.items() if k not in FROZEN}}}
