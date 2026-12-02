"""PixelLab으로 다시 만들 때의 설계표 (Designer › Sprite · Animation · Sounds가 함께 쓴다).

설계표(plan)는 ASSET_LIST의 에셋마다 PixelLab에 보낼 설명·크기·프레임 수·빠르기를 적은 것이다.
 - Claude를 쓸 수 있으면 Designer가 prompts/designer_pixellab.md로 Claude에게 설계표를 쓰게 한다 (기본 설계표를 고쳐 쓴다).
 - 재생 모드처럼 Claude 응답이 없으면 기본 설계표(default_plan)를 쓴다: ASSET_LIST의 설명 + 03 디자인 컨셉 + 지난 시트의 프레임 크기.
 - 고칠 점(QA와 사람 검토, "[스프라이트] player: ..." 꼴)은 apply_feedback이 해당 에셋의 설명 끝에 "Fix:"로 붙인다.
   설명이 바뀌면 PixelLab 저장 이름(해시)이 바뀌어 그 에셋만 다시 만든다.
"""
from __future__ import annotations

import copy
import re

STYLE = ("16-bit side-view pixel art for a Korean office action game, dark corporate office mood, muted cold palette "
         "(slate grey #5A5F66, olive #8A9A5B, red accent #A13D3D, near-black #1E1F22, off-white #E8E6DF), single color dark outline")
PERSON = ("faceless: completely blank smooth skin face with NO eyes, NO eyebrows, NO nose, NO mouth and NO ears (everyone is an anonymous office worker), "
          "realistic human anatomy: exactly one head on a neck centred over the shoulders, two arms with two hands from the shoulders, "
          "two legs, about 3.5 heads tall exactly like the reference character sheets, body language only")

CHARACTERS = {"player", "rival", "commuter"}
SIZES = {"player": (32, 48), "rival": (32, 48), "commuter": (20, 40), "projectiles": (24, 24), "sticky": (24, 24),
         "warning": (16, 24), "stairs": (88, 24), "hud_icons": (24, 24), "props": (32, 48)}
WHO = {"player": "young Korean office worker (the hero), slim, short black hair",
       "rival": "rival office worker: the same character as the hero (same body, head and hair), only the suit is red #A13D3D, aggressive stance",
       "commuter": "office commuter: the same character as the hero (same body, head and hair), only the suit is slate grey, walking holding a briefcase"}
# 같은 몸 (디자인 통일, 사람이 정함 2026-12-02): 경쟁 사원 · 행인은 주인공의 PixelLab 캐릭터(사원)를 그대로 움직이고 정장 색만 바꾼다
SAME_BODY = {"rival": ("player", "사원", (161, 61, 61)), "commuter": ("player", "사원", (90, 95, 102))}
# 파생 그림: (시트, 동작) → 같은 시트의 이 동작 그림을 시작 그림으로 (예: 터져 열린 서류가방은 닫힌 서류가방에서)
DERIVE = {("projectiles", "suitcase_open"): "suitcase"}
RANKS = {"사원": "navy suit, white ID badge", "대리": "dark green suit, green ID badge", "과장": "charcoal suit, blue ID badge",
         "간부": "black suit with red tie, gold ID badge", "CEO": "dark burgundy three-piece suit, gold ID badge"}
# 동작: (PixelLab에 보낼 움직임, 시트에 넣을 프레임 수, fps, 고를 프레임 all|last)
ACTIONS = {"idle": ("standing still, breathing slowly", 4, 3, "all"), "step": ("stepping up onto the next stair, knee bending forward", 4, 10, "all"),
           "parry_left": ("blocking with a briefcase held out to the left", 4, 1, "last"),
           "parry_right": None,   # parry_left의 좌우 뒤집기
           "hit": ("flinching backwards after being hit", 4, 1, "last"), "box_exit": ("walking away carrying a cardboard box, head down", 4, 4, "all"),
           "proud": ("standing proudly, chest out, fist raised", 4, 1, "last"),
           "walk": ("walking at a steady pace", 4, 8, "all"), "attack": ("shoving forward with both arms", 4, 6, "all"), "leave": None}
