# n8n 워크플로 — 에이전트 그래프 (디자인 루프에 Human in the loop)

`stairs_design_loop.json`은 `stairs_agents/graph.py`(맨 위 상태 그래프)를 n8n으로 옮긴 것이다. n8n은 노드를 하나씩 부르고, Planner와 Designer 설계표 사슬은 그 노드 안에서 LangGraph 그래프로 돈다. 그래프를 고치면 다시 만든다.

```powershell
python tools/n8n/build_workflow.py            # stairs_design_loop.json 다시 만들기 (--agent-url 로 에이전트 서버 주소)
python tools/n8n/build_workflow.py --check    # JSON이 지금 그래프와 같은지
```

## 흐름

```
시작 양식 / 시작 웹훅 → 준비(init) → Planner(계획 → docs/PLAN.md, 게임플레이 메카닉 · 캐릭터 디자인 · 스토리보드 변경은 거절) → Planner QA → 계획 검토 알림 → **계획 사람 검토(Wait: 승인 / 고쳐서 다시 짜기 ↺ Planner / 중단)** → Mechanics ─┬─ Developer → Developer QA → 개발 판정 ─(다시)→ Developer
                                                │                              └(통과)→ 합류
                                                └─ Designer (Sprite ∥ Sounds → Animation) → Designer QA (+ Sprite · Animation · Sounds QA)
                                                   → 사람에게 알림 → 사람 검토 (Wait: 양식) → 사람 검토 반영 → 사람의 결정
                                                        ├ 승인              → 합류 → Publisher → 화면 대조 QA → 끝
                                                        ├ 고쳐서 다시 만들기 → Designer (사람의 고칠 점 + QA 고칠 점)
                                                        └ 중단              → 끝
```

- 노드마다 에이전트 서버의 `POST /node/<이름>`을 부른다. 본문은 state(JSON), 응답은 새 state.
- **사람 검토**: Designer QA가 끝나면 워크플로가 멈추고, 사람이 양식을 내야 이어 간다.
  - 양식: 미리보기(시트·QA 요약), 결정(승인 / 고쳐서 다시 만들기 / 중단), 스프라이트·애니메이션·사운드 고칠 점(한 줄에 `에셋 이름: 문제`), QA 고칠 점도 함께 보내기.
  - 사람의 고칠 점은 `[스프라이트]`·`[애니메이션]`·`[사운드]` 표시로 Designer의 하위 에이전트에게 가고, 그 에셋만 다시 만든다 (PixelLab이면 그 에셋만 새로 생성).
  - 양식 주소는 n8n이 서명하므로(`$execution.resumeFormUrl`), "사람에게 알림" 노드가 에이전트 서버에 알린다 → 검토 화면 `http://127.0.0.1:8765/review`의 **결정 양식 열기**. Slack·메일 노드를 이 뒤에 이어도 된다.
  - 최대 반복(`max_rounds`, 1~11)을 다 쓰면 고쳐서 다시를 골라도 끝난다.
- 개발 루프는 사람 없이 Developer QA 판정으로 되풀이한다.

## 돌리기

1. 에이전트 서버 (이 저장소에서):
   ```powershell
   python -m stairs_agents serve --port 8765                        # Claude API (ANTHROPIC_API_KEY)
   python -m stairs_agents serve --port 8765 --replay replay_api    # API 키 없이
   python -m stairs_agents serve --port 8765 --art pixellab         # Designer가 PixelLab으로 (PIXELLAB_API_TOKEN)
   ```
2. n8n (2.x, Node.js 24): `npx n8n` → http://localhost:5678 에서 워크플로 가져오기(`stairs_design_loop.json`) → 게시(Publish).
   명령줄: `n8n import:workflow --input=tools/n8n/stairs_design_loop.json` 다음 `n8n publish:workflow --id=stairsDesignLoop01`.
   그래프를 고친 뒤에는 `build_workflow.py` → 다시 가져오기 → 다시 게시 (가져오면 게시가 풀린다). 게시 직후 몇 초는 웹훅이 404일 수 있다.
3. 시작: n8n의 **시작 양식**(최대 반복, 요청, Publisher 동작 확인) 또는
   ```powershell
   Invoke-RestMethod -Method Post -Uri http://localhost:5678/webhook/stairs-start -ContentType 'application/json; charset=utf-8' -Body '{"max_rounds":3,"publisher_test":false,"request":"이번에 할 일"}'
   ```
   `request`는 Planner에게 주는 사람의 요청이다. 금기를 바꾸라는 요청은 거절된다.
4. **계획 사람 검토** (첫 번째 멈춤): 에이전트 서버 로그에 "계획 사람 검토를 기다림"과 양식 주소가 찍힌다. 검토 화면 http://127.0.0.1:8765/plan (할 일 표 · Planner QA · **결정 양식 열기**).
   - 승인 → Mechanics로. '뺄 일'에 id를 적으면(`T4, T6`) 그 일을 빼고 간다.
   - 고쳐서 다시 짜기 → Planner가 '계획 고칠 점'(+ Planner QA 고칠 점)으로 다시 짜고, Planner QA를 거쳐 **다시 이 양식에서 멈춘다** (계획 루프). 최대 반복을 다 쓰면 끝.
   - 중단 → 끝 (아무것도 만들지 않는다).
