"""지금의 에이전트 맵을 PNG로 그린다 → agent_map/승급의계단_에이전트맵_v11.png
(A 에이전트 파이프라인, B Claude Code 세션의 도구·서브에이전트, C QA run_all.py, D Unity 판, E n8n 에이전트 그래프). 지금 빌드에 있는 파일만 그린다.
사용: python tools/agent_map_png.py <글꼴 폴더(NotoSansKR-Regular.ttf, NotoSansKR-Bold.ttf)> [출력 png]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(sys.argv[1]); OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'agent_map' / '승급의계단_에이전트맵_v11.png'
W, H = 3200, 3560
img = Image.new('RGB', (W, H), '#FFFFFF'); d = ImageDraw.Draw(img)
def F(sz, bold=False): return ImageFont.truetype(str(FONTS / ('NotoSansKR-Bold.ttf' if bold else 'NotoSansKR-Regular.ttf')), sz)
INK, MUTED, OLIVE, RED, DARK, CREAM, PAPER = '#1F2023', '#6E737A', '#6B7A3E', '#9B3232', '#1F2023', '#ECE9E1', '#F6F4EF'


def text_c(x, y, s, f, fill=INK): d.text((x, y), s, font=f, fill=fill, anchor='mm')


def box(x, y, w, h, title, lines=(), kind='plain', badge=None, small=None, ts=36, ls=26, ss=22):
    fill, edge, tcol, lcol = {'plain': (CREAM, '#5A5E66', INK, INK), 'qa': (PAPER, OLIVE, INK, INK), 'run': (CREAM, RED, INK, INK),
                              'dark': (DARK, DARK, '#FFFFFF', '#E6E6E6'), 'doc': ('#FFFFFF', '#5A5E66', INK, INK)}[kind]
    d.rounded_rectangle([x, y, x + w, y + h], 22 if kind != 'doc' else 4, fill=fill, outline=edge, width=5 if kind in ('qa', 'run') else 3)
    if kind == 'doc': d.polygon([(x + w - 34, y), (x + w, y + 34), (x + w - 34, y + 34)], fill='#E2E2E2', outline=edge)
    ty = y + 46
    text_c(x + w / 2, ty, title, F(ts, True), tcol)
    for i, ln in enumerate(lines): text_c(x + w / 2, ty + 50 + i * 36, ln, F(ls), lcol)
    if small: text_c(x + w / 2, ty + (50 + len(lines) * 36 + 2 if lines else 42), small, F(ss), MUTED if kind != 'dark' else '#B8B8B8')
    if badge:
        bc = RED if kind == 'run' else OLIVE
        bw = d.textlength(badge, font=F(22, True)) + 36
        d.rounded_rectangle([x + 20, y + 16, x + 20 + bw, y + 52], 18, fill=bc); text_c(x + 20 + bw / 2, y + 34, badge, F(22, True), '#FFFFFF')


LABELS = []
def band(x, y, w, h, label):
    d.rounded_rectangle([x, y, x + w, y + h], 28, fill='#FBFAF7', outline='#C9C6BD', width=3)
    LABELS.append((x + 30, y + 34, label))   # 띠 이름은 맨 나중에 (지나가는 화살표가 이름 뒤로 가게)
def band_labels():
    for x, y, label in LABELS:
        tw = d.textlength(label, font=F(30, True))
        d.rectangle([x - 10, y - 22, x + tw + 10, y + 22], fill='#FBFAF7'); d.text((x, y), label, font=F(30, True), fill=INK, anchor='lm')


def arrow(pts, color='#5A5E66', dash=False, width=5, label=None, lpos=None):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if dash:
            L = max(abs(x2 - x1), abs(y2 - y1)); n = int(L // 18)
            for k in range(0, n, 2):
                a, b = k / max(1, n), min(1, (k + 1) / max(1, n))
                d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=color, width=width)
        else: d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    import math
    a = math.atan2(y2 - y1, x2 - x1); s = 22
    d.polygon([(x2, y2), (x2 - s * math.cos(a - 0.45), y2 - s * math.sin(a - 0.45)), (x2 - s * math.cos(a + 0.45), y2 - s * math.sin(a + 0.45))], fill=color)
    if label:
        lx, ly = lpos or ((x1 + x2) / 2, (y1 + y2) / 2)
        tw = d.textlength(label, font=F(24)); d.rectangle([lx - tw / 2 - 6, ly - 16, lx + tw / 2 + 6, ly + 16], fill='#FFFFFF')
        text_c(lx, ly, label, F(24), color if color != '#5A5E66' else MUTED)


# 제목
d.text((60, 50), '승급의 계단 에이전트 맵', font=F(64, True), fill=INK)
d.text((62, 132), 'v11 · 2026-12-02 · n8n Cloud(projectstairs) ↔ ngrok ↔ 에이전트 서버 :8766 (X-Stairs-Token) · Designer 오류 → 사람 검토 · 끊긴 응답 다시 시도', font=F(30), fill=MUTED)

# 입력
box(60, 200, 560, 160, '원본 리소스 데이터베이스', ['data/원본리소스_DB.json'], 'doc', small='스타일 · 배경 · 사운드 (Designer 전용)')
box(700, 200, 920, 160, '프로토 기획서 (Figma → docs/GDD.md)', ['00 비전 · 01 컨셉 · 02 스토리', '03 디자인 · 04 메카니즘 · 05 화면'], 'dark')
box(1700, 200, 680, 160, '컨셉 아트', ['data/concept/ 05-1 · 05-2 · 05-3 · 05-5'], 'doc', small='regions.json: 뽑을 영역')
box(2460, 200, 680, 160, '참고 영상 (컷신 그림체)', ['밤 사무실 · D-30 통보 · 창가의 뒷모습'], 'doc', small='청록 하늘 · 하얀 테두리 빛 실루엣')

# A 에이전트 파이프라인 (띠 420~1530)
band(40, 420, 1560, 1110, 'A. 에이전트 파이프라인 — stairs_agents (python -m stairs_agents run)')
box(470, 490, 330, 150, '⓪ Planner + QA', ['LangGraph: 영역 4 ∥ → 합치기', '→ QA → 사람 검토'], 'run', None, '금기 백업 docs/rules/RULES.*')
box(830, 490, 290, 150, '① Mechanics', ['→ mechanics.json'], 'plain', None, 'mechanics.py')
arrow([(800, 565), (830, 565)], RED)
# Designer 묶음
d.rounded_rectangle([70, 680, 1030, 1300], 26, fill='#F1EEE6', outline='#5A5E66', width=4)
bw_ = d.textlength('② 동시', font=F(22, True)) + 36
d.rounded_rectangle([90, 696, 90 + bw_, 732], 18, fill=OLIVE); text_c(90 + bw_ / 2, 714, '② 동시', F(22, True), '#FFFFFF')
text_c(550, 716, 'Designer (조율자)', F(36, True)); d.rounded_rectangle([770, 698, 1016, 734], 18, fill='#FFFFFF', outline=OLIVE, width=3); text_c(893, 716, 'PixelLab · MCP / REST', F(20, True), OLIVE); text_c(550, 760, 'designer.py — 사슬(지시 → 설계표 → 관문) → 승인 얼림 → Sprite ∥ Sounds → Animation → 마무리', F(21), MUTED)
for k, (t, ln, sm) in enumerate([('Sprite', '시트 · 배경 → PNG', 'designer_sprite.py'), ('Animation', '프레임 · fps', 'designer_animation.py'), ('Sounds', '음악 · 효과음', 'designer_sound.py'), ('마무리', '같은 몸 · 컷신 · 크기', 'finish_assets.py')]):
    box(90 + k * 232, 796, 222, 172, t, [ln], 'plain', small=sm, ts=30, ls=22, ss=18)
for k, (t, ln, sm) in enumerate([('Sprite QA', '현실의 사람', 'qa_sprite.py'), ('Animation QA', '관절 · 분리', 'qa_animation.py'), ('Sounds QA', '잘 들리나', 'qa_sound.py'), ('Ratio QA', '머리:몸 1:4 · 크기', 'qa_ratio.py')]):
    box(90 + k * 232, 992, 222, 172, t, [ln], 'qa', small=sm, ts=30, ls=22, ss=18)
    arrow([(201 + k * 232, 968), (201 + k * 232, 992)])
box(90, 1186, 920, 104, 'Designer QA (공통 규칙 + 하위 QA 묶음)', [], 'qa', small='qa_designer.py · 하위 QA 넷 · 고칠 점은 [스프라이트] · [애니메이션] · [사운드] 표시로', ss=19)
arrow([(550, 1164), (550, 1186)])
arrow([(1010, 1225), (1045, 1225), (1045, 740), (1030, 740)], OLIVE)
# Developer
box(1080, 690, 480, 200, 'Developer', ['index.html · game.js', 'sprite_definition.json'], 'plain', '② 동시', 'KEEP_DEV=1: 지금 코드 그대로 (developer.py)')
box(1080, 930, 480, 220, 'Developer QA', ['CONFIG 수치 · 조작 · 화면', '정의 계약 + Claude 코드 검토'], 'qa', 'QA', 'qa_developer.py')
box(80, 1330, 900, 160, 'Publisher', ['정의 맞추기 · 변환 · 연결 · Playwright · zip'], 'run', '③ 마지막', 'publisher.py · publisher_fill.py (빠진 것은 PixelLab 이전 파일로)')
box(1020, 1330, 540, 160, '화면 대조 QA', ['Publisher 화면 ↔ 컨셉 05'], 'qa', 'QA', 'qa_screens.py')
arrow([(1000, 360), (1000, 490)], label='04', lpos=(1040, 392)); arrow([(720, 360), (720, 490)], label='전체', lpos=(760, 392))
arrow([(820, 360), (820, 460), (440, 460), (440, 680)])
arrow([(1500, 360), (1500, 690)])
arrow([(340, 360), (340, 680)], dash=True)
arrow([(1120, 565), (1320, 565), (1320, 690)], label='규칙 · 수치', lpos=(1330, 620))
arrow([(1320, 890), (1320, 930)])
arrow([(1560, 1040), (1585, 1040), (1585, 790), (1560, 790)], OLIVE)
box(1080, 1176, 480, 124, '사람 검토', [], 'run', small='Human in the loop · n8n Wait 양식 (띠 E)')
arrow([(1010, 1238), (1080, 1238)], RED)
arrow([(550, 1300), (550, 1330)]); arrow([(1100, 1150), (900, 1330)])
arrow([(980, 1410), (1020, 1410)])
d.text((80, 1512), 'llm.py: Claude API · 재생 · 기록 · 끊긴 응답 다시 시도 · QA 고침 반복 최대 11번', font=F(22), fill=MUTED, anchor='lm')

# B Claude Code 세션 (띠 420~1530)
band(1640, 420, 1520, 1110, 'B. Claude Code 세션 — 웹 판을 이어 만든다')
box(1680, 490, 760, 170, '웹 게임 demo_api/', ['game.js · index.html · assets/', '32비트 시트 · 컷신 · 소리 · sprite_definition'], 'dark')
box(1680, 700, 760, 200, '스프라이트 tools/sprites', ['src16 → fix_arms → upgrade32 → edge_close', 'Unity Tools~: puppet · upgrade16 · make_obstacles'], 'plain', small='관절 각도로 그리는 인형 (puppet.py)')
box(1680, 940, 760, 160, '컷신 tools/cutscenes', ['make_cutscenes.py · make_cs_sounds.py'], 'plain', small='대본 CUTSCENES (game.js)')
box(1680, 1140, 760, 160, '소리 tools/sounds', ['master_sfx.py: 박 강조 · 배음 · 크기 · 찢어짐 방지'], 'plain', small='원본 src/ → demo_api/assets (Unity Tools~: make_sounds.py)')
box(1680, 1340, 760, 170, '눈으로 보는 갤러리', ['cs_gallery.py · hazard_gallery.py', '?cs=…&csfreeze=1 · ?demo=<장면>'], 'plain')
box(2480, 490, 640, 810, '서브에이전트 (.claude/agents)', [], 'qa')
groups = [('Designer 묶음', ['stairs-designer (조율자)', 'designer-sprite · designer-animation', 'designer-sound']),
          ('Designer QA 묶음', ['stairs-designer-qa', 'sprite-qa · animation-qa · sound-qa', '(Ratio QA는 규칙만: qa_ratio.py)']),
          ('파이프라인', ['stairs-planner · planner-qa (계획 · 사람 검토)', 'stairs-mechanics · developer', 'developer-qa · publisher · pipeline']),
          ('문서', ['stairs-docs-factcheck (README 사실 확인)'])]
y = 600
for g, lines in groups:
    text_c(2800, y, g, F(28, True)); y += 42
    for ln in lines: text_c(2800, y, ln, F(23)); y += 34
    y += 30
box(2480, 1340, 640, 170, '플레이테스트 · 시뮬레이션', ['tools/playtest.py · tools/sim_spec.py'], 'plain')
arrow([(950, 1490), (950, 1555), (1620, 1555), (1620, 575), (1680, 575)], label='PoC 기반', lpos=(1290, 1555))
arrow([(2060, 700), (2060, 660)]); arrow([(2060, 940), (2060, 900)])
arrow([(2800, 360), (2800, 395), (2460, 395), (2460, 1020), (2440, 1020)], dash=True, label='그림체', lpos=(2630, 395))
arrow([(2480, 575), (2440, 575)], OLIVE, dash=True)

# C QA (띠 1600~2090)
band(40, 1600, 3120, 490, 'C. QA — python tools/qa/run_all.py (하나라도 문제면 종료 코드 1)')
rows_ = [[('움직임 · 상호작용', 'qa_physics.js'), ('스프라이트 픽셀', 'sprite_qa.py'), ('애니메이션 흔들림', 'anim_qa.py'), ('팔 · 손 해부학', 'anatomy_qa.py'), ('컷신 대본', 'cutscene_qa.js')],
         [('Sprite QA (현실)', 'sprite_real_qa.py'), ('Animation QA (관절)', 'joint_qa.py'), ('Sounds QA (소리)', 'sound_qa.py'), ('README 사실', 'doc_factcheck.py'), ('단위 테스트', 'pytest tests/')],
         [('Developer QA 규칙', 'qa_developer.py'), ('Designer QA 규칙', 'qa_designer.py'), ('Publisher 동작 확인', 'Playwright'), ('화면 대조 QA', 'qa_screens.py'), ('Unity EditMode', 'ParityTests (Unity 판)')]]
for r, row in enumerate(rows_):
    for i, (t, s2) in enumerate(row):
        box(80 + i * 612, 1670 + r * 135, 580, 115, t, [], 'qa', small=s2)
arrow([(2060, 1510), (2060, 1670)], label='검사', lpos=(2110, 1580))

# D Unity 판 (띠 2140~2630)
DY = 340
band(40, 1800 + DY, 3120, 490, 'D. Unity 판 — unity 브랜치 unity/StairsOfPromotion · Unity 판 저장소')
box(80, 1870 + DY, 560, 170, 'WebReference/', ['웹 판 demo_api 사본'], 'doc', small='고치지 않고 기준으로만')
box(720, 1870 + DY, 620, 170, '웹 사건 기록', ['web_expect.js → WebRuns.txt'], 'plain', small='10판 + 장면 4개')
box(1420, 1870 + DY, 660, 170, 'Core (규칙)', ['RunSimulation · StairLayout', 'StairsConfig · Mulberry32'], 'plain')
box(2160, 1870 + DY, 520, 170, 'ParityTests', ['WebRuns와 프레임 단위로'], 'qa', 'QA', 'EditMode 14개')
box(80, 2080 + DY, 560, 180, '가져오기 · 빌드', ['StairsAssetImporter'], 'plain', small='Stairs 메뉴 · 명령줄 빌드')
box(720, 2080 + DY, 620, 180, '컷신 대본 옮기기', ['gen_cs_data.py', '→ CutsceneData.cs'], 'plain')
box(1420, 2080 + DY, 660, 180, 'Game (화면 · 입력 · 소리)', ['GameController (+Cutscenes)', 'WebCanvas · AudioDirector · SpriteCatalog'], 'plain')
box(2160, 2080 + DY, 520, 180, '화면 맞대기', ['PlaytestDriver ↔ web_shots.py'], 'qa', 'QA', '같은 seed · 같은 순간')
box(2760, 1870 + DY, 360, 390, 'Windows', ['실행 파일', 'PlayNow_Windows/', '+ zip'], 'run', small='subtree → 저장소')
arrow([(640, 1955 + DY), (720, 1955 + DY)]); arrow([(1340, 1955 + DY), (1420, 1955 + DY)], dash=True); arrow([(2080, 1955 + DY), (2160, 1955 + DY)])
arrow([(640, 2010 + DY), (680, 2010 + DY), (680, 2170 + DY), (720, 2170 + DY)], label='대본', lpos=(680, 2060 + DY))
arrow([(1340, 2170 + DY), (1420, 2170 + DY)]); arrow([(2080, 2170 + DY), (2160, 2170 + DY)])
arrow([(360, 2260 + DY), (360, 2280 + DY), (1750, 2280 + DY), (1750, 2260 + DY)], dash=True, label='에셋 · 씬', lpos=(1050, 2280 + DY))
arrow([(2080, 2060 + DY), (2760, 2060 + DY)])

# 결과
box(380, 2340 + DY, 1100, 130, 'PC 웹 브라우저 게임', ['demo_api/index.html (보통 · 무한 · 연습 · 컷신)'], 'dark')
box(1720, 2340 + DY, 1100, 130, 'Windows 게임 (웹 판과 같은 규칙 · 화면 · 그림 · 소리)', ['PlayNow_Windows/StairsOfPromotion.exe'], 'dark')
arrow([(2940, 2260 + DY), (2940, 2310 + DY), (2270, 2310 + DY), (2270, 2340 + DY)])

# E n8n 에이전트 그래프 (띠 2860~3250)
band(40, 2860, 3120, 540, 'E. n8n 워크플로 — tools/n8n/stairs_design_loop.json ← stairs_agents/graph.py (n8n이 노드 하나씩 · Planner · Designer 안은 LangGraph)')
def sbox(x, y, w, h, title, small=None, kind='plain'):
    fill, edge = {'plain': (CREAM, '#5A5E66'), 'qa': (PAPER, OLIVE), 'run': ('#FBEAEA', RED), 'dark': (DARK, DARK)}[kind]
    d.rounded_rectangle([x, y, x + w, y + h], 16, fill=fill, outline=edge, width=5 if kind in ('qa', 'run') else 3)
    tc = '#FFFFFF' if kind == 'dark' else INK
    text_c(x + w / 2, y + (h / 2 - 12 if small else h / 2), title, F(26, True), tc)
    if small: text_c(x + w / 2, y + h / 2 + 22, small, F(19), '#B8B8B8' if kind == 'dark' else MUTED)
Y1, Y2, YM, BH = 2958, 3112, 3035, 96
sbox(70, YM, 230, BH, '시작', '양식 · 웹훅', 'dark'); sbox(320, YM, 150, BH, 'init', 'run_id'); sbox(490, YM, 150, BH, 'Planner', 'PLAN · RULES', 'run'); sbox(660, YM, 150, BH, 'Mechanics', '/node/…')
sbox(880, Y1, 260, BH, 'Developer', 'KEEP_DEV: 코드 유지'); sbox(1170, Y1, 260, BH, 'Developer QA', None, 'qa'); sbox(1460, Y1, 260, BH, '개발 판정', 'Switch: 통과 · 다시')
sbox(880, Y2, 260, BH, 'Designer', '오류면 → 사람 검토'); sbox(1170, Y2, 260, BH, 'Designer QA', '+ 하위 QA 넷', 'qa')
sbox(1460, Y2, 230, BH, '사람에게 알림', '서명된 양식 주소'); sbox(1720, Y2, 290, BH, '사람 검토 (Wait)', '검토 화면 · 양식', 'run')
sbox(2040, Y2, 250, BH, '사람의 결정', '승인 · 다시 · 중단')
sbox(2340, YM, 190, BH, '합류', 'Merge'); sbox(2560, YM, 210, BH, 'Publisher', None, 'run'); sbox(2800, YM, 200, BH, '화면 대조', None, 'qa'); sbox(3030, YM, 110, BH, '끝', None, 'dark')
arrow([(300, YM + 50), (320, YM + 50)]); arrow([(470, YM + 50), (490, YM + 50)])
arrow([(810, YM + 50), (835, YM + 50), (835, Y1 + 50), (880, Y1 + 50)]); arrow([(835, YM + 50), (835, Y2 + 50), (880, Y2 + 50)])
for xa, xb, yy in ((1140, 1170, Y1), (1430, 1460, Y1), (1140, 1170, Y2), (1430, 1460, Y2), (1690, 1720, Y2), (2010, 2040, Y2)):
    arrow([(xa, yy + 50), (xb, yy + 50)])
arrow([(1720, Y1 + 50), (2300, Y1 + 50), (2300, YM + 35), (2340, YM + 35)], label='통과', lpos=(2010, Y1 + 50))
arrow([(1590, Y1), (1590, Y1 - 22), (1010, Y1 - 22), (1010, Y1)], OLIVE, label='다시 (자동)', lpos=(1300, Y1 - 22))
arrow([(2290, Y2 + 50), (2310, Y2 + 50), (2310, YM + 65), (2340, YM + 65)], RED, label='승인', lpos=(2310, Y2 + 10))
arrow([(2165, Y2 + BH), (2165, Y2 + BH + 26), (1010, Y2 + BH + 26), (1010, Y2 + BH)], RED, label='고쳐서 다시 (사람의 고칠 점 → 그 에셋만)', lpos=(1590, Y2 + BH + 26))
arrow([(2530, YM + 50), (2560, YM + 50)]); arrow([(2770, YM + 50), (2800, YM + 50)]); arrow([(3000, YM + 50), (3030, YM + 50)])
arrow([(2290, Y2 + 80), (3085, Y2 + 80), (3085, YM + BH)], '#5A5E66', dash=True, label='중단', lpos=(2700, Y2 + 80))

# 계획 루프 (사람이 들어감)
Y3 = 3250
sbox(320, Y3, 150, BH, 'Planner QA', '규칙 · 순서', 'qa'); sbox(490, Y3, 150, BH, '계획 검토', 'Wait 양식', 'run'); sbox(660, Y3, 150, BH, '계획 결정', '승인·다시·중단')
arrow([(530, YM + BH), (530, YM + BH + 40), (395, YM + BH + 40), (395, Y3)])
arrow([(470, Y3 + 50), (490, Y3 + 50)]); arrow([(640, Y3 + 50), (660, Y3 + 50)])
arrow([(780, Y3), (780, YM + BH)], RED, label='승인', lpos=(780, Y3 - 30))
arrow([(690, Y3), (690, YM + BH + 70), (610, YM + BH + 70), (610, YM + BH)], RED, label='다시', lpos=(650, YM + BH + 70))
arrow([(810, Y3 + 50), (1010, Y3 + 50)], '#5A5E66', dash=True, label='중단 → 끝', lpos=(910, Y3 + 50))
# Claude Code ↔ n8n (MCP)
sbox(1180, Y3, 420, BH, 'MCP 서버  /mcp/stairs', 'stairs_mcp.json · Claude Code ↔ n8n', 'qa')
d.text((1630, Y3 + 30), 'start_run · get_status · submit_plan_review · submit_design_review', font=F(22), fill=INK, anchor='lm')
d.text((1630, Y3 + 66), '(.mcp.json의 n8n → 시작 웹훅 · /status · /submit)', font=F(20), fill=MUTED, anchor='lm')
# n8n Cloud 사본 (동료가 보고 고친다)
sbox(2440, Y3, 700, BH, 'n8n Cloud  projectstairs', '같은 워크플로 → ngrok → 에이전트 서버 :8766 (X-Stairs-Token)', 'run')

# 범례
lx, ly = 60, 3440
items = [('#5A5E66', False, '산출물 전달 · 입력'), ('#5A5E66', True, '참조 · 사본'), (OLIVE, False, 'QA 고칠 점 → 다시'), (OLIVE, True, '서브에이전트 검토')]
for i, (c, dash, lab) in enumerate(items):
    x0 = lx + i * 760
    arrow([(x0, ly + 20), (x0 + 120, ly + 20)], c, dash)
    d.text((x0 + 140, ly + 20), lab, font=F(26), fill=INK, anchor='lm')
d.text((lx, ly + 62), '실행 순서: ⓪ Planner(영역 4개 동시 → 합치기 → docs/PLAN.md) → Planner QA → 계획 사람 검토 → ① Mechanics → ② (Designer: 설계표 사슬[지시 → 설계표 → 관문 → 고쳐 쓰기] → 승인 얼림 → Sprite ∥ Sounds → Animation → 마무리', font=F(23), fill=MUTED, anchor='lm')
d.text((lx, ly + 98), '    → Designer QA(+ Ratio QA, Designer 오류면 그 오류) → 사람 검토) ∥ (Developer[KEEP_DEV=1이면 지금 코드] → Developer QA) → ③ Publisher(정의 맞추기 · 빠진 것 채우기) → 화면 대조 QA.  Unity 판은 웹 판과 테스트로 맞댄다 (띠 D).', font=F(23), fill=MUTED, anchor='lm')
band_labels()
OUT.parent.mkdir(parents=True, exist_ok=True); img.save(OUT); print('saved', OUT, img.size)