MIRROR = {"parry_right": "parry_left", "leave": "walk"}
OBJ_ANIM = {"blink": ("blinking on and off", 2, 6), "fly": ("fluttering while flying", 2, 8)}
SOUND_SECONDS = {"sfx_gameover": 2.0, "sfx_promote": 1.6, "sfx_warning": 0.8}


def default_plan(contract: dict) -> dict:
    desc = contract.get("desc", {})
    sheets = {}
    for aid, c in contract["sheets"].items():
        fw, fh = SIZES.get(aid, (32, 32))
        if aid in CHARACTERS:
            variants = {v: RANKS.get(v, v) for v in c["variants"]} if aid == "player" else {v: "" for v in c["variants"]}
            anims = {}
            for an in c["animations"]:
                if an in MIRROR:
                    anims[an] = {"mirror": MIRROR[an]}; continue
                act, n, fps, pick = ACTIONS.get(an) or (an.replace("_", " "), 4, 6, "all")
                anims[an] = {"action": act, "frames": n if pick == "all" else 1, "gen_frames": n, "fps": fps, "pick": pick}
            sheets[aid] = {"kind": "character", "frame_w": fw, "frame_h": fh,
                           "description": f"{WHO.get(aid, aid)}. {desc.get(aid, '')}. {PERSON}. {STYLE}", "variants": variants, "animations": anims}
        else:
            anims = {}
            for an in c["animations"]:
                act, n, fps = OBJ_ANIM.get(an, (None, 1, 1))
                anims[an] = {"description": f"{an.replace('_', ' ')}: {desc.get(aid, '')}", "frames": n, "fps": fps, "action": act}
            variants = {v: ("" if v == "default" else v) for v in c["variants"]}
            sheets[aid] = {"kind": "object", "frame_w": fw, "frame_h": fh, "description": STYLE, "variants": variants, "animations": anims}
    images = {iid: {"description": f"{desc.get(iid, iid)}. {STYLE}" + ("" if iid == "logo" else ". full scene background, no characters"),
                    "w": 320 if iid != "logo" else 160, "h": 180 if iid != "logo" else 48, "scale": 2, "no_background": iid == "logo"}
              for iid in contract["images"]}
    sounds = {}
    for sid, loop in contract["sounds"].items():
        d = desc.get(sid, sid)
        if sid.startswith("bgm"):
            m = re.search(r"(\d+)\s*bpm", d)
            sounds[sid] = {"kind": "music", "style": f"Monotone 8-bit chiptune office loop, square-wave melody, steady bass, noise drums, seamless loop. {d}",
                           "length_s": 30, "bpm": int(m.group(1)) if m else None, "loop": True}
        elif loop:
            sounds[sid] = {"kind": "sfx", "prompt": f"office ambience loop: {d}", "seconds": 10.0, "loop": True}
        else:
            sounds[sid] = {"kind": "sfx", "prompt": (f"short, punchy retro game sound effect in a warm low-mid register, not shrill or high-pitched, clear attack so it is audible on small speakers: {d}"),
                           "seconds": SOUND_SECONDS.get(sid, 1.0 if "cue" in sid else 0.6), "loop": False}
    return {"sheets": sheets, "images": images, "sounds": sounds}


TAG_PART = {"[스프라이트]": "sprite", "[애니메이션]": "animation", "[사운드]": "sound"}
MAX_DESC = 1900   # PixelLab 설명은 2000자까지 (넘으면 422). 고칠 점은 이 길이 안에서만 붙인다


def _same_fix(fix: str) -> str:
    """같은 고칠 점인지 볼 열쇠: 칸 번호·숫자만 다른 줄(예: 'player 행0 칸1: 머리를 찾지 못함 (45px)')은 하나로 본다"""
    return re.sub(r"\d+(\.\d+)?", "#", fix)