5. **디자인 사람 검토** (두 번째 멈춤): "사람 검토를 기다림", 검토 화면 http://127.0.0.1:8765/review. 승인 → 합류 → Publisher, 고쳐서 다시 만들기 → Designer (디자인 루프), 중단 → 끝.
6. 결과: `output/graph_runs/<run_id>.json` (`planning.history`에 계획 검토의 결정과 고칠 점), n8n의 Executions 목록.

### Claude Code ↔ n8n (MCP)

`stairs_mcp.json`(같은 `build_workflow.py`가 만든다)은 **MCP Server Trigger** 워크플로다. Claude Code가 MCP로 붙어 실행을 시작하고, 상태를 보고, 사람 검토를 낸다.

| MCP 도구 | 하는 일 | 부르는 곳 |
|---|---|---|
| `start_run` (request, max_rounds, publisher_test) | 실행 시작 → 계획 사람 검토에서 멈춤 | n8n `POST /webhook/stairs-start` |
| `get_status` | 지나온 노드, 기다리는 검토(plan / design / 없음), 계획 할 일, QA 판정 | 에이전트 서버 `GET /status` |
| `submit_plan_review` (decision, notes, drop) | 계획 검토: approve · revise · stop | 에이전트 서버 `POST /submit/plan` → 서명된 n8n 양식 |
| `submit_design_review` (decision, sprite, animation, sound) | 디자인 검토: approve · revise · stop | 에이전트 서버 `POST /submit/design` → 서명된 n8n 양식 |

금기는 그대로다: 계획 고칠 점도 Planner 규칙 검사와 Planner QA를 거친다.

1. n8n에 가져와 게시: `n8n import:workflow --input=tools/n8n/stairs_mcp.json` → `n8n publish:workflow --id=stairsMcp01` (또는 화면에서 Import → Publish).
2. 에이전트 서버를 켠다 (`python -m stairs_agents serve --port 8765 ...`).
3. Claude Code: 저장소의 `.mcp.json`에 `n8n` 서버(`http://localhost:5678/mcp/stairs`)가 있다. 이 폴더에서 Claude Code를 새로 열면 프로젝트 MCP 서버를 허용할지 묻는다 → 허용. 확인: `claude mcp list`. 도구 이름은 `mcp__n8n__start_run` 등.
4. Claude Code에게 "n8n으로 계획을 돌려" 같이 말하면 start_run → get_status → (사람의 결정을 받아) submit_plan_review … 순서로 쓴다.

인증은 없다 (localhost 전용). 다른 컴퓨터에서 열리게 하려면 MCP Server Trigger의 Authentication을 Bearer로 바꾸고 `.mcp.json`에 `headers`를 더한다.

### n8n에서 워크플로 그림(맵) 보기

1. http://localhost:5678 를 열고 n8n 계정으로 로그인한다 (처음이면 소유자 계정을 만든다).
2. 왼쪽 **Overview**(또는 Personal)에서 **승급의 계단 — 에이전트 그래프 (계획 · 디자인 루프 Human in the loop)** 를 연다. 바로 가기: http://localhost:5678/workflow/stairsDesignLoop01
3. 위쪽 **Editor** 탭이 캔버스다. 왼쪽 위 init → Planner → Planner QA → 계획 사람 검토 → 계획 결정 → Mechanics, 그 오른쪽에 개발 갈래(위)와 디자인 갈래(아래), 합류 → Publisher → 화면 대조 QA → 끝. 캔버스 아래 **Fit view**(또는 `Shift+1`)로 전체를 본다.
4. 노드를 두 번 누르면 설정(부르는 주소 `/node/<이름>`, 양식 칸)과 마지막 실행의 입력·출력 JSON이 보인다. 노드의 메모(notes)에 하는 일이 적혀 있다.
5. **Executions** 탭: 실행마다 어느 노드까지 갔는지 캔버스에 칠해져 보인다. 기다리는 실행은 "Waiting" — 사람 검토 양식에서 멈춘 것이다.
6. 오른쪽 위 **Published**가 켜져 있어야 시작 양식 · 웹훅이 동작한다.

양식을 브라우저 없이 내기 (시험 · 서버):
```powershell
python tools/n8n/submit_form.py <에이전트 서버 로그> plan "고쳐서 다시 짜기" --notes "T2에 걷기 프레임도"
python tools/n8n/submit_form.py <에이전트 서버 로그> plan 승인 --drop "T4"
python tools/n8n/submit_form.py <에이전트 서버 로그> design 승인
```
에이전트 서버 로그는 `python -m stairs_agents serve ... *> agent_server.log` 로 남긴다. 한국어 값은 UTF-8로 보내야 한다 (Git Bash의 curl은 한국어 인자가 깨진다 — 이 도구를 쓴다).

n8n 없이 같은 그래프: `python -m stairs_agents graph --replay replay_api` (사람 검토는 명령줄에서 묻는다, `--auto-approve`면 승인).
