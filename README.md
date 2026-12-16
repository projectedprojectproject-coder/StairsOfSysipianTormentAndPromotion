# 승급의 계단

회사 빌딩의 계단을 오르는 웹 브라우저 게임입니다. "구조조정까지 남은 일수"가 바닥나기 전에 계단을 오르고, 날아오는 업무와 계단의 장애물을 막거나 피하며 100층까지 오릅니다.

## 하기

`demo_api/index.html`을 Chrome·Edge 등 브라우저로 엽니다 (설치·서버 필요 없음). 소리는 첫 키 입력이나 클릭 뒤부터 납니다.

| 조작 | |
|---|---|
| ← → | 다음 계단 방향으로 한 칸 오르기 (거꾸로 칸에서는 반대 키) |
| Z · C | 왼쪽 · 오른쪽 막기(패링) — 종이비행기 편대는 누르고 있기 |
| Esc | 일시정지 · 뒤로 |
| 방향키 · Enter · Space · 마우스 | 메뉴 고르기 · 결정 |
| Enter · Esc · Space · 클릭 | 컷신 건너뛰기 |

오르기·막기·일시정지 키는 설정(톱니바퀴) › **키 변경**에서 바꿀 수 있고, 바꾼 키는 그 브라우저에 기억됩니다. Esc는 늘 일시정지·뒤로입니다. 소리 크기는 50%로 시작합니다 (설정에서 조절).

## 게임

- **보통 모드 (업무 시작)**: 1층에서 100층까지. 판을 시작할 때마다 짧은 시작 컷신, 100층에 오르면 엔딩 컷신 뒤 결과 화면
- **무한 모드**: 날아오는 장애물·카메라 플래시는 1층, 계단 장애물은 2~6층, 상사의 눈은 61층에서 나온다. 끝없이 오르며 최고 층을 따로 기록
- **인턴십**: 장애물 · 계단 장애물마다 과제 20개를 직접 해 보는 튜토리얼. 계단 없는 밝은 사무실 복도의 평평한 바닥에서 좌우로만 움직이고, 계단 장애물 칸은 그 과제에만 나온다. 막기 과제는 완벽 막기 3번(커피는 막지 않고 3잔 보내기), 걷기·계단 장애물 과제는 정한 칸까지 가면 통과 (상사의 비꼬는 소개, 맞으면 한마디와 팁을 듣고 다시, 게임 오버 없음, 이어 하기). 일시정지 메뉴에서 과제를 건너뛸 수 있음
- **"일 안 하세요?"**: 보통·무한 모드에서 오르지도 막지도 않고 2초면 머리 위 말풍선, 3초면 하트 -1 (오르거나 막으면 다시 셈. 상사의 눈, 다음 칸이 젖은 칸·사라지는 칸일 때는 세지 않음)
- **결과 화면**: 다시 하기 · 기록 공유(이미지 저장) · 로비로
- **컷신**: 켤 때 인트로 (야근 → "구조조정까지 D-30" 통보 → 분노 → 창가에서 꼭대기를 노려봄 → 제목), 새 판 시작, 100층 엔딩 (CEO 책상 위 버튼을 누름 → 빌딩 폭발 → 책상에서 깨어남)
- **장애물 보기**: 설정(톱니바퀴) → 장애물 · 보기, 또는 조작법 화면에서. 24장면을 실제 규칙으로 보여 주며 맞는 키를 맞는 순간에 누른다

### 장애물

| 막는 것 | 결재판, 경쟁 사원, 모니터, 전화기, 서류, 포스트잇(여러 번), 서류가방, 스테이플러(되돌아옴), 종이비행기 편대(누르고 있기), 편지 3연발(박자에 맞춰), 튀어 내려오는 의자(가만히 서서 막기) |
|---|---|
| 막으면 안 되는 것 | 커피 |
| 계단 | 금 간 계단(오래 서 있으면 무너짐), 젖은 계단(전기가 흐를 때 감전), 내려가는 에스컬레이터, 사라지는 칸, 거꾸로 칸 |
| 그 밖 | 상사의 눈(레이저가 지나갈 때 오르면 들킴), 카메라 플래시(눈부심만) |

