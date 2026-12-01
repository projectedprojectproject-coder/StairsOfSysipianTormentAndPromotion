# n8n 워크플로 — 에이전트 그래프 (디자인 루프에 Human in the loop)

`stairs_design_loop.json`은 `stairs_agents/graph.py`(LangGraph 꼴 상태 그래프)를 n8n으로 옮긴 것이다. 그래프를 고치면 다시 만든다.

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
3. 시작: n8n의 **시작 양식**(최대 반복, Publisher 동작 확인) 또는
   ```powershell
   Invoke-RestMethod -Method Post -Uri http://localhost:5678/webhook/stairs-start -ContentType 'application/json' -Body '{"max_rounds":3,"publisher_test":false}'
   ```
4. 에이전트 서버 로그의 "사람 검토를 기다림"이나 검토 화면에서 양식을 열어 결정한다. 결과: `output/graph_runs/<run_id>.json`.

n8n 없이 같은 그래프: `python -m stairs_agents graph --replay replay_api` (사람 검토는 명령줄에서 묻는다, `--auto-approve`면 승인).
