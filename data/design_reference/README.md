# 디자인 레퍼런스 시트

Designer QA 체커가 "레퍼런스 기준으로 설정할 컨셉아트가 없다"고 지적한 부분을 메우기 위해,
**현재 게임에서 실제로 쓰이는 스프라이트(`demo/assets/*.png`)를 원본으로** PixelLab을 통해
각 인물·물건을 따로 한 장씩 정리한 참고 시트입니다.

**주의: 이 폴더의 이미지는 게임에 바로 쓰이는 완성 에셋이 아니라, 기획(디자인) 쪽에서 QA 비교
기준으로 쓰라고 정리한 레퍼런스입니다.** 실제 게임 스프라이트는 Designer 에이전트가
`prompts/designer_sprites.md` 규칙에 따라 별도로 생성합니다.

## characters/ — 인물 8방향 턴어라운드

플레이어 5개 직급 변체 + 라이벌 + 커뮤터, 각 인물당 한 장에 8방향(남→남동→동→동북→북→북서→서→남서)을 나열.

| 파일 | 내용 |
|---|---|
| `player_sawon_8dir.png` | 사원 (entry-level) |
| `player_daeri_8dir.png` | 대리 (assistant manager) |
| `player_gwajang_8dir.png` | 과장 (manager) |
| `player_gandbu_8dir.png` | 간부 (director) |
| `player_CEO_8dir.png` | CEO |
| `rival_8dir.png` | 경쟁 사원 (rival) |
| `commuter_8dir.png` | 거리의 직장인 (commuter) |

### 주인공(사원) 새 화풍 제안 (논의 중, 확정 아님)

| 파일 | 내용 |
|---|---|
| `player_protagonist_concept_v2_8dir.png` | 주인공 사원, 완전 평시야(side) 턴어라운드, 더 디테일한 묘사(피곤한 표정·구겨진 셔츠) |
| `player_protagonist_concept_v2_source_ref.webp` | 위 시트의 원본 참고 이미지 (게임디자인팀이 제공) |

기존 `player_sawon_8dir.png`를 대체하는 게 아니라, 더 사실적/디테일한 화풍으로 가면 어떨지 논의하기
위한 **대안 제안**입니다. PixelLab v3 + 참고 이미지 모드로 생성(완전 평면 측면 시점, 톱다운 각도 없음).
팀에서 이 화풍으로 갈지, 기존 화풍을 유지할지 결정 후 다른 직급 캐릭터도 통일할지 정해야 합니다.

## items/ — 도구·소품 단품

| 파일 | 내용 |
|---|---|
| `proj_document.png` | 날아오는 서류 |
| `proj_clipboard.png` | 결재판 |
| `proj_phone.png` | 전화기 |
| `proj_monitor.png` | 떨어지는 모니터 |
| `proj_coffee.png` | 커피 (막으면 안 되는 것) |
| `proj_suitcase.png` | 서류가방 (닫힘) |
| `proj_suitcase_open.png` | 서류가방 (열림) |
| `prop_cooler.png` | 정수기 |
| `prop_boxes.png` | 상자 |
| `prop_plant.png` | 화분 |
| `prop_cabinet.png` | 서류장 |

## stairs/ — 층별 계단 타일 (구역당 한 장, tile/riser/cracked/wet 4종 포함)

| 파일 | 층수 | 구역 |
|---|---|---|
| `zone1_partition_office.png` | 1–20층 | 파티션 사무실 |
| `zone2_open_office.png` | 21–40층 | 개방형 오피스 |
| `zone3_meeting_room.png` | 41–60층 | 텅 빈 회의실 |
| `zone4_executive_floor.png` | 61–80층 | 임원층 |
| `zone5_ceo_office.png` | 81–100층 | CEO실 (유일한 따뜻한 조명) |

생성 방법: 현재 게임 스프라이트(`demo/assets/*.png`)에서 낱장을 잘라 PixelLab에
img2img 참조로 넣어 선 정리/턴어라운드만 새로 뽑았습니다 (구도·색·실루엣은 원본 그대로 유지).

## backgrounds/ — 층별 배경 컨셉아트 (인물 없는 순수 배경, 구역당 한 장)

03 디자인 컨셉의 아트 스타일·팔레트(#5A5F66·#8A9A5B·#A13D3D·#1E1F22·#E8E6DF)를 기준으로
TapNow(seedream-5-lite)로 새로 그린 참고 배경. 게임 내 실제 `bg_zone*.png`와는 별개로,
QA가 배경 분위기를 비교할 기준으로 쓴다.

| 파일 | 층수 | 구역 |
|---|---|---|
| `zone1_partition_office.png` | 1–20층 | 파티션 사무실 |
| `zone2_open_office.png` | 21–40층 | 개방형 오피스 |
| `zone3_meeting_room.png` | 41–60층 | 텅 빈 회의실 |
| `zone4_executive_floor.png` | 61–80층 | 임원층 |
| `zone5_ceo_office.png` | 81–100층 | CEO실 (유일한 따뜻한 조명) |
