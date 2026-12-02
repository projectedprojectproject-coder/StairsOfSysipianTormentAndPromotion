"""PixelLab 동시 작업 칸이 다 찼을 때(429) 실패하지 않고 빌 때까지 기다리는지 (네트워크 없음)."""
import io
import urllib.error

import pytest

from stairs_agents import pixellab


def http_429(msg):
    return urllib.error.HTTPError("https://api.pixellab.ai/v2/x", 429, "Too Many Requests", {}, io.BytesIO(msg.encode()))


class OK:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return b'{"ok": true}'


@pytest.mark.parametrize("msg", ['{"detail":"Sorry, you have reached the maximum number of concurrent jobs"}',
                                 '{"detail":"No free job slot"}'])
def test_full_slots_wait_instead_of_failing(tmp_path, monkeypatch, msg):
    calls = {"n": 0}

    def urlopen(req, timeout=0):
        calls["n"] += 1
        if calls["n"] <= 7:          # 보통 재시도(5번)보다 많이 막혀도 기다린다
            raise http_429(msg)
        return OK()
    monkeypatch.setattr(pixellab.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(pixellab.time, "sleep", lambda s: None)
    pl = pixellab.PixelLab(token="t", cache_dir=tmp_path)
    assert pl._req("POST", "/create-image-pixflux", {}) == {"ok": True}
    assert calls["n"] == 8


def test_other_429_still_gives_up(tmp_path, monkeypatch):
    def urlopen(req, timeout=0):
        raise http_429('{"detail":"rate limited"}')
    monkeypatch.setattr(pixellab.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(pixellab.time, "sleep", lambda s: None)
    pl = pixellab.PixelLab(token="t", cache_dir=tmp_path)
    with pytest.raises(pixellab.PixelLabError):
        pl._req("POST", "/create-image-pixflux", {})


def test_blank_image_retries_with_new_seed(tmp_path, monkeypatch):
    pl = pixellab.PixelLab(token="t", cache_dir=tmp_path)
    seeds = []

    def post(path, body):
        seeds.append((body["seed"], "init_image" in body))
        if len(seeds) < 3:
            raise pixellab.PixelLabError('502: {"detail":"The image came back blank: every pixel was transparent."}', 502)
        return {"image": "x"}
    from PIL import Image
    monkeypatch.setattr(pl, "_post_job", post)
    monkeypatch.setattr(pl, "_images", lambda x: [Image.new("RGBA", (16, 16), (1, 2, 3, 255))])
    monkeypatch.setattr(pixellab, "_find_images", lambda r: r)
    img = pl.image("k", "d", 16, 16, True, 1, "side", Image.new("RGBA", (16, 16), (9, 9, 9, 255)))
    assert img.size == (16, 16) and [s for s, _ in seeds] == [1, 2, 3]


def test_always_blank_falls_back_to_reference_image(tmp_path, monkeypatch):
    from PIL import Image
    pl = pixellab.PixelLab(token="t", cache_dir=tmp_path)

    def post(path, body):
        raise pixellab.PixelLabError('502: {"detail":"The image came back blank"}', 502)
    monkeypatch.setattr(pl, "_post_job", post)
    ref = Image.new("RGBA", (16, 16), (100, 120, 80, 255))
    img = pl.image("k2", "d", 16, 16, True, 1, "side", ref)
    assert img.getpixel((5, 5)) == (100, 120, 80, 255)


def test_get_5xx_is_retried(tmp_path, monkeypatch):
    calls = {"n": 0}

    def urlopen(req, timeout=0):
        calls["n"] += 1
        if calls["n"] <= 2:
            raise urllib.error.HTTPError("https://backblaze.pixellab.ai/x.png", 522, "Timeout", {}, io.BytesIO(b"cf 522"))
        return OK()
    monkeypatch.setattr(pixellab.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(pixellab.time, "sleep", lambda s: None)
    pl = pixellab.PixelLab(token="t", cache_dir=tmp_path)
    assert pl._req("GET", "https://backblaze.pixellab.ai/x.png", raw=True) == b'{"ok": true}' and calls["n"] == 3
