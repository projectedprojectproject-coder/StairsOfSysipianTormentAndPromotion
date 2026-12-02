# 코드 생성 기준 (Code Generation Criteria)

Developer가 game.js를 만들 때, 그리고 리팩토링 하네스가 game.js를 고칠 때 따르는 기준이다.
모든 항목은 **코드로 잰다** (`stairs_agents/codegen_metrics.py`, `stairs_agents/behavior_check.py`). 사람의 감에 기대는 항목은 두지 않는다.

## 기준표

| ID | 기준 | 재는 법 | 심각도 |
|---|---|---|---|
| C1 | **단일 파일, 외부 의존 없음** — `import`·`require`·`fetch`·`eval`·`new Function`·외부 주소를 쓰지 않는다. `file://`로 열어도 돈다 | 정규식 | high |
| C2 | **수치는 CONFIG 한곳** — 규칙 함수(update·try·spawn·hurt·promote·endRun·pick·bot·apply …) 안에 이름 없는 숫자를 3개 이상 두지 않는다. 0·1·2·-1·0.5·60·100·1000은 예외 | 규칙 함수 본문의 숫자 개수 | mid |
| C3 | **함수는 짧게** — 80줄 이하. 150줄을 넘으면 high | 함수 시작~끝 줄 수 | mid / high |
| C4 | **중첩은 얕게** — 함수 안 중괄호 중첩 6단 이하 (일찍 돌려주기, 보조 함수) | 최대 중첩 깊이 | mid |
| C5 | **같은 코드를 되풀이하지 않는다** — 같은 4줄 묶음이 두 번 나오면 공통 함수로 | 정규화한 4줄 창 비교 | mid |
| C6 | **한 줄은 220자 이하** (10줄까지는 봐준다) | 줄 길이 | low |
| C7 | **시험 훅 유지** — `window.__stairs`의 키를 빼지 않는다 (Publisher·플레이테스트가 읽음) | 키 목록 비교 | high |
| C8 | **화면·키 계약 유지** — 화면 5종 문자열, ArrowLeft/Right·KeyQ/E·Escape·Enter | Developer QA | high |
| C9 | **주석은 한국어로, 왜를 적는다** — 결정 날짜·근거(기획서 번호, PoC 결정)를 남긴다 | Claude 코드 검토 | low |
| C10 | **동작이 같다 (리팩토링 전용)** — 같은 시드·같은 입력·고정 프레임에서 `window.__stairs` 상태가 한 프레임도 다르지 않다 | `behavior_check.py` 시나리오 3개 | high |

## 리팩토링 하네스 (한 번)

```
developer → developer_qa → refactor → refactor_qa → join → publisher
```

1. **refactor** — `codegen_metrics.py`로 game.js를 재고, mid·high 위반이 있으면 위반 목록과 이 기준표를 Claude에 주어 리팩토링한 game.js를 받는다. 위반이 없으면 건너뛴다.
2. **refactor_qa** — 세 가지를 모두 통과해야 리팩토링본을 쓴다. 하나라도 틀리면 **리팩토링 전 코드를 그대로 둔다** (되돌림).
   - 기준 벌점이 늘지 않았다, 새 high 위반이 없다, 시험 훅 키가 그대로다 (`codegen_metrics.compare`)
   - 문법이 맞다 (`node --check`)
   - 동작이 같다 (C10, 시나리오 `bot`·`idle`·`keys`)
3. 결과는 `output/refactor/refactor_report.json`·`.md`에 남는다 (전후 측정값, 받아들였는지, 되돌린 이유).

## 리팩토링에서 하지 않는 것 (금기와 같음)

- 게임플레이 메카닉(수치·판정·위협·레벨 진행·점수·모드), 캐릭터 디자인, 스토리보드·컷신을 바꾸지 않는다 (`plan_rules.py` 금기)
- 기능을 더하거나 빼지 않는다. 버그를 고치는 것도 리팩토링이 아니다 (동작이 바뀌면 C10에서 되돌려진다)
- CONFIG 값의 **숫자**를 바꾸지 않는다. 이름 없는 숫자를 CONFIG로 **옮기는 것**은 한다 (값은 그대로)
