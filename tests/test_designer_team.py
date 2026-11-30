"""Designer 하위 에이전트(Sprite · Animation · Sounds)와 그 QA의 규칙."""
import importlib.util
import json
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stairs_agents.designer import split_feedback  # noqa: E402
from stairs_agents.designer_animation import AnimationDesignerAgent  # noqa: E402


def load_joint_qa():
    """joint_qa.py는 명령줄 스크립트라 규칙 함수만 쓰도록 맨 아래 실행 줄 앞까지 읽는다"""
    src = (ROOT / 'tools' / 'qa' / 'joint_qa.py').read_text(encoding='utf-8').split('check_poses(); check_pixels()')[0]
    ns = {'__file__': str(ROOT / 'tools' / 'qa' / 'joint_qa.py')}
    sys_argv = sys.argv; sys.argv = ['joint_qa.py', str(ROOT / 'demo_api' / 'assets')]
    try: exec(compile(src, 'joint_qa', 'exec'), ns)
    finally: sys.argv = sys_argv
    return ns


def test_knee_and_elbow_direction():
    q = load_joint_qa()
    q['issues'].clear()
    q['check_limb']('t', '무릎(앞)', 'side', 60, 0)      # 정강이가 뒤로: 정상
    q['check_limb']('t', '팔꿈치(앞)', 'side', -20, 30)  # 아래팔이 앞으로: 정상
    assert q['issues'] == []
    q['check_limb']('t', '무릎(뒤)', 'side', -22, -10)   # 정강이가 허벅지보다 앞으로 12°: 무릎이 거꾸로
    q['check_limb']('t', '팔꿈치(앞)', 'side', 20, -10)  # 아래팔이 뒤로 30°: 팔꿈치가 거꾸로
    q['check_limb']('t', '팔꿈치(왼쪽)', 'front', 170, -10)   # 180° 접힘
    assert len(q['issues']) == 3


def test_feedback_goes_to_the_right_designer():
    fb = "# designer QA가 돌려준 고칠 점\n아래 문제를 고쳐라\n- [high] [스프라이트] player: 손이 3개\n- [high] [애니메이션] rival.walk: 무릎이 거꾸로\n- [high] [사운드] sfx_hit: 안 들림\n- [mid] stairs: 색 수"
    s = split_feedback(fb)
    assert '손이 3개' in s['sprite'] and '무릎이 거꾸로' in s['sprite'] and '색 수' in s['sprite']   # 애니메이션 고칠 점·표시 없는 규칙도 Sprite에게
    assert '무릎이 거꾸로' in s['animation'] and '손이 3개' not in s['animation']
    assert '안 들림' in s['sound'] and '손이 3개' not in s['sound'] and '색 수' in s['sound']
    assert split_feedback(None) == {'sprite': '', 'animation': '', 'sound': ''}


def test_animation_designer_clamps_fps(tmp_path):
    man = {'sprites': {'player': {'animations': {'walk': {'frames': [0, 1, 2], 'fps': 40}, 'idle': {'frames': [3], 'fps': 2}}}}}
    res = AnimationDesignerAgent(None, None).run(tmp_path, man, {'sheets': {'player': {'animations': ['walk', 'idle', 'climb']}}})
    assert man['sprites']['player']['animations']['walk']['fps'] == 14
    assert any('idle' in n for n in res['notes']) and any('climb' in n for n in res['notes'])
    assert json.loads((tmp_path / '_spec_animations.json').read_text(encoding='utf-8'))['changes']


def test_sound_qa_catches_quiet_bassy_and_clipping(tmp_path):
    sr = 22050; t = np.arange(int(sr * 0.4)) / sr
    def save(name, x):
        with wave.open(str(tmp_path / f'{name}.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    save('sfx_ok', 0.3 * np.sign(np.sin(2 * np.pi * 880 * t)) * np.exp(-t * 4))
    save('sfx_quiet', 0.01 * np.sin(2 * np.pi * 880 * t))
    save('sfx_bass', 0.5 * np.sin(2 * np.pi * 70 * t))
    save('sfx_clip', np.clip(3 * np.sin(2 * np.pi * 440 * t), -1, 1))
    (tmp_path / 'sprite_definition.json').write_text(json.dumps({'sprites': {}, 'images': {}, 'sounds': {k: {'file': f'{k}.wav'} for k in ('sfx_ok', 'sfx_quiet', 'sfx_bass', 'sfx_clip')}}), encoding='utf-8')
    import subprocess
    out = subprocess.run([sys.executable, str(ROOT / 'tools' / 'qa' / 'sound_qa.py'), str(tmp_path), str(tmp_path / 'none.js')], capture_output=True, text=True, encoding='utf-8',
                         env={**__import__('os').environ, 'PYTHONIOENCODING': 'utf-8'}).stdout
    assert 'sfx_quiet' in out and '안 들림' in out
    assert 'sfx_bass' in out and '작은 스피커' in out
    assert 'sfx_clip' in out and '찢어짐' in out
    assert not any(ln.startswith('sfx_ok') for ln in out.splitlines())