- 경쟁 사원도 계단 장애물을 겪습니다: 사라지는 칸·전기 앞에서 기다리고, 금 간 칸·젖은 칸에서 떨어지거나 감전되며, 상사의 눈 레이저가 지나갈 때 움직이면 들켜서 실격됩니다
- 즉사 장애물은 위험할 때 또렷하게 보입니다: 전기는 번개와 불꽃(흐르기 직전 노란 테두리), 금 간 칸은 붉은 금이 퍼짐, 사라지는 칸은 직전 번쩍임과 없어진 뒤 붉은 점선

### 그림과 소리

- 스프라이트는 4배 밀도(`pixel_scale` 4)의 32비트 느낌 픽셀 아트, 컷신은 2배 밀도 픽셀 아트
- 사람(주인공 5직급 · 경쟁 사원 · 로비 직원)은 PixelLab으로 그린 사무직 사원의 동작을 줄마다 정장 색으로 칠한 것
- 사람은 모두 불특정 다수라 민얼굴(눈·코·입·귀 없음)로 그린다: 주인공 · 경쟁 사원 · 로비 직원 · 거리의 직장인 · 컷신 주인공
- 주인공의 막기는 조금 과장되게: 다리를 넓게 벌려 막는 쪽으로 몸을 기울이며 한 팔을 멀리 뻗고, 막기에 성공하면 몸이 크게 밀린다
- 게임 스프라이트(사람·장애물)는 한 단계 거칠게: 그림 픽셀 = 시트 2x2. 장애물(서류·결재판·전화기·모니터·커피·서류가방·의자·편지·스테이플러·종이비행기·포스트잇)도 PixelLab으로 다시 그림
- 컷신은 더 곱게: 주인공·통보 종이·버튼·누르는 손은 4배 밀도(같은 화면 크기에 픽셀이 두 배)
- 효과음은 장애물마다 다르고, 음악은 20층 구간마다 바뀝니다

### URL 매개변수

`?seed=7` 난수 고정 · `?bot=1` 자동 플레이 · `?mute=1` 소리 끔 · `?nointro=1` 인트로 건너뜀 ·
`?demo=<장면 id>` 장애물 보기 장면 바로 열기 · `?cs=<intro|runstart|ending>&cst=<초>&csfreeze=1` 컷신의 한 순간에 멈춤 (QA용)

## 폴더

| 폴더 | 내용 |
|---|---|
| `demo_api/` | 게임 (`index.html`, `game.js`, `assets/`) |
| `tools/qa/` | QA 검사기 — `python tools/qa/run_all.py` 로 모두: 움직임·상호작용, 스프라이트, 애니메이션, 팔·손 해부학, 컷신 대본, 현실의 사람·물건(`sprite_real_qa.py`), 관절 뒤틀림·분리(`joint_qa.py`), 소리가 잘 들리는지(`sound_qa.py`), README 사실(`doc_factcheck.py`), 단위 테스트, 에이전트 QA(Developer·Designer·Publisher 동작 확인·화면 대조). 장애물 갤러리 `hazard_gallery.py` |
| `tools/sprites/` | 예전 PixelLab 스프라이트 단계(`pixellab_people.py` · `pixellab_obstacles.py`, 결과 `pixellab/`). 지금 게임 그림은 Designer(`stairs_agents`)와 승인해 얼린 `data/approved/files`가 만든다 |
| `tools/cutscenes/` | 컷신 그림·소리 만들기, 컷신 갤러리 |
| `tools/sounds/` | 효과음 마스터링 `master_sfx.py`: 원본(`src/`) → 박 강조·300Hz 위 배음·크기 맞춤·찢어짐 방지 → `demo_api/assets` |
| `stairs_agents/`, `prompts/`, `.claude/agents/` | 게임을 만드는 에이전트 파이프라인 (Planner, Mechanics, Designer — 하위 Sprite·Animation·Sounds, Developer, Publisher와 각각의 QA — Sprite QA·Animation QA·Sounds QA 포함). `python -m stairs_agents run --replay replay_api` |
| `tools/n8n/` | 에이전트 그래프(`stairs_agents/graph.py` — n8n이 노드 하나씩 부르는 맨 위 그래프. Planner와 Designer 설계표 사슬은 노드 안에서 LangGraph `langgraph` 그래프로 돈다)의 n8n 워크플로 `stairs_design_loop.json` — 디자인 루프에 사람 검토(Human in the loop). 에이전트 서버 `python -m stairs_agents serve` |
| `.mcp.json` | PixelLab MCP 서버(`pixellab`) — Designer 하위 에이전트(Sprite·Animation·Sounds)가 그림·동작·소리를 PixelLab으로 다시 만든다 (토큰 `PIXELLAB_API_TOKEN`). n8n MCP 서버(`n8n`, `http://localhost:5678/mcp/stairs`) — Claude Code가 n8n 실행을 시작하고 사람 검토를 낸다 (`tools/n8n/stairs_mcp.json`) |
| `docs/` | 기획서(`GDD.md`), 에셋 목록 등 |
| `agent_map/` | 에이전트 맵(지금: `승급의계단_에이전트맵_v11.png`, 그리기 `tools/agent_map_png.py`), 에이전트별 코드·빌드 그림 |
| `tests/` | 단위 테스트 (`python -m pytest tests`) |

