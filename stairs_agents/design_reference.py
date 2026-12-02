"""PR #5 디자인 참고 시트 (data/design_reference — README 참고)를 Designer와 Designer QA가 쓰게 한다 (사람이 정함 2026-12-02).

사람이 정한 쓰임:
 - 사람(characters): 그대로 따른다 — 색 · 옷 · 실루엣 · 비율. 8방향 띠에서 동쪽(오른쪽을 봄, 3번째 칸)이 게임의 옆모습.
 - 물건 · 소품 · 계단(items · stairs): 그대로 따른다 — data/reference/<시트>_<동작>.png · stairs_<구역>_<동작>.png로 잘라 두었고
   PixelLab 시작 그림(init_image)이 된다. 계단 zone4 · zone5는 이름으로 맞춘다 (참고의 층 범위는 쓰지 않는다).
 - 배경(backgrounds): 분위기 참고만 — 시작 그림으로 쓰지 않는다 (원근이 있는 그림이라 옆모습 게임 배경과 다르다).
Claude(설계표 쓰기 · Designer QA 검토)에게는 이 그림들을 보기 좋게 키우거나 줄인 사본으로 보여 준다.
"""
from __future__ import annotations

from pathlib import Path

DIR = ("data", "design_reference")
RANK_FILE = {"사원": "player_sawon", "대리": "player_daeri", "과장": "player_gwajang", "간부": "player_gandbu", "CEO": "player_CEO"}
EAST = 2   # 8방향 띠: 남 → 남동 → 동 → 동북 → 북 → 북서 → 서 → 남서


def char_east(root: Path, aid: str, variant: str | None = None):
    """사람 참고의 옆모습(동쪽) 한 칸. 없으면 None"""
    from PIL import Image
    name = RANK_FILE.get(variant or "사원", "player_sawon") if aid == "player" else aid
    f = root.joinpath(*DIR, "characters", f"{name}_8dir.png")
    if not f.exists():
        return None
    im = Image.open(f).convert("RGBA"); w = im.width // 8
    return im.crop((EAST * w, 0, (EAST + 1) * w, im.height))


def review_images(root: Path, out: Path) -> list[str]:
    """Claude에게 보여 줄 참고 그림: 사람 띠(4배) · 물건 모음(4배) · 계단 띠(4배) · 배경 축소본(분위기). 돌려줌: 파일 경로 목록"""
    from PIL import Image
    src = root.joinpath(*DIR)
    if not src.exists():
        return []
    out.mkdir(parents=True, exist_ok=True)
    paths = []

    def strip(files, name, z=4, pad=4):
        ims = [Image.open(f).convert("RGBA") for f in files]
        if not ims:
            return
        W = max(i.width for i in ims) * z; H = sum(i.height * z + pad for i in ims)
        c = Image.new("RGBA", (W, H), (60, 62, 68, 255)); y = 0
        for i in ims:
            c.alpha_composite(i.resize((i.width * z, i.height * z), Image.NEAREST), (0, y)); y += i.height * z + pad
        c.save(out / name); paths.append(str(out / name))
    strip(sorted((src / "characters").glob("*.png")), "ref_characters.png")
    items = sorted((src / "items").glob("*.png"))
    if items:
        ims = [Image.open(f).convert("RGBA") for f in items]; z = 4
        W = sum(i.width * z + 8 for i in ims); H = max(i.height for i in ims) * z
        c = Image.new("RGBA", (W, H), (60, 62, 68, 255)); x = 0
        for i in ims:
            c.alpha_composite(i.resize((i.width * z, i.height * z), Image.NEAREST), (x, 0)); x += i.width * z + 8
        c.save(out / "ref_items.png"); paths.append(str(out / "ref_items.png"))
    strip(sorted((src / "stairs").glob("*.png")), "ref_stairs.png")
    for f in sorted((src / "backgrounds").glob("*.png")):
        im = Image.open(f).convert("RGB"); im.thumbnail((640, 360))
        p = out / f"ref_mood_{f.stem}.png"; im.save(p); paths.append(str(p))
    return paths


NOTE = ("# 첨부한 그림 (PR #5 디자인 참고, data/design_reference)\n"
        "- ref_characters: 사람 8방향 띠 (사원 · 대리 · 과장 · 간부 · CEO · 경쟁 사원 · 행인). 그대로 따른다: 색 · 정장 · 실루엣 · 비율. "
        "게임은 옆모습(3번째 칸, 오른쪽을 봄)만 쓴다. 민얼굴 · 같은 몸 규칙은 금기라 그대로다.\n"
        "- ref_items · ref_stairs: 물건 · 소품 · 계단 그대로 따른다 (시작 그림으로도 보낸다). 계단은 구역 이름으로 맞춘다 (zone4 임원층 · zone5 CEO실).\n"
        "- ref_mood_*: 구역 배경의 분위기 · 색만 참고한다 (원근이 있는 그림이다 — 게임 배경은 옆에서 본 납작한 2D로 그린다).")
