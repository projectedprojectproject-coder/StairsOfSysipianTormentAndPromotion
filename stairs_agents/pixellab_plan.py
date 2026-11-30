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
          "two legs, 4-5 heads tall, body language only")

CHARACTERS = {"player", "rival", "commuter"}
SIZES = {"player": (32, 48), "rival": (32, 48), "commuter": (20, 40), "projectiles": (24, 24), "sticky": (24, 24),
         "warning": (16, 24), "stairs": (88, 24), "hud_icons": (24, 24), "props": (32, 48)}
WHO = {"player": "young Korean office worker (the hero), slim, short black hair",
       "rival": "rival Korean office worker, slightly taller, slicked hair, aggressive stance",
       "commuter": "tired Korean office commuter walking with head bowed, holding a briefcase"}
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
            sounds[sid] = {"kind": "sfx", "prompt": (f"short, punchy retro game sound effect, clearly audible on small speakers (strong mid and high frequencies): {d}"),
                           "seconds": SOUND_SECONDS.get(sid, 1.0 if "cue" in sid else 0.6), "loop": False}
    return {"sheets": sheets, "images": images, "sounds": sounds}


TAG_PART = {"[스프라이트]": "sprite", "[애니메이션]": "animation", "[사운드]": "sound"}


def apply_feedback(plan: dict, feedback: str | None) -> tuple[dict, list[str]]:
    """고칠 점 줄을 해당 에셋 설명 끝에 붙인다. 돌려줌: (새 설계표, 붙인 곳 목록)"""
    plan = copy.deepcopy(plan); applied = []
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
                    sh["animations"][a][key] = (sh["animations"][a].get(key) or a) + ". " + fix
                    applied.append(f"{aid}.{a}")
            else:
                sh["description"] += ". " + fix; applied.append(aid)
            hit = True
        for iid, im in plan["images"].items():
            if iid in words and part != "sound":
                im["description"] += ". " + fix; applied.append(iid); hit = True
        for sid, so in plan["sounds"].items():
            if sid in words and part in (None, "sound"):
                k = "style" if so["kind"] == "music" else "prompt"
                so[k] += ". " + fix; applied.append(sid); hit = True
        if not hit and part is None and text_clean:
            plan.setdefault("notes", []).append(text_clean)
    return plan, applied