준비: Python 3.10 이상, `pip install -r requirements.txt`, `playwright install chromium`, ffmpeg(소리 변환), Node.js(검사기).

### PixelLab과 n8n (에이전트 파이프라인)

- **PixelLab으로 다시 만들기**: `python -m stairs_agents designer --art pixellab` — Sprite(사람 캐릭터·물건·배경) ∥ Sounds(효과음·음악) → Animation(동작 프레임, 시트로 묶기). 설계표는 LangGraph 사슬(prompt chaining, `DesignerAgent.plan_graph`)로 만든다: 고칠 점 → 영어 그림 지시(`prompts/designer_pixellab_notes.md`) → 설계표(`designer_pixellab.md`) → 코드 관문(`pixellab_plan.gate_plan`: 민얼굴 말 · Z축 말 · 그림 속 글자 · 한글 · 2000자) → 걸린 에셋만 고쳐 쓰기(`designer_pixellab_fix.md`). 고칠 점 원문은 PixelLab 설명에 붙이지 않는다. 경쟁 사원 · 행인은 주인공의 PixelLab 캐릭터를 그대로 움직이고 정장 색만 바꾼다(`stairs_agents/recolour.py`, 디자인 통일). 참고 그림 `data/reference/<시트>_<동작>.png`는 PixelLab 시작 그림이 되고, 사람이 승인한 에셋은 `data/approved/plan.json`으로 얼려 같은 그림을 다시 쓴다. 터져 열린 서류가방은 닫힌 서류가방 그림에서 만든다. 마지막으로 `stairs_agents/finish_assets.py`가 승인된 파일(`data/approved/files/` — 예전 로고, ←·→·Q·E 버튼 아이콘)을 그대로 쓰고, 계단·장애물·사람·소품을 PixelLab 이전 그림(`data/reference/pre_pixellab`, `unity-port-standalone` 브랜치의 WebReference 사본)의 게임 속 크기에 맞추고, 장애물에 기울인 둘째 프레임을 더하고, 효과음 음높이를 낮춘다(길이·박 위치 그대로). **Ratio QA**(`stairs_agents/qa_ratio.py`, `python -m stairs_agents qa-ratio`)가 사람의 머리:몸(PR #5 디자인 참고 시트의 비율, 약 3.5등신)과 물건의 게임 속 크기 · 주인공과의 비율을 PixelLab 이전과 비교해 검사한다(Designer QA의 하위 QA). 컷신 그림(cs_*)은 `stairs_agents/designer_cutscene.py`가 PixelLab 이전 컷신 그림을 시작 그림으로 PixelLab에서 다시 그린다(구도 · 이야기 줄기는 그대로). 게임 코드는 Unity 판의 웹 사본(`unity-port-standalone` 브랜치 WebReference)을 쓰고, Publisher(`stairs_agents/publisher_fill.py`)가 Designer 시트를 그 밀도(pixel_scale 4)로 키우고, 빠진 동작은 비슷한 동작으로, Designer가 아직 만들지 않는 것(장애물 · 직원 그림, 일부 효과음)은 PixelLab 이전 파일로 채운다. Planner의 계획에는 사람의 요청이 함께 들어가 모든 에이전트가 읽는다. PR #5 디자인 참고 시트(`data/design_reference`, `stairs_agents/design_reference.py`): 사람 · 물건 · 소품 · 계단은 그대로 따르고(물건 · 계단은 `data/reference/`에 잘라 PixelLab 시작 그림으로, 사람은 설계표를 쓰는 Claude와 Designer QA에게 그림으로 보여 주고 키를 맞춘다), 배경은 분위기만 참고한다. 결과는 `replay_pixellab/`에 저장해 같은 요청은 다시 보내지 않는다. 생성은 PixelLab 계정의 크레딧을 쓴다 (한꺼번에 다시 만들면 요청 128개). PixelLab 소리를 쓸 수 없는 계정이면 합성으로 만든다.
- **Claude Code 세션**: `.mcp.json`의 PixelLab MCP 도구(`mcp__pixellab__*`)를 Designer 하위 에이전트가 쓴다.
- **Planner (맨 앞)**: `python -m stairs_agents planner [--request "..."]` — 이번에 에이전트마다 할 일을 정리해 (LangGraph 그래프 `PlannerAgent.graph`: 영역 넷 — Mechanics · Designer · Developer · Publisher와 QA — 의 초안을 `Send`로 동시에 짜고, 합친 뒤 순서는 코드가 맞춘다) `output/plan/plan.json`, `docs/PLAN.md`, Figma 기획서 파일의 에이전트 계획 페이지(올리기 스크립트 `output/plan/figma_plan.js`, 서브에이전트 `stairs-planner`)에 둔다. Mechanics·Designer·Developer는 요청에 자기 할 일을 붙여 읽는다. **규칙: 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없다** (구체적인 금기 목록 `plan_rules.TABOOS` — docs/PLAN.md와 Figma 페이지의 금기 상자, 그리고 Figma에서 읽은 계획에도 늘 붙는다. Figma를 못 읽을 때의 백업: `docs/rules/RULES.txt` · `.docx` · `.xlsx`, `python -m stairs_agents rules [--check]`) — 이것을 바꾸는 일은 `stairs_agents/plan_rules.py`가 계획에서 빼고 거절 목록에 남긴다. 계획은 **Planner QA**(`python -m stairs_agents qa-planner`: 규칙 · 짜임 · 순서 · 끝나는 조건 · 지난 QA 문제)가 보고, 그 뒤 **사람이 끼어들어** 승인 · 고쳐서 다시 짜기 · 중단을 고른다(뺄 일도 고를 수 있다). 사람의 고칠 점도 규칙을 넘지 못한다. n8n 그래프에서는 init → Planner → Planner QA → 계획 사람 검토 → Mechanics, n8n 없이 `python -m stairs_agents graph [--answers 답.json]`.
- **n8n 디자인 루프**: `tools/n8n/README.md` — Designer QA 뒤에 사람이 검토 화면(동작 미리보기·소리·QA 문제)을 보고 승인 / 고쳐서 다시 만들기 / 중단을 고른다. n8n 없이: `python -m stairs_agents graph`.

## Unity 판

같은 게임의 Unity 판은 이 저장소의 `unity/StairsOfPromotion/`(main · `unity` 브랜치 모두)과 [Unity 판 저장소](https://github.com/projectedprojectproject-coder/StairsofSisipiantormentandpromotionunityport)에 있습니다. 규칙·화면·그림·소리가 웹과 같고, `PlayNow_Windows/StairsOfPromotion.exe`로 바로 할 수 있습니다.
