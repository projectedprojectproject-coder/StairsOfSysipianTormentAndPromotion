# 승급의 계단 — n8n 에이전트 그래프

[English](README.md) · **한국어** · [中文](README.zh.md)

`stairs_design_loop.json`은 승급의 계단 에이전트 파이프라인을 n8n 워크플로로 옮긴 것이다.

```
시작 → 준비 → Planner → Planner QA → 계획 사람 검토 ─┬ 승인 → Mechanics ─┬ Developer → Developer QA → 다시 또는 통과 ─┐
                ↑                                    ├ 고쳐서 다시 ↺ Planner └ Designer → Designer QA → 디자인 사람 검토 ──┤
                └────────────────────────────────────┘ 중단 → 끝            ├ 승인 → 합류 → Publisher → 화면 대조 QA → 끝
                                                                             ├ 고쳐서 다시 만들기 ↺ Designer
                                                                             └ 중단 → 끝
```

사람을 기다리는 곳은 두 군데다: **계획 사람 검토**와 **디자인 사람 검토**. 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드는 바꿀 수 없고, Planner는 그것을 바꾸는 일을 거절한다.

## 이 폴더에 있는 것

- `n8n_map.html`: 브라우저로 연다. 워크플로를 한 걸음씩 돌려 보고(검토 두 곳에서 결정을 기다린다) 에이전트 맵을 본다. 영어 · 한국어 · 중국어, 인터넷 없이도 열린다.
- `agent_map_v10.png`: 전체 에이전트 맵 (v10).
- `stairs_design_loop.json`: n8n에 가져올 워크플로.

## n8n에서 보기

보기만 하는 데는 n8n만 있으면 된다. 시작하기 전에는 아무것도 돌지 않는다.

1. **n8n 준비** (셋 중 하나):
   - Node.js 20 이상: `npx n8n`
   - Docker: `docker run -it --rm -p 5678:5678 docker.n8n.io/n8nio/n8n`
   - 또는 https://n8n.io 의 n8n Cloud 계정
2. **n8n 열기.** 내 컴퓨터에 깔았으면 http://localhost:5678. 처음이면 소유자 계정을 만들라고 한다 (내 컴퓨터에만 남는다).
3. **파일 가져오기.**
   - **Create workflow**(또는 **+** → Workflow)를 누른다.
   - 오른쪽 위 **⋯** 메뉴 → **Import from File…** → `stairs_design_loop.json`을 고른다.
   - 또는 파일을 메모장으로 열어 전부 복사하고, 빈 캔버스를 누른 뒤 **Ctrl+V** (Mac은 **Cmd+V**).
   - 명령줄: `n8n import:workflow --input=stairs_design_loop.json`
4. **전체 보기.** **Shift+1** 또는 캔버스 아래 **Fit view**.
   - 왼쪽 위: 시작, 준비, Planner, Planner QA, 계획 검토 루프.
   - 가운데: Mechanics, 그 오른쪽에 개발 갈래(위)와 디자인 갈래(아래).
   - 오른쪽: 합류, Publisher, 화면 대조 QA, 끝.
5. **노드 안 보기.** 노드를 두 번 누르면 부르는 주소(`/node/<이름>`), 검토 양식의 칸, 메모(notes)가 보인다. 메모에 그 단계가 하는 일이 적혀 있다.

## 돌려 보기 (선택)

노드마다 프로젝트의 에이전트 서버를 부르므로, 돌리려면 프로젝트 저장소가 있어야 한다.

1. 저장소에서: `python -m stairs_agents serve --port 8765 --replay replay_api` (API 키 없이).
2. n8n 오른쪽 위 **Published**를 켠다.
3. **시작 양식**으로 시작하거나 `POST http://localhost:5678/webhook/stairs-start` 에 `{"max_rounds":3,"request":"…"}`.
4. 검토마다 멈춘다. http://127.0.0.1:8765/plan (계획 검토) 또는 http://127.0.0.1:8765/review (디자인 검토)에서 **결정 양식 열기**.

에이전트 서버가 없으면 노드가 "connection refused"로 실패한다. 그림 보기는 그래도 된다.

프로젝트 저장소에서는 `python tools/n8n/export_map.py`가 이 폴더를 만든다 (JSON은 `tools/n8n/stairs_design_loop.json`의 사본).