def _append(obj: dict, key: str, fix: str, seen: dict) -> bool:
    """obj[key] 끝에 고칠 점을 붙인다. 같은 고칠 점이 이미 있거나 MAX_DESC를 넘기면 붙이지 않는다 (먼저 온 줄 = 사람의 줄이 남는다)"""
    tag = _same_fix(fix); got = seen.setdefault(id(obj), set())
    cur = obj.get(key) or ""
    if tag in got or len(cur) + 2 + len(fix) > MAX_DESC:
        return False
    obj[key] = cur + ". " + fix; got.add(tag)
    return True


def apply_feedback(plan: dict, feedback: str | None) -> tuple[dict, list[str]]:
    """고칠 점 줄을 해당 에셋 설명 끝에 붙인다. 돌려줌: (새 설계표, 붙인 곳 목록)"""
    plan = copy.deepcopy(plan); applied = []; seen: dict = {}
    for line in (feedback or "").splitlines():
        if not line.lstrip().startswith("-"):
            continue
        text = re.sub(r"^\s*-\s*(\[[a-z]+\]\s*)?", "", line).strip()
        part = next((p for t, p in TAG_PART.items() if t in text), None)
        text_clean = text
        for t in TAG_PART: text_clean = text_clean.replace(t, "").strip()
        fix = "Fix: " + text_clean[:300]
        words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text_clean))
        hit = False
        for aid, sh in plan["sheets"].items():
            if aid not in words or part == "sound":
                continue
            anims = [a for a in sh["animations"] if a in words]
            if part == "animation" and anims:
                for a in anims:
                    if "mirror" in sh["animations"][a]: a = sh["animations"][a]["mirror"]
                    key = "action" if sh["animations"][a].get("action") else "description"
                    sh["animations"][a].setdefault(key, a)
                    if _append(sh["animations"][a], key, fix, seen): applied.append(f"{aid}.{a}")
            else:
                if _append(sh, "description", fix, seen): applied.append(aid)
            hit = True
        for iid, im in plan["images"].items():
            if iid in words and part != "sound":
                if _append(im, "description", fix, seen): applied.append(iid)
                hit = True
        for sid, so in plan["sounds"].items():
            if sid in words and part in (None, "sound"):
                k = "style" if so["kind"] == "music" else "prompt"
                if _append(so, k, fix, seen): applied.append(sid)
                hit = True
        if not hit and part is None and text_clean:
            plan.setdefault("notes", []).append(text_clean)
    return plan, applied


HANGUL = re.compile(r"[\u3130-\u318F\uAC00-\uD7A3]+")
_TEXT_KEYS = ("description", "action", "prompt", "style")


def clean_text(text: str) -> str:
    """PixelLab에 보낼 설명에서 고칠 점 원문의 흔적을 지운다: 'Fix:' 꼬리표, [high]·[mid]·[low], 한글(사람·QA의 고칠 점은 한국어다).
    PixelLab이 고칠 점 글자를 그림에 그대로 쓰지 않게, 설명에는 Claude가 영어로 풀어 쓴 그림 설명만 남긴다"""
    text = re.sub(r"\bFix:\s*(\[(?:high|mid|low)\]\s*)?([A-Za-z_][A-Za-z0-9_]*\s*:\s*)?", "", text)
    text = re.sub(r"\[(?:high|mid|low)\]\s*", "", text)
    text = HANGUL.sub(" ", text)
    text = re.sub(r"\(\s*\)|\[\s*\]", " ", text)
    text = re.sub(r"\s*([.,;:])(\s*[.,;:])+", r"\1", text)
    return re.sub(r"\s{2,}", " ", text).strip(" .,;:")


def clean_plan(plan: dict) -> tuple[dict, int]:
    """설계표의 모든 설명을 clean_text로 다듬는다. 돌려줌: (새 설계표, 바뀐 설명 수)"""
    plan = copy.deepcopy(plan); n = 0

    def fix(obj):
        nonlocal n
        for k in _TEXT_KEYS:
            if isinstance(obj.get(k), str):
                new = clean_text(obj[k])
                if new != obj[k]:
                    n += bool(HANGUL.search(obj[k]) or "Fix:" in obj[k])   # 끝 점·띄어쓰기만 다듬은 것은 세지 않는다
                    obj[k] = new
    for sh in plan.get("sheets", {}).values():
        fix(sh)
        for v in (sh.get("variants") or {}).values():
            if isinstance(v, dict): fix(v)
        for a in (sh.get("animations") or {}).values():
            if isinstance(a, dict): fix(a)
    for im in plan.get("images", {}).values(): fix(im)
    for so in plan.get("sounds", {}).values(): fix(so)
    return plan, n


