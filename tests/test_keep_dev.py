"""STAIRS_KEEP_DEV=1: Developer가 Claude 없이 지금 게임 코드를 쓰는지, 비어 있으면 마지막 빌드에서 되살리는지."""
from types import SimpleNamespace

from stairs_agents import graph


def paths_in(tmp_path):
    p = SimpleNamespace(out=tmp_path, dev_out=tmp_path / "dev_out", build=tmp_path / "build")
    return p


def fill_build(p):
    (p.build / "assets").mkdir(parents=True)
    (p.build / "index.html").write_text("<html>", encoding="utf-8")
    (p.build / "game.js").write_text("// game", encoding="utf-8")
    (p.build / "assets" / "sprite_definition.json").write_text("{}", encoding="utf-8")


def test_off_by_default(tmp_path, monkeypatch):
    monkeypatch.delenv("STAIRS_KEEP_DEV", raising=False)
    p = paths_in(tmp_path); fill_build(p)
    assert graph.keep_dev_code(p) is False


def test_restores_from_last_build(tmp_path, monkeypatch):
    monkeypatch.setenv("STAIRS_KEEP_DEV", "1")
    p = paths_in(tmp_path); fill_build(p)
    assert graph.keep_dev_code(p) is True
    assert sorted(f.name for f in p.dev_out.iterdir()) == sorted(graph.DEV_FILES)


def test_no_code_anywhere_falls_back(tmp_path, monkeypatch):
    monkeypatch.setenv("STAIRS_KEEP_DEV", "1")
    assert graph.keep_dev_code(paths_in(tmp_path)) is False


def test_node_skips_claude(tmp_path, monkeypatch):
    monkeypatch.setenv("STAIRS_KEEP_DEV", "1")
    p = paths_in(tmp_path); fill_build(p)

    class NoLLM:
        def complete(self, *a, **k):
            raise AssertionError("Developer가 Claude를 불렀다")
    s = graph.node_developer(SimpleNamespace(llm=NoLLM(), paths=p), {"run_id": "t", "log": []})
    assert s["log"][-1]["node"] == "developer" and s["log"][-1].get("kept") is True
