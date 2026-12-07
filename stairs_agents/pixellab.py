"""PixelLab 생성 계층 (Designer › Sprite · Animation · Sounds가 그림·동작·소리를 PixelLab으로 다시 만들 때 쓴다).

PixelLab(https://www.pixellab.ai)은 픽셀 아트 캐릭터·물건·애니메이션·효과음·음악을 만드는 생성 AI다.
- Claude Code 세션의 서브에이전트(stairs-designer-sprite · -animation · -sound)는 PixelLab MCP 서버(.mcp.json의 pixellab,
  https://api.pixellab.ai/mcp)의 도구를 직접 부른다.
- 파이썬 파이프라인(stairs_agents)은 같은 토큰으로 REST API v2(https://api.pixellab.ai/v2)를 부른다. 이 파일이 그 클라이언트다.

토큰: 환경 변수 PIXELLAB_API_TOKEN (https://www.pixellab.ai/account 에서 만든다). 주소를 바꾸려면 PIXELLAB_BASE_URL (시험용 가짜 서버).
만든 결과는 모두 cache_dir(기본 replay_pixellab/)에 요청 내용의 해시를 이름으로 저장한다.
 - 같은 요청은 다시 보내지 않는다 (생성 크레딧을 다시 쓰지 않음).
 - offline=True(재생 모드)면 저장된 것만 쓰고, 없으면 PixelLabError.
 - 고칠 점(QA · 사람 검토)이 설명에 붙으면 해시가 바뀌어 그 에셋만 다시 만든다.
max_jobs: 한 번 실행에서 보낼 수 있는 생성 요청 수의 상한 (기본 PIXELLAB_MAX_JOBS 또는 200). 넘으면 PixelLabError.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from .util import ROOT, log

BASE_URL = "https://api.pixellab.ai/v2"


class PixelLabError(RuntimeError):
    def __init__(self, msg: str, status: int | None = None):
        super().__init__(msg)
        self.status = status


MAX_DESCRIPTION = 2000   # PixelLab 설명 길이 한도 (넘으면 422 string_too_long)


def _clip(description: str) -> str:
    """설명이 한도를 넘으면 끝을 잘라 보낸다 (앞쪽의 바탕 설명이 남는다). 짧으면 그대로라 저장 이름(해시)도 그대로"""
    return description if len(description) <= MAX_DESCRIPTION else description[:MAX_DESCRIPTION]


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def _b64(img) -> dict:
    buf = io.BytesIO(); img.save(buf, "PNG")
    return {"type": "base64", "base64": base64.b64encode(buf.getvalue()).decode(), "format": "png"}


def _png(data: bytes):
    from PIL import Image
    return Image.open(io.BytesIO(data)).convert("RGBA")


def _find_images(obj) -> list:
    """작업 결과(last_response)에서 그림을 순서대로: base64 그림 {type: base64, base64: ...} 또는 png 주소"""
    out = []
    if isinstance(obj, dict):
        if isinstance(obj.get("base64"), str) and len(obj["base64"]) > 100:
            return [("b64", obj["base64"])]
        for k, v in obj.items():
            if k in ("usage", "enhance_usage"):
                continue
            out += _find_images(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _find_images(v)
    elif isinstance(obj, str) and obj.startswith("http") and (".png" in obj or "/frames/" in obj or "image" in obj):
        out.append(("url", obj))
    return out


class PixelLab:
    def __init__(self, token: str | None = None, base_url: str | None = None, cache_dir: Path | None = None,
                 offline: bool = False, max_jobs: int | None = None, poll: float = 3.0, timeout: float = 900.0):
        self.token = token or os.environ.get("PIXELLAB_API_TOKEN") or os.environ.get("PIXELLAB_SECRET")
        self.base = (base_url or os.environ.get("PIXELLAB_BASE_URL") or BASE_URL).rstrip("/")
        self.cache = Path(cache_dir or ROOT / "replay_pixellab"); self.cache.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self.max_jobs = int(max_jobs or os.environ.get("PIXELLAB_MAX_JOBS") or 200)
        self.poll, self.timeout = poll, timeout
        self.jobs = 0; self.generations = 0.0; self.hits = 0
        self._lock = threading.Lock()
        if not offline and not self.token:
            raise PixelLabError("PIXELLAB_API_TOKEN 환경 변수가 없습니다 (https://www.pixellab.ai/account). 재생만 하려면 offline=True")

    # ------------------------------------------------------------------ HTTP
    def _req(self, method: str, path: str, body=None, raw: bool = False, retries: int = 5, slot_wait: float = 900):
        url = path if path.startswith("http") else self.base + path
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json", "Accept": "application/json",
                   "User-Agent": "stairs-agents/1.0 (+https://www.pixellab.ai/llms.txt)"}   # 파일 저장소(Cloudflare)가 Python 기본 이름을 막는다 (1010)
        if not path.startswith("http") and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        t0, attempt = time.time(), 0
        while True:
            req = urllib.request.Request(url, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    b = r.read()
                    return b if raw else (json.loads(b) if b else {})
            except urllib.error.HTTPError as e:
                msg = e.read().decode("utf-8", "replace")[:400]
                attempt += 1
                full = "slot" in msg or "concurrent" in msg.lower()   # 동시 작업 칸이 다 참: "...slot..." 또는 "maximum number of concurrent jobs"
                if e.code == 429 and full and time.time() - t0 < slot_wait:   # (체험판은 칸이 적다) — 빌 때까지 기다린다
                    log.info("[PixelLab] 동시 작업 칸이 다 차서 기다림: %s", path); time.sleep(15); continue
                if method == "GET" and e.code >= 500 and attempt < retries:   # 파일 저장소(Cloudflare 52x 등)가 잠깐 안 됨 — 읽기는 다시 해도 돈이 안 든다
                    log.info("[PixelLab] %s → %s, 다시 (%d/%d)", path[:60], e.code, attempt + 1, retries); time.sleep(5 * attempt); continue
                if e.code in (429, 503) and attempt < retries:   # 너무 잦은 요청 / 저장소가 바쁨
                    time.sleep(float(e.headers.get("Retry-After") or 5 * attempt)); continue
                raise PixelLabError(f"PixelLab {method} {path} → {e.code}: {msg}", e.code) from None
            except urllib.error.URLError as e:
                attempt += 1
                if attempt < retries:
                    time.sleep(2 * attempt); continue
                raise PixelLabError(f"PixelLab {method} {path} 연결 실패: {e.reason}") from None

    def _post_job(self, path: str, body: dict) -> dict:
        with self._lock:
            if self.jobs >= self.max_jobs:
                raise PixelLabError(f"생성 요청 상한 {self.max_jobs}개를 넘음 (PIXELLAB_MAX_JOBS로 바꿀 수 있다)")
            self.jobs += 1
        r = self._req("POST", path, body)
        u = r.get("usage") or {}
        with self._lock:
            self.generations += float(u.get("generations") or r.get("quoted_generations") or 0)
        return r

    def _wait(self, job_id: str) -> dict:
        t0 = time.time()
        while True:
            j = self._req("GET", f"/background-jobs/{job_id}")
            st = j.get("status")
            if st == "completed":
                return j
            if st == "failed":
                raise PixelLabError(f"PixelLab 작업 {job_id} 실패: {json.dumps(j.get('last_response'), ensure_ascii=False)[:300]}")
            if time.time() - t0 > self.timeout:
                raise PixelLabError(f"PixelLab 작업 {job_id}가 {self.timeout:.0f}초 안에 끝나지 않음")
            time.sleep(self.poll)

    def _wait_resource(self, path: str, done=("completed",)) -> dict:
        t0 = time.time()
        while True:
            r = self._req("GET", path)
            st = r.get("status")
            if st in done:
                return r
            if st == "failed":
                raise PixelLabError(f"PixelLab {path} 실패: {r.get('error')}")
            if time.time() - t0 > self.timeout:
                raise PixelLabError(f"PixelLab {path}가 {self.timeout:.0f}초 안에 끝나지 않음")
            time.sleep(self.poll)

    def _images(self, found) -> list:
        return [_png(base64.b64decode(v) if kind == "b64" else self._req("GET", v, raw=True)) for kind, v in found]

    # ------------------------------------------------------------------ 저장
    def _cached(self, kind: str, key: str, params: dict, make, ext: str = "png"):
        h = _hash({"kind": kind, **params})
        stem = self.cache / f"{kind}_{key}_{h}"
        meta = stem.with_suffix(".json")
        if meta.exists():
            self.hits += 1
            return json.loads(meta.read_text(encoding="utf-8")), stem
        if self.offline:
            raise PixelLabError(f"재생 모드인데 저장된 PixelLab 결과가 없음: {meta.name} (토큰을 넣고 한 번 만들어 둔다)")
        log.info("[PixelLab] %s %s 만드는 중", kind, key)
        info = make(stem)
        meta.write_text(json.dumps({**info, "params": params}, ensure_ascii=False, indent=1), encoding="utf-8")
        return info, stem

    @staticmethod
    def _save_strip(stem: Path, frames: list) -> dict:
        from PIL import Image
        w, h = max(f.width for f in frames), max(f.height for f in frames)
        strip = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            strip.paste(f, (i * w, 0))
        strip.save(stem.with_suffix(".png"))
        return {"frames": len(frames), "w": w, "h": h}

    @staticmethod
    def _load_strip(info: dict, stem: Path) -> list:
        from PIL import Image
        s = Image.open(stem.with_suffix(".png")).convert("RGBA")
        return [s.crop((i * info["w"], 0, (i + 1) * info["w"], info["h"])) for i in range(info["frames"])]

    # ------------------------------------------------------------------ 그림 (Sprite)
    def image(self, key: str, description: str, w: int, h: int, no_background: bool = True, seed: int = 1,
              view: str | None = "side", init_image=None, init_strength: int | None = None, guidance: float | None = None):
        """물건·아이콘·배경 한 장 (pixflux, 16~400px). 돌려줌: PIL 그림"""
        w, h = max(16, min(400, w)), max(16, min(400, h))
        params = {"description": _clip(description), "w": w, "h": h, "no_background": no_background, "seed": seed, "view": view,
                  "init": _hash(_b64(init_image)) if init_image is not None else None,
                  **({"init_strength": init_strength} if init_strength else {}), **({"guidance": guidance} if guidance else {})}

        def make(stem):
            # PixelLab이 빈 그림(모두 투명, 502 "came back blank")을 돌려주면 씨앗을 바꿔 다시, 마지막엔 시작 그림 없이 (돈은 나가지 않는다)
            tries = [(seed + i, init_image) for i in range(3)] + ([(seed, None)] if init_image is not None else [])
            for n, (sd, init) in enumerate(tries):
                body = {"description": _clip(description), "image_size": {"width": w, "height": h}, "no_background": no_background, "seed": sd}
                if view: body["view"] = view
                if init is not None:
                    body["init_image"] = _b64(init)
                    if init_strength: body["init_image_strength"] = int(init_strength)   # 1~999, 기본 300 (낮을수록 시작 그림에서 멀어진다)
                if guidance: body["text_guidance_scale"] = float(guidance)
                try:
                    r = self._post_job("/create-image-pixflux", body)
                    break
                except PixelLabError as e:
                    if "blank" not in str(e).lower():
                        raise
                    if n == len(tries) - 1:
                        if init_image is None:
                            raise
                        # 끝까지 빈 그림이면 시작 그림(참고 그림)을 그대로 쓴다 — 실행을 멈추지 않는다
                        log.warning("[PixelLab] %s: %d번 모두 빈 그림 — 참고 그림을 그대로 씀", key, len(tries))
                        init_image.convert("RGBA").resize((w, h)).save(stem.with_suffix(".png"))
                        return {"w": w, "h": h, "fallback": "init_image"}
                    log.info("[PixelLab] %s: 빈 그림이 와서 다시 (%d/%d)", key, n + 2, len(tries))
            imgs = self._images(_find_images(r.get("image") or r))
            if not imgs:
                raise PixelLabError(f"create-image-pixflux 응답에 그림이 없음: {key}")
            imgs[0].save(stem.with_suffix(".png"))
            return {"w": imgs[0].width, "h": imgs[0].height}
        _, stem = self._cached("image", key, params, make)
        return _png(stem.with_suffix(".png").read_bytes())

    def bitforge(self, key: str, description: str, w: int, h: int, style_image=None, style_strength: int = 50, init_image=None,
                 init_strength: int | None = None, color_image=None, seed: int = 1, no_background: bool = True,
                 guidance: float | None = None, outline: str | None = None, shading: str | None = None, detail: str | None = None,
                 negative: str | None = None):
        """참고 그림의 화풍을 따라 한 장 (bitforge, 16~200px): style_image = 화풍, init_image = 자세 · 구도, color_image = 팔레트. 돌려줌: PIL 그림"""
        w, h = max(16, min(200, w)), max(16, min(200, h))
        h_ = lambda im: _hash(_b64(im)) if im is not None else None
        params = {"description": _clip(description), "w": w, "h": h, "style": h_(style_image), "ss": style_strength, "init": h_(init_image),
                  "is": init_strength, "color": h_(color_image), "seed": seed, "g": guidance, "o": outline, "sh": shading, "d": detail, "neg": negative}

        def make(stem):
            body = {"description": _clip(description), "image_size": {"width": w, "height": h}, "no_background": no_background,
                    "seed": seed, "style_strength": int(style_strength)}
            for k, im in (("style_image", style_image), ("init_image", init_image), ("color_image", color_image)):
                if im is not None: body[k] = _b64(im)
            if init_image is not None and init_strength: body["init_image_strength"] = int(init_strength)
            if guidance: body["text_guidance_scale"] = float(guidance)
            if outline: body["outline"] = outline
            if shading: body["shading"] = shading
            if detail: body["detail"] = detail
            if negative: body["negative_description"] = _clip(negative)
            r = self._post_job("/create-image-bitforge", body)
            imgs = self._images(_find_images(r.get("image") or r))
            if not imgs:
                raise PixelLabError(f"create-image-bitforge 응답에 그림이 없음: {key}")
            imgs[0].save(stem.with_suffix(".png"))
            return {"w": imgs[0].width, "h": imgs[0].height}
        _, stem = self._cached("image", key, params, make)
        return _png(stem.with_suffix(".png").read_bytes())

    def resize(self, key: str, img, description: str, w: int, h: int, seed: int = 1):
        """픽셀 아트를 픽셀 아트답게 크기만 바꾼다 (/resize, 16x16~200x200, 한 번에 반으로 줄이기·두 배로 키우기까지). 돌려줌: PIL 그림"""
        params = {"src": _hash(_b64(img)), "w": w, "h": h, "description": description, "seed": seed}

        def make(stem):
            r = self._post_job("/resize", {"description": _clip(description), "reference_image": _b64(img),
                                           "reference_image_size": {"width": img.width, "height": img.height},
                                           "target_size": {"width": w, "height": h}, "no_background": True, "seed": seed})
            imgs = self._images(_find_images(r.get("image") or r))
            if not imgs:
                raise PixelLabError(f"resize 응답에 그림이 없음: {key}")
            imgs[0].save(stem.with_suffix(".png"))
            return {"w": imgs[0].width, "h": imgs[0].height}
        _, stem = self._cached("resize", key, params, make)
        return _png(stem.with_suffix(".png").read_bytes())

    def character(self, key: str, description: str, w: int, h: int, view: str = "side", seed: int = 1):
        """사람 캐릭터 (v3, 옆모습). 돌려줌: (character_id, 오른쪽(east)을 보는 그림)"""
        w, h = max(32, min(256, w)), max(32, min(256, h))
        params = {"description": _clip(description), "w": w, "h": h, "view": view, "seed": seed}

        def make(stem):
            r = self._post_job("/create-character-v3", {"description": _clip(description), "image_size": {"width": w, "height": h},
                                                        "view": view, "template_id": "mannequin", "seed": seed, "no_background": True})
            cid = r["character_id"]
            if r.get("background_job_id"):
                self._wait(r["background_job_id"])
            c = self._wait_resource(f"/characters/{cid}")
            urls = c.get("rotation_urls") or {}
            url = urls.get("east") or urls.get("south") or next((u for u in urls.values() if u), None)
            if not url:
                raise PixelLabError(f"캐릭터 {cid}에 그림 주소가 없음")
            _png(self._req("GET", url, raw=True)).save(stem.with_suffix(".png"))
            return {"character_id": cid}
        info, stem = self._cached("character", key, params, make)
        return info["character_id"], _png(stem.with_suffix(".png").read_bytes())

    def character_views(self, key: str, description: str, w: int, h: int, dirs=("south", "east"), view: str = "side", seed: int = 1):
        """사람 캐릭터 (v3, 8방향) — 돌려줌: (character_id, {방향: 그림}). 앞모습(south)과 옆모습(east)을 함께 쓸 때"""
        w, h = max(32, min(256, w)), max(32, min(256, h))
        params = {"description": _clip(description), "w": w, "h": h, "view": view, "seed": seed, "dirs": list(dirs)}

        def make(stem):
            r = self._post_job("/create-character-v3", {"description": _clip(description), "image_size": {"width": w, "height": h},
                                                        "view": view, "template_id": "mannequin", "seed": seed, "no_background": True})
            cid = r["character_id"]
            if r.get("background_job_id"):
                self._wait(r["background_job_id"])
            urls = self._wait_resource(f"/characters/{cid}").get("rotation_urls") or {}
            for dname in dirs:
                if not urls.get(dname):
                    raise PixelLabError(f"캐릭터 {cid}에 {dname} 그림이 없음")
                _png(self._req("GET", urls[dname], raw=True)).save(stem.parent / f"{stem.name}_{dname}.png")
            _png(self._req("GET", urls[dirs[0]], raw=True)).save(stem.with_suffix(".png"))
            return {"character_id": cid, "dirs": list(dirs)}
        info, stem = self._cached("character", key, params, make)
        return info["character_id"], {dname: _png((stem.parent / f"{stem.name}_{dname}.png").read_bytes()) for dname in dirs}

    # ------------------------------------------------------------------ 동작 (Animation)
    def animate_character(self, key: str, character_id: str, action: str, frame_count: int, direction: str = "east") -> list:
        """캐릭터에 동작 하나 (v3, 4~16 짝수 프레임, 한 방향). 돌려줌: 프레임 그림 목록"""
        n = max(4, min(16, frame_count + frame_count % 2))
        params = {"character_id": character_id, "action": action, "n": n, "direction": direction}

        def make(stem):
            r = self._post_job("/animate-character", {"character_id": character_id, "action_description": action, "mode": "v3",
                                                      "frame_count": n, "directions": [direction], "keep_first_frame": False,
                                                      "animation_name": key})
            for j in r.get("background_job_ids", []):
                self._wait(j)
            c = self._req("GET", f"/characters/{character_id}")
            gid = r.get("animation_group_id")
            groups = [g for g in c.get("animations", []) if not gid or g.get("animation_group_id") == gid] or c.get("animations", [])[-1:]
            frames = []
            for g in groups:
                for d in g.get("directions", []):
                    if d.get("direction") == direction and d.get("frames"):
                        frames = d["frames"]
            if not frames:
                raise PixelLabError(f"동작 {key}의 프레임을 찾지 못함 (캐릭터 {character_id})")
            return self._save_strip(stem, self._images([("url", u) for u in frames]))
        info, stem = self._cached("anim", key, params, make)
        return self._load_strip(info, stem)

    def animate_image(self, key: str, first_frame, action: str, frame_count: int) -> list:
        """물건 그림 한 장을 움직이게 (animate-with-text-v3, 4~16 짝수 프레임). 돌려줌: 프레임 그림 목록"""
        n = max(4, min(16, frame_count + frame_count % 2))
        params = {"first": _hash(_b64(first_frame)), "action": action, "n": n}

        def make(stem):
            r = self._post_job("/animate-with-text-v3", {"first_frame": _b64(first_frame), "action": action, "frame_count": n,
                                                         "no_background": True, "seed": 1})
            j = self._wait(r["background_job_id"]) if r.get("background_job_id") else r
            imgs = self._images(_find_images(j.get("last_response") or j))
            if not imgs:
                raise PixelLabError(f"animate-with-text-v3 결과에 프레임이 없음: {key}")
            return self._save_strip(stem, imgs)
        info, stem = self._cached("anim", key, params, make)
        return self._load_strip(info, stem)

    def edit_images(self, key: str, frames: list, description: str, seed: int = 1) -> list:
        """여러 프레임에 같은 글 지시 편집을 고르게 (edit-images-v2, edit_with_text). 자세·구도·화풍은 그대로,
        지시한 것만 바뀐다 (예: 정장 색). 64px 이하는 한 번에 16장까지. 돌려줌: 같은 순서의 프레임 그림 목록"""
        w, h = max(f.width for f in frames), max(f.height for f in frames)
        params = {"frames": [_hash(_b64(f)) for f in frames], "description": description, "w": w, "h": h, "seed": seed}

        def make(stem):
            r = self._post_job("/edit-images-v2", {"method": "edit_with_text", "edit_images": [{"image": _b64(f), "width": f.width, "height": f.height} for f in frames],
                                                    "image_size": {"width": w, "height": h}, "description": description,
                                                    "no_background": True, "seed": seed})
            j = self._wait(r["background_job_id"]) if r.get("background_job_id") else r
            lr = j.get("last_response") or j
            imgs = self._images(_find_images(lr.get("images") or lr))   # quantized_images(같은 수)는 쓰지 않는다
            if len(imgs) != len(frames):
                raise PixelLabError(f"edit-images-v2 결과 프레임 수가 다름: {key} ({len(imgs)}/{len(frames)})")
            return self._save_strip(stem, imgs)
        info, stem = self._cached("edit", key, params, make)
        return self._load_strip(info, stem)

    # ------------------------------------------------------------------ 소리 (Sounds)
    def sound_effect(self, key: str, prompt: str, seconds: float) -> Path:
        """효과음 (0.5~30초). 돌려줌: 저장된 WAV 경로"""
        seconds = round(max(0.5, min(30.0, seconds)), 1)
        params = {"prompt": prompt, "seconds": seconds}

        def make(stem):
            r = self._post_job("/sound-effects", {"prompt": prompt, "seconds": seconds, "name": key})
            sid = (r.get("sound_effect") or {}).get("id")
            s = self._wait_resource(f"/sound-effects/{sid}")
            _to_wav(self._req("GET", s["audio_url"], raw=True), stem.with_suffix(".wav"))
            return {"sound_effect_id": sid, "duration_ms": s.get("duration_ms")}
        _, stem = self._cached("sfx", key, params, make, "wav")
        return stem.with_suffix(".wav")

    def music(self, key: str, style: str, length_s: int = 30, bpm: int | None = None) -> Path:
        """반복 음악·환경음 (연주곡, 첫 번째 테이크). 돌려줌: 저장된 WAV 경로"""
        params = {"style": style, "length_s": length_s, "bpm": bpm}

        def make(stem):
            body = {"style": style, "instrumental": True, "length_s": max(10, min(360, length_s)), "name": key}
            if bpm: body["bpm"] = bpm
            r = self._post_job("/music", body)
            song = (r.get("songs") or [{}])[0]
            s = self._wait_resource(f"/music/{song.get('id')}")
            _to_wav(self._req("GET", s["audio_url"], raw=True), stem.with_suffix(".wav"))
            return {"song_id": song.get("id"), "duration_ms": s.get("duration_ms")}
        _, stem = self._cached("music", key, params, make, "wav")
        return stem.with_suffix(".wav")

    def balance(self) -> dict:
        return self._req("GET", "/balance")

    def summary(self) -> str:
        return f"PixelLab 요청 {self.jobs}개 (생성 {self.generations:g}), 저장된 것 다시 씀 {self.hits}개"


def _to_wav(data: bytes, dst: Path) -> None:
    """받은 소리(WAV·MP3)를 22050Hz 모노 16비트 WAV로"""
    if data[:4] == b"RIFF":
        src = dst.with_suffix(".src.wav")
    else:
        src = dst.with_suffix(".src.mp3")
    src.write_bytes(data)
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", str(dst)],
                       capture_output=True, text=True)
    src.unlink(missing_ok=True)
    if p.returncode:
        raise PixelLabError(f"소리 변환 실패 (ffmpeg): {p.stderr[:200]}")


def fit_frame(img, fw: int, fh: int):
    """만든 그림을 프레임(fw x fh)에: 투명한 테두리를 잘라 비율을 지켜 가장 가까운 픽셀로 줄이고, 아래 가운데에 놓는다 (발이 바닥에)"""
    from PIL import Image
    bb = img.getbbox()
    if bb:
        img = img.crop(bb)
    s = min(fw / img.width, fh / img.height, 1.0)
    nw, nh = max(1, round(img.width * s)), max(1, round(img.height * s))
    img = img.resize((nw, nh), Image.NEAREST)
    out = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    out.paste(img, ((fw - nw) // 2, fh - nh), img)
    return out


def fit_frames(frames: list, fw: int, fh: int) -> list:
    """여러 프레임을 같은 배율로 프레임(fw x fh)에 — 모든 프레임을 덮는 상자 하나로 잘라 같은 배율로 줄이고 아래 가운데에 놓는다.
    (프레임마다 따로 줄이면 팔을 뻗은 프레임만 작아져 몸 크기가 출렁인다)
    배율은 키(높이)로만 정한다: 팔을 크게 뻗은 동작 때문에 몸 전체가 작아지지 않게, 프레임 밖으로 나가는 팔·물건 끝은 잘린다."""
    from PIL import Image
    boxes = [f.getbbox() for f in frames if f.getbbox()]
    if not boxes:
        return [Image.new("RGBA", (fw, fh), (0, 0, 0, 0)) for _ in frames]
    W, H = max(f.width for f in frames), max(f.height for f in frames)
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    s = min(fh / (y1 - y0), 1.0)
    out = []
    for f in frames:
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(f, (0, 0))
        c = c.crop((x0, y0, x1, y1))
        nw, nh = max(1, round(c.width * s)), max(1, round(c.height * s))
        c = c.resize((nw, nh), Image.NEAREST)
        o = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); o.alpha_composite(c, ((fw - nw) // 2, fh - nh)) if nw <= fw else o.alpha_composite(c.crop(((nw - fw) // 2, 0, (nw - fw) // 2 + fw, nh)), (0, fh - nh)); out.append(o)
    return out
