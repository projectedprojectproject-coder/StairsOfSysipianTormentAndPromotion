"""동작 동일성 검사: 리팩토링 전후 game.js가 같은 입력에 같은 상태를 내는지 비교한다 (CODEGEN.md C10).

게임을 브라우저(Playwright)에서 '고정 시간'으로 돌린다.
- requestAnimationFrame · performance.now · Date.now 를 가짜 시계로 바꿔 한 번에 1/60초씩만 흐르게 한다
- Math.random 도 고정 씨앗으로 바꾼다 (게임 자체 난수는 ?seed= 로 고정)
그러면 같은 코드는 매번 똑같이 돌고, 리팩토링으로 동작이 바뀌면 상태 기록(window.__stairs)이 어느 프레임에서 갈라진다.

  python -m stairs_agents.behavior_check 이전폴더 이후폴더      # 두 폴더(index.html + game.js)를 비교
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

FIELDS = ("screen", "floor", "rank", "hearts", "days", "score", "steps", "maxMult")
FAKE_CLOCK = """(() => {
  let t = 0, seed = 12345; const q = [];
  window.requestAnimationFrame = (cb) => { q.push(cb); return q.length; };
  window.cancelAnimationFrame = () => {};
  performance.now = () => t;
  const base = 1700000000000; Date.now = () => base + Math.floor(t);
  Math.random = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  window.__step = (n) => { for (let i = 0; i < n; i++) { t += 1000 / 60; const cbs = q.splice(0); for (const cb of cbs) cb(t); } };
})();"""
# 시나리오: (URL 매개변수, [(프레임 수만큼 진행 | 키 누르기)...], 몇 프레임마다 기록)
SCENARIOS = {
    "bot": ("?seed=7&bot=1&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40),
                                      ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 3600)], 30),
    "idle": ("?seed=3&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40),
                                ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 1500)], 30),
    "keys": ("?seed=11&mute=1", [("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"), ("step", 40), ("key", "Enter"),
                                 ("step", 40), ("key", "Enter")] + [x for i in range(60) for x in
                                 (("key", "ArrowLeft" if i % 3 else "ArrowRight"), ("step", 7), ("key", "KeyQ" if i % 2 else "KeyE"), ("step", 5))]
                                + [("key", "Escape"), ("step", 30), ("key", "Escape"), ("step", 300)], 15),
}


def _snap(page) -> dict:
    s = page.evaluate("window.__stairs ? JSON.parse(JSON.stringify(window.__stairs)) : null") or {}
    return {k: (round(s[k], 3) if isinstance(s.get(k), float) else s.get(k)) for k in FIELDS}


def trace(game_dir: Path, scenario: str, browser) -> list[dict]:
    query, steps, every = SCENARIOS[scenario]
    page = browser.new_page(viewport={"width": 960, "height": 540})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(FAKE_CLOCK)
    page.goto((game_dir / "index.html").resolve().as_uri() + query)
    # 에셋 불러오기는 진짜 시간으로 기다리고, 준비 표시가 첫 프레임 안에서 켜지는 게임도 있어 한 프레임씩 밀어 준다
    page.wait_for_function("typeof window.__step === 'function'", timeout=20000)
    for _ in range(400):
        if page.evaluate("!!(window.__stairs && window.__stairs.ready)"):
            break
        page.wait_for_timeout(50); page.evaluate("window.__step(1)")
    else:
        raise TimeoutError(f"{game_dir}: window.__stairs.ready 가 켜지지 않음")
    out, frame = [], 0
    for kind, arg in steps:
        if kind == "key":
            page.keyboard.press(arg)
            out.append({"frame": frame, "event": arg, **_snap(page)})
            continue
        for _ in range(arg // every):
            page.evaluate(f"window.__step({every})"); frame += every
            out.append({"frame": frame, **_snap(page)})
        rest = arg % every
        if rest:
            page.evaluate(f"window.__step({rest})"); frame += rest
    page.close()
    if errors:
        out.append({"frame": frame, "pageerror": errors[:3]})
    return out


def compare(before: Path, after: Path, scenarios=None) -> dict:
    """두 폴더를 시나리오마다 돌려 처음 갈라지는 프레임을 찾는다. 결과: {same, scenarios: {이름: {same, frames, first_diff}}}"""
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for name in scenarios or SCENARIOS:
            a, b = trace(before, name, br), trace(after, name, br)
            diff = next(({"index": i, "before": x, "after": y} for i, (x, y) in enumerate(zip(a, b)) if x != y), None)
            if diff is None and len(a) != len(b):
                diff = {"index": min(len(a), len(b)), "before": a[-1:], "after": b[-1:]}
            res[name] = {"same": diff is None, "samples": len(a), "first_diff": diff,
                         "end": a[-1] if a else None}
        br.close()
    return {"same": all(r["same"] for r in res.values()), "scenarios": res}


def with_game_js(game_dir: Path, game_js: str) -> Path:
    """같은 폴더(에셋 포함)를 임시로 복사하고 game.js만 바꾼 폴더."""
    tmp = Path(tempfile.mkdtemp(prefix="stairs_refactor_"))
    shutil.copytree(game_dir, tmp / "game", dirs_exist_ok=True)
    (tmp / "game" / "game.js").write_text(game_js, encoding="utf-8")
    return tmp / "game"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = compare(Path(sys.argv[1]), Path(sys.argv[2]))
    print(json.dumps(r, ensure_ascii=False, indent=1)[:4000])
    sys.exit(0 if r["same"] else 1)