# ---------------------------------------------------------------- 관문 (prompt chaining의 코드 검사 단계)
# 설계표를 PixelLab에 보내기 전에, 설명이 규칙대로 쓰였는지 글로 확인한다 (그림을 보는 것은 Designer QA 몫).
_NEG = re.compile(r"\b(no|not|never|without|avoid|zero|non)\b[^.;,]{0,30}$", re.I)
DEPTH = re.compile(r"\b(isometric|three[- ]quarter|3/4 view|perspective|3d|three[- ]dimensional|depth|volumetric)\b", re.I)
WRITING = re.compile(r"\b(text|writing|written|letters?|words?|caption|label(?:led|ed)?|numbers?)\b", re.I)


def _unnegated(rx: re.Pattern, text: str) -> list[str]:
    """부정(no · without …) 없이 쓰인 낱말만: 'no perspective'는 괜찮고 'isometric view'는 걸린다"""
    return [m.group(0) for m in rx.finditer(text) if not _NEG.search(text[max(0, m.start() - 40):m.start()])]


def gate_plan(plan: dict) -> dict:
    """돌려줌: {"sheet:player": [문제, …], "image:bg_zone1": […], …} — 문제가 없으면 빈 dict"""
    probs: dict = {}

    def check(key, text, *, person=False, flat=True, no_text=True):
        out = []
        if HANGUL.search(text) or re.search(r"\bFix:", text):
            out.append("고칠 점 원문(한글·'Fix:')이 설명에 들어 있음 — 영어 그림 설명으로 풀어 쓴다")
        if len(text) > MAX_DESC:
            out.append(f"설명이 {len(text)}자 — {MAX_DESC}자 안으로 줄인다 (PixelLab 한도 2000자)")
        if person and not (re.search(r"faceless", text, re.I) and re.search(r"no eyes", text, re.I)):
            out.append("사람인데 민얼굴 말(faceless, NO eyes, NO mouth)이 없음")
        if flat and (bad := _unnegated(DEPTH, text)):
            out.append(f"깊이(Z축)를 뜻하는 말이 부정 없이 있음: {sorted(set(w.lower() for w in bad))} — X·Y축만, 납작한 2D")
        if no_text and (bad := _unnegated(WRITING, text)):
            out.append(f"그림에 글자를 넣게 하는 말이 있음: {sorted(set(w.lower() for w in bad))} — 글자 없이 그린다")
        if out:
            got = probs.setdefault(key, [])
            got += [o for o in out if o not in got]

    for aid, sh in plan.get("sheets", {}).items():
        person = sh.get("kind") == "character"
        check(f"sheet:{aid}", sh.get("description", ""), person=person)
        for an, a in (sh.get("animations") or {}).items():
            if isinstance(a, dict):
                for k in ("action", "description"):
                    if isinstance(a.get(k), str):
                        check(f"sheet:{aid}", a[k])
    for iid, im in plan.get("images", {}).items():
        check(f"image:{iid}", im.get("description", ""), no_text=(iid != "logo"), flat=(iid != "logo"))
    for sid, so in plan.get("sounds", {}).items():
        for k in ("prompt", "style"):
            if isinstance(so.get(k), str):
                check(f"sound:{sid}", so[k], flat=False, no_text=False)
    return probs


def plan_part(plan: dict, key: str):
    kind, aid = key.split(":", 1)
    return plan.get({"sheet": "sheets", "image": "images", "sound": "sounds"}[kind], {}).get(aid)


def put_part(plan: dict, key: str, value: dict) -> None:
    kind, aid = key.split(":", 1)
    plan[{"sheet": "sheets", "image": "images", "sound": "sounds"}[kind]][aid] = value
