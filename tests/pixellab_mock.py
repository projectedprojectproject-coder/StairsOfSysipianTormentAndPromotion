"""시험용 가짜 PixelLab 서버 (REST v2의 Designer가 쓰는 엔드포인트만, 응답 모양은 https://api.pixellab.ai/v2/openapi.json 대로).

토큰·크레딧 없이 Designer › Sprite · Animation · Sounds의 PixelLab 경로를 시험한다.
그림은 간단한 사람(머리·목·팔 둘·다리 둘)과 물건 모양, 소리는 짧은 사인파 WAV.
  python tests/pixellab_mock.py 8799   → PIXELLAB_BASE_URL=http://127.0.0.1:8799/v2 PIXELLAB_API_TOKEN=test
"""
from __future__ import annotations

import base64
import io
import json
import math
import struct
import sys
import threading
import uuid
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image, ImageDraw

STORE = {"chars": {}, "jobs": {}, "files": {}, "sfx": {}, "music": {}}
CALLS = []


def person(w, h, t=0.0, color=(40, 50, 90, 255)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2; head = max(3, h // 10)
    d.ellipse([cx - head, 2, cx + head, 2 + 2 * head], fill=(230, 190, 160, 255))
    d.rectangle([cx - head // 2, 2 + 2 * head, cx + head // 2, 4 + 2 * head], fill=(230, 190, 160, 255))
    top, hip = 4 + 2 * head, int(h * 0.6)
    d.rectangle([cx - head, top, cx + head, hip], fill=color)
    sw = int(math.sin(t * math.pi * 2) * head)
    d.line([cx - head, top + 1, cx - head - 1 - sw // 2, hip - 2], fill=color, width=max(1, head // 2))
    d.line([cx + head, top + 1, cx + head + 1 + sw // 2, hip - 2], fill=color, width=max(1, head // 2))
    d.line([cx - head // 2, hip, cx - head // 2 - sw, h - 1], fill=(30, 30, 30, 255), width=max(1, head // 2))
    d.line([cx + head // 2, hip, cx + head // 2 + sw, h - 1], fill=(30, 30, 30, 255), width=max(1, head // 2))
    return im


def thing(w, h, desc, t=0.0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0) if "background" not in desc else (40, 44, 52, 255)); d = ImageDraw.Draw(im)
    c = (138, 154, 91, 255) if "plant" in desc else (200, 200, 190, 255)
    o = int(math.sin(t * math.pi * 2) * 2)
    d.rectangle([w // 5, h // 5 + o, w - w // 5, h - 1], fill=c, outline=(20, 20, 20, 255))
    return im


def png(im) -> str:
    b = io.BytesIO(); im.save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()


def wav(seconds, freq=880) -> bytes:
    sr = 22050; b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        n = int(sr * seconds)
        w.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * freq * i / sr) * (1 - i / n))) for i in range(n)))
    return b.getvalue()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, obj=None, raw=None, ctype="application/json"):
        body = raw if raw is not None else json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)

    def _host(self):
        return f"http://{self.headers.get('Host')}"

    def _file(self, data: bytes, ext="png") -> str:
        fid = f"{uuid.uuid4().hex}.{ext}"; STORE["files"][fid] = data
        return f"{self._host()}/files/{fid}"

    def _job(self, last=None) -> str:
        j = uuid.uuid4().hex; STORE["jobs"][j] = {"id": j, "status": "completed", "created_at": "2026-11-30T00:00:00Z", "last_response": last}
        return j

    def do_GET(self):
        p = self.path.split("?")[0]
        if p.startswith("/files/"):
            data = STORE["files"].get(p[7:]); return self._send(200 if data else 404, raw=data or b"", ctype="application/octet-stream")
        if self.headers.get("Authorization") != "Bearer test":
            return self._send(401, {"detail": "bad token"})
        parts = p.split("/")
        if p == "/v2/balance": return self._send(200, {"type": "generations", "generations": 999})
        if p.startswith("/v2/background-jobs/"): return self._send(200, STORE["jobs"][parts[-1]])
        if p.startswith("/v2/characters/"): return self._send(200, STORE["chars"][parts[-1]])
        if p.startswith("/v2/sound-effects/"): return self._send(200, STORE["sfx"][parts[-1]])
        if p.startswith("/v2/music/"): return self._send(200, STORE["music"][parts[-1]])
        self._send(404, {"detail": p})

    def do_POST(self):
        if self.headers.get("Authorization") != "Bearer test":
            return self._send(401, {"detail": "bad token"})
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        p = self.path.split("?")[0]; CALLS.append((p, body))
        usage = {"type": "generations", "generations": 1}
        if p == "/v2/create-character-v3":
            cid = uuid.uuid4().hex; s = body.get("image_size") or {"width": 64, "height": 64}
            url = self._file(base64.b64decode(png(person(s["width"], s["height"]))))
            STORE["chars"][cid] = {"id": cid, "name": body["description"][:50], "prompt": body["description"], "size": s, "directions": 8,
                                   "created_at": "", "animation_count": 0, "template_id": "mannequin", "view": body.get("view", "side"),
                                   "status": "completed", "rotation_urls": {"east": url, "west": url, "south": url, "north": url}, "animations": []}
            return self._send(200, {"usage": usage, "background_job_id": self._job(), "character_id": cid, "status": "processing"})
        if p == "/v2/animate-character":
            c = STORE["chars"][body["character_id"]]; n = body.get("frame_count", 8); s = c["size"]; gid = uuid.uuid4().hex
            frames = [self._file(base64.b64decode(png(person(s["width"], s["height"], i / n)))) for i in range(n)]
            c["animations"].append({"animation_type": "custom", "display_name": body.get("animation_name"), "animation_group_id": gid,
                                    "directions": [{"direction": d, "frame_count": n, "frames": frames} for d in body.get("directions", ["east"])]})
            return self._send(200, {"background_job_ids": [self._job()], "directions": body.get("directions", ["east"]), "animation_group_id": gid, "status": "processing"})
        if p == "/v2/create-image-pixflux":
            s = body["image_size"]
            return self._send(200, {"usage": usage, "image": {"type": "base64", "base64": png(thing(s["width"], s["height"], body["description"])), "format": "png"}})
        if p == "/v2/animate-with-text-v3":
            first = Image.open(io.BytesIO(base64.b64decode(body["first_frame"]["base64"]))).convert("RGBA"); n = body.get("frame_count", 8)
            imgs = [{"type": "base64", "base64": png(thing(first.width, first.height, "", i / n)), "format": "png"} for i in range(n)]
            return self._send(200, {"usage": usage, "background_job_id": self._job({"images": imgs}), "status": "processing"})
        if p == "/v2/sound-effects":
            sid = uuid.uuid4().hex; url = self._file(wav(body.get("seconds", 2)), "wav")
            STORE["sfx"][sid] = {"id": sid, "status": "completed", "error": None, "name": body.get("name") or "", "audio_url": url,
                                 "duration_ms": int(body.get("seconds", 2) * 1000), "prompt": body["prompt"], "seconds": body.get("seconds", 2), "created_at": ""}
            return self._send(202, {"background_job_id": self._job(), "status": "processing", "sound_effect": {"id": sid, "status": "pending"},
                                    "quoted_generations": 1, "quoted_credits_usd": 0.0027})
        if p == "/v2/music":
            ids = []
            for take in (1, 2):
                mid = uuid.uuid4().hex; ids.append(mid)
                STORE["music"][mid] = {"id": mid, "status": "completed", "error": None, "name": body.get("name") or "", "take": take,
                                       "audio_url": self._file(wav(min(4, body.get("length_s") or 4), 220), "wav"), "duration_ms": 4000, "style": body["style"]}
            return self._send(202, {"background_job_id": self._job(), "status": "processing", "songs": [{"id": i, "status": "pending"} for i in ids],
                                    "quoted_generations": 10, "quoted_credits_usd": 0.08})
        self._send(404, {"detail": p})


def start(port: int = 0):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/v2"


if __name__ == "__main__":
    srv, url = start(int(sys.argv[1]) if len(sys.argv) > 1 else 8799)
    print("mock PixelLab", url, flush=True)
    threading.Event().wait()
