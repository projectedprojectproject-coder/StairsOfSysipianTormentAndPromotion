# 에이전트 계획 (Planner)

> `python -m stairs_agents planner`가 만든다. 원본은 `output/plan/plan.json`, Figma 파일 `oL362BLnqxu3MMFoKvalBw`의 '에이전트 계획' 페이지에 같은 내용이 있다.

**목표**: 기획서(GDD) 그대로, 결과물의 품질과 검사를 지킨다

## 바꿀 수 없는 것 (규칙)

- **gameplay_mechanics** — 게임플레이 메카닉 — 조작·판정·수치(남은 일수·하트·점수·콤보·속도·타이밍)·위협 종류와 나오는 층·레벨 진행·승급 조건·모드 규칙 (기획서 04, mechanics.json, game.js CONFIG)
- **character_design** — 캐릭터 디자인 — 사람의 생김새·체형(4~5등신)·민얼굴·머리 모양·정장 색과 직급 색·옷차림 (기획서 03 캐릭터 디자인)
- **storyboard** — 스토리보드 — 이야기·줄거리·컷신 대본(장면 순서·자막·카메라·인트로/시작/엔딩 흐름) (기획서 02 스토리, game.js CUTSCENES)

이것을 건드리는 일은 계획에 넣지 않는다 (아래 '거절한 일'). 기획서·mechanics.json·CUTSCENES를 그대로 따르는 일은 괜찮다.

## Mechanics

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T1 | mechanics.json을 기획서 04와 대조 | 기획서 값과 다른 곳이 있으면 보고만 한다 (값은 기획서가 정한 것) | validate() 문제 0건 | - | qa |

## Designer › Sprite

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T2 | 깨진 스프라이트 프레임 다시 그리기 | QA가 잘림·이음매로 지적한 프레임만, 지금 디자인(민얼굴·직급 정장 색) 그대로 | sprite_real_qa · anatomy_qa 통과 | - | art_quality |

## Designer › Animation

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T3 | 프레임 튐·관절 분리 점검 | 동작 이름과 프레임 수는 sprite_definition.json 그대로 | anim_qa · joint_qa 통과 | T2 | animation_quality |

## Designer › Sounds

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T4 | 효과음이 음악에 묻히지 않는지 점검 | 소리의 역할(어떤 일에 나는 소리)은 그대로, 크기·구별만 | sound_qa 통과 | - | sound_quality |

## Developer

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T5 | 기획서와 다르게 동작하는 버그 고침 | Developer QA가 지적한 것만, CONFIG 수치는 mechanics.json 그대로 | Developer QA pass · qa_physics 통과 | T1 | bugfix |

## Publisher

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T6 | 동작 확인 후 웹 판 묶기 | Playwright 9개 항목 | 동작 확인 통과, zip 생성 | T3, T4, T5 | build |

## QA

| ID | 할 일 | 내용 | 끝나는 조건 | 먼저 | 영역 |
|---|---|---|---|---|---|
| T7 | 전체 QA (run_all) | python tools/qa/run_all.py | 문제 0개 | T6 | qa |

## 검토

- Planner QA 판정: revise · 사람의 결정: approve (1번째 계획)
