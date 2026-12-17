(function () {
'use strict';

/* =====================================================================
 * CONFIG - 모든 수치는 여기에 모은다.
 * "기획서 초안" = 기획서 04 주요 수치에 있는 값 (초안)
 * "기획서 미정" = 기획서에 수치가 없어 임시로 정한 값
 * ===================================================================== */
const CONFIG = {
  // ---- 기획서 초안 (04 주요 수치) ----
  maxHearts: 3,            // 하트 3
  maxDays: 30,             // 남은 일수 최대 30일
  startDays: 30,           // 시작 D-30 (05-2 요소 2)
  dayDuration: 0.33,       // 1일 = 약 0.33초
  stepDays: 1,             // 계단 1칸 +1일
  parryDays: 1.5,          // 패링 성공 +1.5일
  idleWarn: 2.0,           // 결정(2026-12-15): 보통·무한 모드에서 이만큼(초) 오르지도 막지도 않으면 "일 안 하세요?"
  idleLimit: 3.0,          // 결정(2026-12-15): 이만큼(초)이면 하트 -1 (근무 태만), 다시 처음부터 센다
  parryWindow: 0.20,       // 패링 판정 0.20초
  parryPerfect: 0.035,     // 결정(2026-11-25): 판정 창 한가운데에서 이만큼(초, 약 2프레임) 안에 막으면 '완벽' (새 막기 소리). 그 밖은 예전 막기 소리
  warnTime: 1.0,           // 공격 예고 1.0초 전 표시 (서류 비행 시간과 같음)
  promoteFloors: [20, 40, 60, 80], // 승급 심사 층. 20·40·60층은 승급 뒤 계속 오른다 (결정 2026-11-20: PoC 1~80층)
  practiceFloor: 11,       // 결정(2026-11-20): 연습 모드에서 서 있는 층 (층 바닥 위, 계단을 오르지 않는다)
  practiceDiff: 0.5,       // 기획서 미정: 연습 모드 공격 간격의 난이도 (구간 가운데 값)
  endlessRampFloors: 60,   // 기획서 미정: 무한 모드에서 난이도가 끝까지 오르는 층 수
  finalFloor: 100,         // 결정(2026-11-20): 80층에서 CEO로 승급한 뒤 100층(CEO실)에 오르면 PoC 마무리
  crackFromFloor: 21,      // 결정(2026-11-20): 21층부터 금 간 계단
  crackShare: 0.16,        // 기획서 미정: 금 간 계단 비율 (층이 바뀌는 칸은 빼고)
  crackTime: 1.5,          // 결정: 금 간 계단에 이만큼(초) 서 있으면 무너져 바로 구조조정
  wetFromFloor: 30,        // 결정(2026-11-25): 30층부터 젖은 계단(WET HAZARD). 물 위에 전선이 올라 있다
  wetShare: 0.14,          // 기획서 미정: 젖은 계단 비율 (층이 바뀌는 칸, 금 간 칸은 빼고)
  shockPeriod: 3.0,        // 결정: 전기가 흐르는 주기(초)
  shockTime: 0.5,          // 기획서 미정: 한 번 흐르는 시간(초). 이때 젖은 칸에 있으면 바로 구조조정
  shockWarn: 0.6,          // 기획서 미정: 흐르기 전 불꽃이 튀는 예고 시간(초)
  flashFromFloor: 61,      // 결정(2026-11-20): 61층부터 카메라 플래시. 막을 수 없지만 피해도 없다 (눈부심만)
  flashGap: 3.5,           // 기획서 미정: 플래시 평균 간격(초, ±40%)
  flashTime: 0.28,         // 기획서 미정: 플래시가 번쩍이는 시간(초)
  suitcaseFromFloor: 71,   // 결정(2026-11-20): 71층부터 서류가방. 전화기처럼 아래에서 솟다가 도중에 터져 서류·결재판이 쏟아진다
  weightSuitcase: 0.6,     // 기획서 미정
  // ---- 새 장애물 (2026-11-25)
  staplerFromFloor: 15,    // 결정: 15층부터 스테이플러. 막으면 부메랑처럼 반대쪽에서 돌아와 한 번 더 막아야 한다
  weightStapler: 0.6,      // 기획서 미정
  staplerReturn: 0.9,      // 기획서 미정: 막은 뒤 반대쪽에서 돌아와 맞기까지(초)
  airplaneFromFloor: 20,   // 결정: 20층부터 종이비행기 편대. 날아오는 쪽 막기 키를 꾹 누르고 있어야 한다
  weightAirplane: 0.5,     // 기획서 미정
  airplaneCount: 4,        // 기획서 미정: 한 편대의 비행기 수
  airplaneGap: 0.1,        // 결정(2026-11-25): 비행기 사이 간격(초). 바짝 붙은 편대. 누르고 있어야 하는 시간 = (수-1) x 간격
  envelopeFromFloor: 25,   // 결정(2026-11-25): 25층부터 편지 3연발. 같은 쪽에서 박자에 맞춰 날아오는 편지를 한 장씩 막는다
  weightEnvelope: 0.6,     // 기획서 미정
  envelopeCount: 3,        // 결정: 세 장
  envelopeGap: 0.4,        // 기획서 미정: 편지 사이 박자(초). 판정 0.2초 + 재입력 대기 0.15초보다 길어야 세 번 누를 수 있다
  chairFromFloor: 30,      // 결정(2026-11-25): 30층부터 튀어 내려오는 의자. 위 계단에서 두 칸씩 튀며 내려온다
  weightChair: 0.6,        // 기획서 미정
  chairHop: 0.34,          // 결정(2026-11-25): 의자가 두 칸을 한 번에 튀는 시간(초). 생길 때 플레이어 칸 6칸 위에서 출발해 세 번째에 그 칸에 내려앉는다
  reverseFromFloor: 35,    // 기획서 미정: 35층부터 거꾸로 칸. 그 칸에서는 반대쪽 화살표를 눌러야 오른다
  reverseShare: 0.10,      // 기획서 미정: 거꾸로 칸 비율 (층이 바뀌는 칸, 다른 계단 장애물 칸은 빼고)
  escalatorFromFloor: 20,  // 결정: 20층부터 내려가는 에스컬레이터 칸. 가만히 서 있으면 한 칸씩 밀려 내려간다
  escalatorShare: 0.12,    // 기획서 미정: 에스컬레이터 칸 비율 (층이 바뀌는 칸, 금 간·젖은 칸은 빼고)
  escalatorPush: 0.6,      // 기획서 미정: 이만큼(초) 서 있으면 한 칸 밀린다
  vanishFromFloor: 41,     // 기획서 미정: 41층부터 사라지는 칸
  vanishShare: 0.10,       // 기획서 미정: 사라지는 칸 비율 (층이 바뀌는 칸, 다른 장애물 칸은 빼고)
  vanishShow: 5.0,         // 결정: 5초 동안 있다가
  vanishHide: 1.0,         // 결정: 1초 동안 없어진다 (모든 사라지는 칸이 같은 박자)
  vanishWarn: 1.0,         // 기획서 미정: 없어지기 전 깜박이는 시간(초)
  gazeFromFloor: 61,       // 결정: 61층부터(보통·무한) 상사의 눈. 멀리서 쏜 빨간 레이저가 화면을 위에서 아래로 훑을 때 오르면 하트 -1
  gazeWarn: 5.0,           // 결정: 훑기 전 5초 예고 (화면이 붉어지고 위쪽 끝에 레이저가 차오름, 숫자). 눈은 보이지 않는다
  gazeSweep: 0.6,          // 결정(2026-11-25): 0.6초 만에 화면 위 끝에서 아래 끝까지 쓸어내린다 (순식간에 훑는 감시 레이저)
  gazeRest: 6.0,           // 기획서 미정: 다음 예고까지 쉬는 시간(초)
  gazeWidth: 40,           // 기획서 미정: 레이저 띠의 두께(px). 띠가 플레이어 몸(28px)에 걸쳐 있는 동안 오르면 들킨다
  rivalCrackTime: 0.8,     // 기획서 미정: 경쟁 사원이 금 간 칸에 이만큼(초) 서 있으면 무너져 떨어진다 (플레이어보다 무겁다)
  rivalVanishWait: 0.5,    // 기획서 미정: 경쟁 사원은 사라지기까지 이만큼(초)도 안 남은 칸에는 올라서지 않고 기다린다
  suitcaseBurst: 0.1,      // 결정: 도착 몇 초 전에 터지는지. 판정 창(도착 전 0.2초)의 한가운데 = 터지는 순간
  coffeeFromFloor: 11,     // 결정(2026-11-20): 11층부터 커피. 결재판처럼 날아오지만 막으면 안 된다(막으면 하트 -1, 그냥 두면 지나감)
  weightCoffee: 0.5,       // 기획서 미정
  stickyFromFloor: 61,     // 결정(2026-11-20): 61층부터 포스트잇. 막으면 튕겨 나갔다 돌아와 1~5번 막아야 없어진다
  weightSticky: 0.6,       // 기획서 미정
  stickyMax: 5,            // 결정: 포스트잇을 막아야 하는 최대 횟수 (색: 분홍 5, 파랑 4, 초록 3, 노랑 2, 흰색 1)
  promoteHeal: 1,          // 승급 시 하트 1 회복
  floorHeal: 1,            // 플레이테스트 반영: 새 층에 오를 때마다 하트 1 회복 (최대 maxHearts)

  // ---- 기획서 미정 ----
  stairsPerFloor: 6,       // 기획서 미정: 한 층당 계단 수
  comboPerMult: 3,         // 기획서 미정: 점수 배수가 한 단계 오르는 연속 패링 횟수 (결정 2026-11-20: COMBO는 연속 패링 횟수)
  maxMult: 10,             // 결정(2026-11-20): 점수 배수 최대 ×10
  stepPoints: 10,          // 기획서 미정: 계단 1칸 점수 (콤보 배수 적용)
  parryPoints: 50,         // 기획서 미정: 패링 성공 점수 (콤보 배수 적용)
  floorPoints: 100,        // 기획서 미정: 층 도달 점수 (콤보 배수 적용)
  drainStart: 1.0,         // 기획서 미정: 1층 일수 감소 배속
  normalTileShare: 0.71,  // 결정(2026-12-03): 보통 모드의 계단 장애물 칸(금 간 · 젖은 · 에스컬레이터 · 사라지는 · 거꾸로)을 모두 합쳐 25% 줄인다 (1~100층 194칸 → 145칸, 종류끼리 겹치지 않게 빼는 순서 때문에 비율은 0.71)
  normalAttackEase: 1.15, // 결정(2026-12-03): 보통 모드를 조금 쉽게 — 공격 평균 간격 ×1.15
  attackRate: 0.75,       // 결정(2026-12-14): 날아오는 장애물을 모든 모드에서 25% 줄인다 — 공격 횟수 ×0.75 (평균 간격 ÷0.75)
  normalDrainEnd: 1.2,    // 결정(2026-12-03): 보통 모드 구간 끝 일수 감소 배속 (무한 · 연습은 drainEnd)
  drainEnd: 1.35,          // 기획서 미정: 구간(20층) 끝 일수 감소 배속 (구간마다 1층 값부터 다시 증가)
  attackIntervalStart: 2.4,// 기획서 미정: 구간 첫 층 공격 평균 간격(초)
  attackIntervalEnd: 1.1,  // 기획서 미정: 구간 끝 층 공격 평균 간격(초)
  attackJitter: 0.2,       // 기획서 미정: 간격 무작위 폭(±비율)
  minAttackGap: 0.8,       // 기획서 미정: 공격 도착 사이 최소 간격(초)
  firstAttackDelay: 3.0,   // 기획서 미정: 첫 공격까지 유예(초). 튜토리얼 대신 숨 돌릴 시간
  parryCooldown: 0.15,     // 기획서 미정: 패링 종료 후 재입력 대기(연타 방지)
  tenseFloor: 11,          // 기획서 미정: bgm_loop -> bgm_loop_tense(불협화음) 전환 층
  stairRunMax: 4,          // 기획서 미정: 같은 방향 계단 최대 연속 수
  stairKeepProb: 0.5,      // 기획서 미정: 같은 방향이 이어질 확률
  endDelay: 1.0,           // 기획서 미정: 종료 연출 후 결과 화면까지(초)
  botStepInterval: 0.19,   // bot=1 자동 이동 간격(초)
  botParryLead: 0.10,      // bot=1 도착 몇 초 전에 패링을 누를지

  // ---- 표현 ----
  stepW: 22,               // 계단 한 칸의 가로 이동(px)
  stepH: 12,               // 계단 한 칸의 세로 이동(px)
  showRivalCameo: true,    // 05-3 요소 5 경쟁 사원 장식: 경쟁 사원이 공격하기 전 층(rivalFromFloor 미만)에서만 배치
  rivalFromFloor: 11,      // 결정(2026-11-19): 기획서상 21층 위협인 경쟁 사원을 PoC 11층부터 미리 등장
  rivalShare: 0.4,         // 기획서 미정: 11층부터 공격 중 경쟁 사원 비율
  rivalWalk: 0.6,          // 기획서 미정: 화면 끝에서 층 바닥을 걸어 들어오는 시간(초). 이후 예고 1.0초 뒤 근접 공격
  rivalLeap: 0.3,          // 기획서 미정: 공격 직전 층 바닥에서 플레이어 칸으로 뛰어오르는 시간(초)
  phoneFromFloor: 31,      // 결정(2026-11-20): 31층부터 전화기. 화면 아래에서 솟아 포물선으로 날아온다
  paperFromFloor: 41,      // 결정(2026-11-20): 41층부터 서류. 머리 위로 넘어가 반대쪽에서 맞는다
  weightRival: 0.7,        // 기획서 미정: 공격 종류 비중 (결재판 1 기준)
  weightPhone: 0.6,        // 기획서 미정
  weightPaper: 0.6,        // 기획서 미정
  monitorFromFloor: 21,    // 결정(2026-11-20): 21층부터 컴퓨터 모니터. 위층 창이 깨지며 플레이어 옆으로 떨어진다
  weightMonitor: 0.6,      // 기획서 미정
  monitorAngle: 70,        // 결정(2026-11-20): 모니터가 떨어지는 사선의 각도(수평에서, 도)
  flickerTime: 0.6,        // 결정(2026-11-20): 모니터 예고. 형광등이 깜박이는 시간(초), 그 뒤 유리가 깨지며 1.0초 동안 떨어진다
  // 패링 타이밍 소리: [소리 ID, 도착 몇 초 전에 틀지]. 각 소리의 박(두 번째 딱·"헤이!"·두 번째 벨·종이 접는 소리)이
  // 판정 창(도착 전 0.2초)의 한가운데, 곧 도착 0.1초 전에 오도록 박 위치 + 0.1초 앞에서 튼다 (결정 2026-11-20)
  cues: { clipboard: ['sfx_cue_clipboard', 0.40], rival: ['sfx_cue_rival', 0.145], stapler: ['sfx_cue_stapler', 0.40], airplane: ['sfx_cue_airplane', 0.35], chair: ['sfx_cue_chair', 0.40],
          phone: ['sfx_phone_ring', 0.50], paper: ['sfx_cue_paper', 0.35],
          coffee: ['sfx_cue_coffee', 0.135], sticky: ['sfx_cue_sticky', 0.40],
          suitcase: ['sfx_cue_suitcase', 0.46] },   // 서류가방: "똑, 똑, 펑!"의 펑(0.36초)이 터지는 순간   // 커피: 높은 "헤이!"(막지 말라는 신호)
  rivalSpeed: 240,         // 기획서 미정: 경쟁 사원이 층 바닥을 걷는 속도(px/초)
  rivalClimb: 10,          // 기획서 미정: 경쟁 사원이 계단을 따라 오르는 속도(칸/초). 플레이어보다 빠르다
  commuters: 5,            // 기획서 미정: 타이틀 거리를 걷는 사원 수 (05-1 요소 4)
  bgmVolume: 0.45,
  ambVolume: 0.15,         // 환경음은 낮은 볼륨 (03)
  sfxVolume: 0.8,
  rankNames: ['사원', '대리', '과장', '간부', 'CEO'],
  zoneNames: ['파티션 사무실', '개방형 오피스', '텅 빈 회의실', '임원층', 'CEO실'],
};

// 구조조정 결과 화면의 팁: 마지막으로 하트를 잃은 원인(장애물 종류, 발판, 금 간 계단, 일수)에 맞춰 하나를 보여 준다
const TIPS = {   // 사람이 정함 (2026-12-03): 상사 · 인사팀의 수동공격적 말투로, 알려 주는 내용은 그대로
    clipboard: "결재판은 두 번째 \"딱\"에 막는 거, 다들 아시던데요",
    stapler: "스테이플러는 돌아와요. 반대쪽도 막아 주셔야죠",
    airplane: "비행기 편대는 그쪽 키 꾹 누르고 계시면 되는데요",
    envelope: "편지는 세 장이에요. 한 장 막고 끝난 줄 아셨어요?",
    chair: "의자는 내 칸에 내려앉을 때 막으면 돼요. 쉬운 거예요",
    reverse: "보라색 칸은 반대 화살표예요. 색까지 칠해 드렸잖아요",
    vanish: "깜박이면 기다렸다 건너세요. 1초면 다시 생겨요",
    gaze: "레이저 지나갈 땐 가만히 계세요. 눈치 좀 보시고요",
    rival: "경쟁 사원은 올라온 쪽 키로 막으세요. 뒤도 좀 보시고",
    coffee: "커피는 막지 마세요. 그냥 보내 드리면 돼요, 그냥",
    monitor: "형광등 깜박이면 1초 뒤 모니터예요. 말씀드렸을 텐데요",
    phone: "전화는 두 번째 벨에 받는 거, 기본이잖아요",
    paper: "서류는 머리 넘어 반대쪽에서 와요. 그쪽 키요, 그쪽",
    sticky: "포스트잇 색이 남은 횟수예요. 분홍5 파랑4 초록3 노랑2 흰1",
    suitcase: "서류가방은 \"펑\" 터질 때 막으세요. 타이밍만 보면 돼요",
    wrong: "다음 계단 방향은 보고 누르셔야죠. 보이시잖아요",
    cracked: "금 간 계단에서 쉬지 마세요. 1.5초면 무너져요",
    shock: "불꽃 튀면 기다렸다 건너세요. 감전은 산재 처리 안 돼요",
    days: "오르고 막아야 일수가 늘어요. 쉬는 건 퇴근하고 하시죠",
    idle: "3초 서 있으면 다 보여요. 계단은 서 있으라고 있는 게 아니에요",
};
// 가끔(TAUNT_CHANCE) 팁 아래에 붙는 비꼬는 한마디 (그림 · 연출만, 게임 난수와 무관)
const TAUNT_CHANCE = 0.4;
const TAUNTS = [
    '이 정도면 인사팀도 할 말이 없겠네요',
    '다음 분기에는 좀 더 기대해 볼게요',
    '괜찮아요, 다들 처음엔 그래요. 대부분은요',
    '수고하셨어요. 짐은 박스에 담아 두시면 돼요',
    '아, 거기까지 하시는구나',
    '경쟁 사원은 오늘 야근 안 한대요',
    '사원증은 1층 안내데스크에 반납해 주세요',
    '열정은 잘 봤어요. 결과는, 네',
    '회사는 기다려 주지 않아요. 저도 그렇고요',
    '다시 하시게요? 의지 하나는 인정할게요',
    '눈은 얼굴에 면피가 모자라서 뚫었나요?',
    '머리에 든 게 없으니 모니터에 맞아도 상관이 없나보네요',
    '모처럼 해고되셨으니 잔디나 밟으면서 노세요',
    '심하네요... 한심하다고요',
    '일은 하시면서 노시는거죠?',
    '당신이 주식했으면 진작에 추락했겠어요',
    '커피는 받아먹으라고 날라오는거지, 받아 쳐 드시면 예의가 아니죠',
    '파쇄기가 필요하면 당신을 불러야겠어요, 하지만 파쇄기가 당신보다 효율적이네요',
    '힘들어요? 어쩌라고요',
    '우물바닥에 기면서 하늘을 나는 꿈을 꾼다고요?',
    '당신같은 사람은 평범해요. 차고 넘치죠.',
    '저희는 인재를 원한거지 인간 재앙을 원하는게 아니라고요',
];
const PAL = { gray: '#5A5F66', green: '#8A9A5B', red: '#A13D3D', bg: '#1E1F22', text: '#E8E6DF' };
const STICKY_COLORS = ['white', 'white', 'yellow', 'green', 'blue', 'pink'];   // 포스트잇 남은 횟수 -> 색 (sticky 시트 변형)
const RANK_COLORS = [PAL.gray, PAL.green, PAL.red, PAL.text, PAL.text];
const W = 320, H = 180;
const STEP = 1 / 60;
const ONCE = new Set(['step', 'climb_r', 'climb_l', 'down', 'parry_hit_left', 'parry_hit_right', 'parry_hit_left2', 'parry_hit_right2', 'parry_hit_left3', 'parry_hit_right3', 'parry_left', 'parry_right', 'hit', 'hit2', 'hit3', 'hit4', 'hit5', 'ko', 'box_exit', 'proud', 'attack', 'leave']);

const params = new URLSearchParams(location.search);
const BOT = params.get('bot') === '1';
// 휴대폰(터치 화면): 화면 아래 양쪽에 버튼을 띄운다 (?touch=1 이면 늘, ?touch=0 이면 끔). 키보드와 같은 동작만 — 규칙은 그대로
const TOUCH = params.get('touch') === '1' || (params.get('touch') !== '0' && !BOT && (('ontouchstart' in window) || (navigator.maxTouchPoints || 0) > 0));
// ==I18N-BEGIN== 언어 (한국어 · English · 中文). 글자는 한국어 원문을 열쇠로 찾아 바꾼다. 게임 규칙·상태 값(직급 이름 등)은 그대로 한국어
const LANGS = ['ko', 'en', 'zh'];
const LANG_LABEL = { ko: '한', en: 'EN', zh: '中' };
const I18N = {
  en: {"사원": "Staff", "대리": "Assoc.", "과장": "Manager", "간부": "Exec", "파티션 사무실": "Cubicle Office", "개방형 오피스": "Open Office", "텅 빈 회의실": "Empty Meeting Room", "임원층": "Executive Floor", "CEO실": "CEO Office", "결재판은 두 번째 \"딱\"에 막는 거, 다들 아시던데요": "Clipboards: block on the second \"tak\". Everyone else knows that", "스테이플러는 돌아와요. 반대쪽도 막아 주셔야죠": "Staplers come back. Block the other side too, please", "비행기 편대는 그쪽 키 꾹 누르고 계시면 되는데요": "Paper planes: just hold that side's key. That's all", "편지는 세 장이에요. 한 장 막고 끝난 줄 아셨어요?": "Letters come in threes. Thought one was enough?", "의자는 내 칸에 내려앉을 때 막으면 돼요. 쉬운 거예요": "Block the chair when it lands on your step. It's easy", "보라색 칸은 반대 화살표예요. 색까지 칠해 드렸잖아요": "Purple steps need the opposite arrow. We even colored them", "깜박이면 기다렸다 건너세요. 1초면 다시 생겨요": "If it blinks, wait. It's back in a second", "레이저 지나갈 땐 가만히 계세요. 눈치 좀 보시고요": "Stay still while the laser passes. Read the room", "경쟁 사원은 올라온 쪽 키로 막으세요. 뒤도 좀 보시고": "Block the rival with the key you came from. Look behind you", "커피는 막지 마세요. 그냥 보내 드리면 돼요, 그냥": "Don't block the coffee. Just let it go. Just let it go", "형광등 깜박이면 1초 뒤 모니터예요. 말씀드렸을 텐데요": "Light flickers, monitor in 1 second. I believe we mentioned it", "전화는 두 번째 벨에 받는 거, 기본이잖아요": "Answer on the second ring. That's basic", "서류는 머리 넘어 반대쪽에서 와요. 그쪽 키요, 그쪽": "Papers fly over your head to the far side. That key. That one", "포스트잇 색이 남은 횟수예요. 분홍5 파랑4 초록3 노랑2 흰1": "Sticky color = hits left. Pink5 Blue4 Green3 Yellow2 White1", "서류가방은 \"펑\" 터질 때 막으세요. 타이밍만 보면 돼요": "Block the briefcase on the \"bang\". It's just timing", "다음 계단 방향은 보고 누르셔야죠. 보이시잖아요": "Look where the next step is before pressing. You can see it", "금 간 계단에서 쉬지 마세요. 1.5초면 무너져요": "Don't rest on cracked steps. They go in 1.5 seconds", "불꽃 튀면 기다렸다 건너세요. 감전은 산재 처리 안 돼요": "Sparks? Wait, then cross. Shocks aren't covered by insurance", "오르고 막아야 일수가 늘어요. 쉬는 건 퇴근하고 하시죠": "Climb and block to earn days. Rest after work, please", "이 정도면 인사팀도 할 말이 없겠네요": "Even HR is speechless. Impressive, in a way", "다음 분기에는 좀 더 기대해 볼게요": "We'll expect a bit more next quarter", "괜찮아요, 다들 처음엔 그래요. 대부분은요": "It's fine, everyone starts like that. Most people", "수고하셨어요. 짐은 박스에 담아 두시면 돼요": "Thanks for your work. Your things go in the box", "아, 거기까지 하시는구나": "Oh, so that's as far as you go", "경쟁 사원은 오늘 야근 안 한대요": "Your rival isn't even working late today", "사원증은 1층 안내데스크에 반납해 주세요": "Please return your ID badge to the front desk", "열정은 잘 봤어요. 결과는, 네": "We saw the passion. The results, well", "회사는 기다려 주지 않아요. 저도 그렇고요": "The company won't wait for you. Neither will I", "다시 하시게요? 의지 하나는 인정할게요": "Again? I'll give you points for persistence", "눈은 얼굴에 면피가 모자라서 뚫었나요?": "Are those eyes, or just holes to save face?", "머리에 든 게 없으니 모니터에 맞아도 상관이 없나보네요": "Nothing up there, so a monitor to the head is fine, I guess", "모처럼 해고되셨으니 잔디나 밟으면서 노세요": "Now that you're fired, go touch some grass", "심하네요... 한심하다고요": "That's rough... pathetic, I mean", "일은 하시면서 노시는거죠?": "You do work in between the slacking, right?", "당신이 주식했으면 진작에 추락했겠어요": "If you were a stock, you'd have crashed long ago", "커피는 받아먹으라고 날라오는거지, 받아 쳐 드시면 예의가 아니죠": "Coffee is served to you. Swatting it back is just rude", "파쇄기가 필요하면 당신을 불러야겠어요, 하지만 파쇄기가 당신보다 효율적이네요": "I'd call you to shred things, but the shredder is more efficient", "힘들어요? 어쩌라고요": "Tough? And?", "우물바닥에 기면서 하늘을 나는 꿈을 꾼다고요?": "Crawling at the bottom of a well, dreaming of flight?", "당신같은 사람은 평범해요. 차고 넘치죠.": "People like you are ordinary. We have plenty.", "저희는 인재를 원한거지 인간 재앙을 원하는게 아니라고요": "We wanted talent, not a human disaster", "들켰다!": "Caught!", "F · 하트 +1": "F · Heart +1", "승급! ": "Promoted! ", "경쟁 사원 들켰다!": "Rival caught!", "경쟁 사원 감전!": "Rival shocked!", "경쟁 사원 추락!": "Rival fell!", "떨어짐!": "Fell!", "커피!": "Coffee!", "◀ 이전": "◀ Prev", "다음 ▶": "Next ▶", "닫기": "Close", "장애물 보기": "Obstacles", "꺼짐": "Off", "켜짐": "On", "전체화면": "Fullscreen", "보기": "View", "시작하기": "Start", "업무 시작": "Clock In", "무한 모드": "Endless", "연습 모드": "Practice", "계속하기": "Resume", "조작법": "Controls", "설정": "Settings", "메인으로": "Main Menu", "1층부터 다시": "Restart at 1F", "다시 하기": "Retry", "기록 공유": "Share", "로비로": "Lobby", "막기": "Block", "📱↻<br>화면을 세로로 돌려 주세요": "📱↻<br>Please hold your phone upright", "승급의 계단": "Stairs of Promotion", "구조조정까지 D-30": "D-30 until restructuring", "v0.1 PoC · 승급의 계단 제작팀": "v0.1 PoC · Stairs of Promotion team", "총무팀": "General Affairs", "최고 ": "Best ", "무한 최고 ": "Endless best ", "F · 랭킹 오프라인": "F · Ranking offline", "멈추기!": "Freeze!", "꾹!": "Hold!", "막음 ": "Blocked ", " · 맞음 ": " · Hit ", "ESC → 메인으로": "ESC → Main Menu", "점수 ×": "Score ×", "일시정지": "Paused", "사운드": "Sound", "볼륨": "Volume", "화면": "Display", "배율 ×": "Scale ×", " (창 크기에 맞춰 자동)": " (auto-fit to window)", "장애물": "Obstacles", "◀ ▶ 이동 · 막기 버튼 패링(꾹 누르기 가능) · Ⅱ 일시정지": "◀ ▶ move · Block buttons parry (can hold) · Ⅱ pause", "{L} {R} 이동 · {PL} {PR} 패링 · {P} 일시정지": "{L} {R} move · {PL} {PR} parry · {P} pause", "게임 멈추기": "Pause", "키 변경": "Keys", "왼쪽 오르기": "Climb left", "오른쪽 오르기": "Climb right", "키를 누르세요…": "Press a key...", "기본 키로": "Reset keys", "쓸 수 없는 키예요. 다른 키를 눌러 주세요": "That key can't be used. Press another one", "이미 쓰고 있는 키예요. 다른 키를 눌러 주세요": "That key is already in use. Press another one", "새 키를 누르세요 · ESC 취소": "Press the new key · ESC to cancel", "바꿀 동작을 고르고 새 키를 누르세요": "Pick an action, then press its new key", "같은 키를 고르면 서로 바뀌어요 · ESC는 늘 일시정지": "Picking a key in use swaps them · ESC always pauses", "다음 계단 방향으로 한 칸 오르기 (아래 바깥 버튼)": "Climb one step toward the next stair (bottom outer)", "왼쪽 패링 (왼쪽 위 버튼, 꾹 누르면 계속)": "Parry left (upper left, hold to keep blocking)", "오른쪽 패링 (오른쪽 위 버튼)": "Parry right (upper right button)", "일시정지 (왼쪽 위)": "Pause (top left)", "탭": "Tap", "메뉴 결정 · 컷신 건너뛰기": "Select menu · Skip cutscene", "다음 계단 방향으로 한 칸 오르기": "Climb one step toward the next stair", "왼쪽 패링": "Parry left", "오른쪽 패링": "Parry right", "메뉴 결정 (방향키 선택·클릭)": "Select (arrow keys or click)", "\"!\" 1초 뒤 도착 · 도착 직전 0.2초 안에 맞는 쪽 키 (소리의 박)": "\"!\" = hits in 1s · press that side in the last 0.2s (on the beat)", "11층~ 경쟁 사원 · 커피(× 표시: 막으면 하트 -1) · 15층~ 스테이플러(반대쪽)": "11F~ rival · coffee (× : blocking = heart -1) · 15F~ stapler (other side)", "20층~ 종이비행기(키 꾹) · 에스컬레이터 · 21층~ 모니터 · 금 간 계단": "20F~ paper planes (hold) · escalator · 21F~ monitor · cracked steps", "25층~ 편지 3장(박자) · 30층~ 젖은 계단 · 튀어 내려오는 의자(내 칸이면 막기)": "25F~ 3 letters (rhythm) · 30F~ wet steps · bouncing chair (block if on your step)", "31층~ 전화기 · 35층~ 거꾸로 칸(반대 키) · 41층~ 서류 · 사라지는 칸": "31F~ phone · 35F~ reverse steps (opposite key) · 41F~ papers · vanishing steps", "61층~ 상사의 눈 · 포스트잇(색=횟수) · 카메라 플래시(무해)": "61F~ boss's gaze · sticky notes (color = hits) · camera flash (harmless)", "71층~ 서류가방(터질 때 막기)": "71F~ briefcase (block when it bursts)", "틀린 방향·놓친 공격은 하트 -1, 새 층마다 하트 +1": "Wrong step or missed attack: heart -1 · each new floor: heart +1", "계단 오르기": "Climbing", "다음 계단이 놓인 쪽 키 ({L} {R}). 틀리면 하트 -1, 오르고 막을수록 남은 일수가 늘어요": "Press the key toward the next step ({L} {R}). Wrong = heart -1. Climbing and blocking add days", "결재판": "Clipboard", "\"딱… 딱!\"의 두 번째 딱에 날아오는 쪽 키 ({PL} 왼쪽 · {PR} 오른쪽)": "On the second \"tak\" of \"tak... tak!\", press its side ({PL} left · {PR} right)", "경쟁 사원": "Rival", "층 바닥을 걸어와 계단을 쫓아와요. 덤비는 순간 내가 올라온 쪽(뒤쪽) 키": "Walks the floor, then chases you up the stairs. When they lunge, press the side you came from", "커피": "Coffee", "× 표시는 막지 마세요! 막으면 하트 -1, 그냥 두면 지나갑니다": "Don't block × items! Blocking = heart -1. Leave it and it passes", "모니터": "Monitor", "형광등이 깜박이면 위에서 떨어져요. 유리 깨지는 소리 1초 뒤에 막기": "When the light flickers it falls from above. Block 1s after the glass breaks", "전화기": "Phone", "아래에서 솟아올라요. 두 번째 벨이 울리는 순간에 막기": "Pops up from below. Block on the second ring", "서류": "Papers", "던진 쪽 반대편에서 맞아요. \"!\"가 뜬 쪽(맞는 쪽) 키로": "Hits from the side opposite the thrower. Press the side showing \"!\"", "포스트잇": "Sticky Notes", "막아도 튕겨 돌아와요. 색 = 남은 횟수 (분홍5 파랑4 초록3 노랑2 흰색1)": "Bounces back after a block. Color = hits left (Pink5 Blue4 Green3 Yellow2 White1)", "서류가방": "Briefcase", "\"똑, 똑, 펑!\" 터지는 순간에 막기": "\"Tick, tick, BANG!\" Block the moment it bursts", "스테이플러": "Stapler", "막으면 뒤로 튕겼다가 머리 위로 휘어 반대쪽에서 돌아와요. 반대쪽 키로 한 번 더 (↺)": "After a block it arcs over your head and returns from the other side. Block again there (↺)", "종이비행기 편대": "Paper Plane Squadron", "날아오는 쪽 막기 키를 꾹 누르고 있기. 마지막 비행기까지 떼지 마세요": "Hold the block key on their side. Don't let go until the last plane", "편지 3연발": "Triple Letters", "같은 쪽에서 박자에 맞춰 세 장이 와요. 한 장씩 \"착, 착, 착\" 세 번 막기": "Three come from one side on the beat. Block each: \"tap, tap, tap\"", "튀어 내려오는 의자": "Bouncing Chair", "계단을 두 칸씩 튀며 내려와요. 내 칸에 내려앉을 때 맞으니 가만히 서서 오는 쪽 키로 막기": "Bounces down two steps at a time. It hits when it lands on your step: stand still and block its side", "의자 피하기": "Dodging the Chair", "의자가 내려앉는 칸에 없으면 맞지 않아요. 한 칸 올라 피하기": "If you're not on its landing step, it misses. Climb one step to dodge", "거꾸로 칸": "Reverse Steps", "보라색 칸에서는 반대쪽 화살표를 눌러야 올라가요 (\"반대로!\")": "On purple steps press the opposite arrow to climb (\"Reverse!\")", "금 간 계단": "Cracked Steps", "서 있으면 흔들리다 1.5초면 무너져요. 멈추지 말고 다음 칸으로": "Shakes and collapses after 1.5s. Keep moving to the next step", "내려가는 에스컬레이터": "Down Escalator", "쇠빛 칸에 가만히 서 있으면 아래로 밀려요. 쉬지 말고 지나가기": "Stand on steel steps and you get pushed down. Keep going", "젖은 계단": "Wet Steps", "불꽃이 튀면 멈추고, 전기가 흐르고 난 뒤에 건너기 (3초마다 감전)": "Stop when sparks fly, cross after the current passes (shock every 3s)", "사라지는 칸": "Vanishing Steps", "하늘색 선 칸은 5초 있다가 1초 없어져요. 깜박이면 기다렸다가 다시 생기면 건너기": "Sky-blue steps vanish for 1s every 5s. If it blinks, wait until it's back", "경쟁 사원과 사라지는 칸": "Rival and Vanishing Steps", "경쟁 사원도 사라지는 칸·전기가 흐르는 칸 앞에서는 멈춰 기다려요": "The rival also stops and waits at vanishing or electrified steps", "경쟁 사원과 금 간 칸": "Rival and Cracked Steps", "경쟁 사원은 금 간 칸에 0.8초만 서 있어도 떨어지고, 젖은 칸에서 전기가 흐르면 감전돼요": "The rival falls after 0.8s on a cracked step and gets shocked on wet ones", "경쟁 사원과 상사의 눈": "Rival and the Boss's Gaze", "레이저가 지나갈 때 움직인 경쟁 사원은 들켜서 실격! 나는 레이저가 지나갈 때까지 가만히": "A rival who moves under the laser is caught and out! You stay still until it passes", "상사의 눈": "Boss's Gaze", "먼 곳에서 불꽃이 깜박이고 5초 뒤 거대한 레이저가 순식간에(0.6초) 화면을 쓸어내려요. 레이저가 내 위를 지날 때는 오르지 않기": "A spark blinks far off; 5s later a huge laser sweeps the screen in 0.6s. Don't climb while it passes you", "카메라 플래시": "Camera Flash", "막을 수 없지만 피해도 없어요. 눈이 부셔도 계속 오르세요": "Can't be blocked, but does no harm. Keep climbing even if dazzled", "지금!": "Now!", "반대로!": "Reverse!", "장애물 보기 ": "Obstacles ", "누르지 마세요!": "Don't press!", "기다리기…": "Wait…", "경쟁 사원도 기다려요": "The rival waits too", "승급": "PROMOTED", "구조조정 대상": "LAID OFF", "도달 층수": "Floor", "직급": "Rank", "점수": "Score", "최고 콤보": "Best Combo", "회 (점수 ×": " (score ×", "전체 랭킹": "Global Rank", "#-- (오프라인)": "#-- (offline)", "층 도달 (PoC 종료)": "F reached (end of PoC)", "무한 모드 · ": "Endless · ", "F 도달 (최고 ": "F reached (best ", "남은 일수 소진": "Out of days", "금 간 계단이 무너짐": "Cracked step collapsed", "젖은 계단에서 감전": "Shocked on a wet step", "하트 소진": "Out of hearts", "인사 평가 결과": "Performance Review", "회 ×": " ×", "층 승급": "F promotion", "인사 평가표": "Performance Review", "결과 이미지를 저장했습니다": "Result image saved", "이미지 저장에 실패했습니다": "Could not save the image", "명문대, 자격증, 인턴 세 번. 겨우 들어온 대기업.": "Top university, certificates, three internships. Finally, a big company.", "오늘도 야근이다.": "Working late again tonight.", "그런데 책상 위에 떨어진 통보 한 장.": "Then a notice lands on the desk.", "\"30일 안에 승급 못 하면… 잘린다고?!\"": "\"No promotion in 30 days... and I'm fired?!\"", "\"좋아. 꼭대기까지 올라가 주지.\"": "\"Fine. I'll climb all the way to the top.\"", "\"그리고 이 회사를… 통째로 날려 버리겠어.\"": "\"And then... I'll blow this whole company away.\"", "구조조정까지 30일.": "30 days until restructuring.", "\"오늘도 오른다. 꼭대기까지.\"": "\"Climbing again today. All the way up.\"", "100층. 아무도 와 본 적 없는 꼭대기.": "Floor 100. A top no one has ever reached.", "\"이걸로… 끝이다.\"": "\"This... ends now.\"", "\"…어? 꿈…이었나?\"": "\"...Huh? Was it... a dream?\"", "구조조정까지 D-30. …오늘도 출근이다.": "D-30 until restructuring. ...Off to work again.", "탭 · 건너뛰기": "Tap · Skip", "Enter · 건너뛰기": "Enter · Skip", "화면을 탭하면 시작 (소리 켜짐)": "Tap the screen to start (sound on)", "아무 키나 누르거나 클릭하면 시작 (소리 켜짐)": "Press any key or click to start (sound on)", "업무 시작!": "Clock in!", "대기업 생존 액션": "Corporate Survival Action", "인턴십": "Internship", "인턴십 ": "Internship ", "인턴 과제 ": "Intern task ", "시작": "Start", "다음 과제": "Next task", "합격": "PASSED", "인턴 수료": "INTERNSHIP COMPLETE", "과제 건너뛰기": "Skip task", "계단 ": "Steps left ", "칸 더": "", "남은 업무 ": "Tasks left ", "레이저가 지나갈 때까지 버티기": "Stay put until the laser passes", "플래시를 맞으며 계단 ": "Climb through the flash: ", "축하해요. 수료증은 없어요. 정규직 전환은 업무 시작에서 직접 증명하세요": "Congrats. There's no certificate. Prove you deserve a real job in Clock In", "인턴 첫날이죠? 계단은 오르라고 있는 거예요. 엘리베이터는 정규직 전용이고요": "First day? Stairs are for climbing. The elevator is for full-time staff", "결재판이 날아와요. 막으세요. 맞으면 결재 대신 병원비가 나와요": "Clipboards incoming. Block them. Get hit and you get a hospital bill, not a signature", "옆 팀 인턴이에요. 당신 자리 노리는 중이고요. 등 뒤는 알아서 지키세요, 다들 그렇게 살아요": "That's the intern from next door. They want your seat. Watch your back, everyone does", "부장님 커피예요. 막지 마세요. 그걸 쳐내는 인턴은 아마 당신이 처음일 거예요": "That's the director's coffee. Do NOT block it. You'd be the first intern dumb enough to", "형광등이 깜박이면 위를 보세요. 모니터가 떨어지는 건 시설팀 탓이지만, 맞는 건 당신 탓이에요": "When the lights flicker, look up. The falling monitor is Facilities' fault. Getting hit is yours", "전화는 두 번째 벨에 받으세요. 첫 벨에 받으면 할 일 없는 사람처럼 보여요": "Answer on the second ring. Answer on the first and you look like you have nothing to do", "서류는 머리 위로 넘어가서 반대쪽을 쳐요. 던진 사람 말고 맞을 쪽을 보세요. 책임 소재처럼요": "Papers fly over your head and hit the other side. Watch where it lands, not who threw it. Like blame", "포스트잇은 한 번 막아서는 안 끝나요. 우리 회사 업무처럼요. 색깔이 남은 횟수예요": "One block won't finish a sticky note. Like everything here. The color is how many are left", "서류가방은 \"펑\" 할 때 막으세요. 일찍 막으면 오버, 늦게 막으면 무능이에요": "Block the briefcase on the BANG. Too early is try-hard. Too late is incompetent", "스테이플러는 돌아와요. 한 번 막고 끝났다고 웃지 마세요. 반려된 보고서처럼 꼭 돌아와요": "The stapler comes back. Don't celebrate after one block. It returns, like a rejected report", "종이비행기는 꾹 누르고 계세요. 끝까지요. 야근처럼 중간에 손 떼면 다 날아가요": "Hold the block for the paper planes. All the way. Let go halfway, like overtime, and it's all gone", "편지는 세 통이에요. 한 통 막았다고 퇴근 준비하지 마세요": "Three letters. Blocking one does not mean you can pack up and go home", "의자가 계단을 튀어 내려와요. 내 칸에 올 때 막거나 한 칸 올라가 피하세요. 의자 싸움은 원래 이래요": "A chair is bouncing down the stairs. Block it when it lands on you, or climb out of the way. Office chairs are a blood sport", "보라색 칸에선 반대로 누르세요. 회사에선 시킨 반대로 해야 할 때도 있어요. 오늘만요": "On purple steps, press the opposite way. Sometimes you do the opposite of what you were told. Just today", "금 간 계단에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요": "Don't rest on cracked steps. They collapse in 1.5s. Not that resting was ever allowed", "내려가는 에스컬레이터예요. 가만히 있으면 밀려나요. 커리어도 똑같아요": "It's a down escalator. Stand still and you slide back. Same with your career", "젖은 계단엔 전기가 흘러요. 불꽃이 튀면 기다리세요. 인턴은 산재 처리도 안 돼요": "The wet steps are live. Wait when sparks fly. Interns are not covered by workplace insurance", "하늘색 칸은 5초 있다가 1초 사라져요. 깜박이면 기다리세요. 당신 계약처럼요": "Sky-blue steps last 5 seconds, then vanish for 1. Wait when they blink. Like your contract", "상사의 눈이에요. 레이저가 지나갈 땐 가만히 있으세요. 움직이면 찍혀요. 원래 그래요": "The boss's eye. Freeze while the laser passes. Move and you're on the list. That's just how it is", "카메라 플래시는 아무 해도 없어요. 사내 홍보용이에요. 인턴은 사진에 안 나오니까 그냥 오르세요": "The camera flash is harmless. It's for the company newsletter. Interns aren't in the photo, so keep climbing", "오, 해냈네요. 기대를 안 해서 더 놀랍네요": "Oh, you did it. Surprising, since nobody expected anything", "합격이에요. 축하는 따로 안 해 드려요": "Passed. No separate congratulations, though", "잘했어요. 정규직 전환이랑은 상관없지만요": "Well done. Not that it affects your conversion to full-time", "이 정도는 다들 해요. 그래도 해냈으니 다음 거요": "Everyone can do that. Still, you did. Next", "통과. 커피는 셀프예요": "Passed. Coffee's self-serve", "좋아요. 이걸 칭찬으로 듣진 마세요": "Good. Don't take that as a compliment", "다시요. 다들 한 번에 하던데": "Again. Everyone else got it first try", "괜찮아요, 인턴이잖아요. 아직은요": "It's fine, you're an intern. For now", "그걸 맞네요. 신기하다": "You got hit by that. Fascinating", "방금 건 못 본 걸로 할게요. 한 번만요": "I'll pretend I didn't see that. Once", "다시 해 보세요. 어차피 무급이라 시간은 많잖아요": "Try again. You're unpaid anyway, so you've got time", "설명 읽으셨죠? 읽기만 하셨구나": "You read the instructions, right? Oh, you just read them", "인사팀엔 말 안 할게요. 아마도요": "I won't tell HR. Probably", "ESC · 메뉴": "ESC · Menu", "걷기": "Walking", "{R} 키로 앞으로, {L} 키로 뒤로. 오늘은 바닥에서만 움직여요": "{R} to move forward, {L} to step back. Floor only today", "여긴 복도라 계단이 없어요. 계단은 정규직 되면 실컷 오르세요. 오늘은 앞으로 걷기부터요": "This is a hallway, so no stairs. You can climb all you want once you're full-time. Today, start by walking forward", "바닥을 걸어와 옆에서 덤벼요. 덤비는 쪽 키로 막기": "Walks across the floor and lunges from the side. Block that side", "바닥을 두 칸씩 튀며 굴러와요. 내 칸에 내려앉을 때 막거나, 한 칸 비켜서 피하기": "Bounces along the floor two tiles at a time. Block when it lands on you, or step aside", "의자가 튀어 와요. 내 칸에 올 때 막거나 비켜서 피하세요. 의자 싸움은 원래 이래요": "A chair is bouncing your way. Block it when it lands on you or step aside. Office chairs are a blood sport", "보라색 칸에서는 반대쪽 키를 눌러야 앞으로 가요 (\"반대로!\")": "On purple tiles press the opposite key to move forward (\"Reverse!\")", "금 간 바닥에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요": "Don't rest on cracked tiles. They collapse in 1.5s. Not that resting was ever allowed", "쇠빛 칸에 가만히 서 있으면 뒤로 밀려요. 쉬지 말고 지나가기": "Stand still on steel tiles and you get pushed back. Keep going", "에스컬레이터예요. 복도엔 계단이 없어서 바닥에 눕혀 놨어요. 가만히 있으면 밀려나요. 커리어도 똑같아요": "It's an escalator. No stairs in the hallway, so we laid it flat. Stand still and you slide back. Same with your career", "완벽!": "Perfect!", "그건 그냥 막은 거예요": "That was just a block", "보낸 커피 ": "Coffees let past ", "완벽 막기 ": "Perfect blocks ", "플래시를 맞으며 ": "Walk through the flash: ", "앞으로 ": "Tiles to go ", "걸을 줄은 아시네요. 이력서에 적어도 되겠어요": "So you can walk. Put it on your résumé", "앞으로 가랬지 춤추랬나요": "I said walk forward, not dance", "걷기에서 막히는 인턴은 처음 봐요": "First intern I've seen get stuck on walking", "결재 세 번 받아냈네요. 우리 팀장님보다 빠르네요": "Three sign-offs. Faster than our team lead", "결재판이 얼굴로 결재했네요": "The clipboard signed off on your face", "두 번째 \"딱\"이라니까요. 숫자 세는 건 면접에서 봤는데": "The SECOND \"tak\". You could count in the interview", "막긴 했는데 결재는 반려예요": "Blocked, but the sign-off is rejected", "옆 팀 인턴이 울면서 갔어요. 잘했어요, 아마도": "The intern from next door left crying. Good job, probably", "벌써 자리 뺏겼네요. 빠르다": "Your seat is already gone. That was fast", "등 뒤를 보라니까요. 눈치 빠른 사람이 살아남아요": "Watch your back. Only the paranoid survive here", "막긴 했는데 그 인턴 아직 웃고 있어요": "Blocked, but that intern is still smiling", "커피 세 잔이 무사히 부장님께 갔어요. 승진 확률 0.1% 올랐어요": "Three coffees reached the director safely. Promotion odds up 0.1%", "부장님 커피를 쳤어요. 이력서 다시 쓰세요": "You hit the director's coffee. Update your résumé", "막지 말라는 말이 그렇게 어려워요?": "Is \"don't block it\" really that hard?", "모니터 살렸네요. 당신보다 비싼 건데": "You saved the monitor. It costs more than you", "모니터가 당신보다 튼튼하네요": "The monitor is sturdier than you", "형광등 깜박일 때 뭐 하셨어요? 멍때리기?": "What were you doing when the lights flickered? Daydreaming?", "막긴 했는데 액정은 이미 금 갔어요": "Blocked, but the screen is already cracked", "두 번째 벨, 완벽해요. 전화 공포증은 없나 봐요": "Second ring, perfect. No phone anxiety, apparently", "전화를 얼굴로 받으셨어요": "You answered the phone with your face", "벨 소리 두 번이요. 셀 수 있잖아요": "Two rings. You can count to two", "받긴 했는데 상대가 이미 끊었어요": "You picked up, but they already hung up", "반대쪽에서 온다는 걸 아셨네요. 책임 회피 재능 있어요": "You knew it came from the other side. A natural at dodging blame", "던진 사람만 보다가 맞았네요. 순진해라": "You watched the thrower and got hit. How innocent", "반대쪽이라니까요. 회사 생활 첫 교훈이에요": "The OTHER side. Lesson one of office life", "막긴 했는데 서류에 커피 자국 남았어요": "Blocked, but now the papers have a coffee stain", "포스트잇 다 처리했네요. 내일 또 붙어 있을 거예요": "All sticky notes handled. They'll be back tomorrow", "포스트잇한테 졌어요. 종이한테요": "You lost to a sticky note. To paper", "색이 남은 횟수라니까요. 색맹 검사는 통과했잖아요": "The color is the hits left. You passed the eye test", "떼긴 했는데 끈끈이가 남았어요": "Peeled off, but the glue stayed", "\"펑\"에 딱 맞췄네요. 폭탄 처리반 지원해 보세요": "Right on the BANG. Apply to the bomb squad", "가방이 먼저 터졌네요. 당신 멘탈처럼": "The briefcase burst first. Like your nerves", "\"똑, 똑\" 다음이 \"펑\"이에요. 리듬감 어디 갔어요": "\"Tick, tick\", then BANG. Where's your rhythm?", "막긴 했는데 서류가 다 흩어졌어요": "Blocked, but the papers went everywhere", "두 번 다 막았네요. 반려 대응력 합격": "Blocked it both ways. Rejection handling: passed", "돌아온다고 했잖아요. 보고서처럼": "I told you it comes back. Like your reports", "한 번 막고 안심했죠? 회사 일은 늘 두 번 와요": "Relaxed after one block? Work always comes twice", "막긴 했는데 철심이 소매에 박혔어요": "Blocked, but a staple is stuck in your sleeve", "끝까지 누르고 있었네요. 야근 체질이에요": "You held on to the end. Born for overtime", "중간에 손 뗐죠? 칼퇴 마인드 보이네요": "Let go halfway? I see a clock-out-on-time mindset", "꾹 누르고 있으라는 게 그렇게 힘들어요?": "Is holding a key really that hard?", "세 통 다 받았네요. 해고 통지서는 아니었어요, 이번엔": "All three caught. Not layoff notices. This time", "세 통이라니까요. 두 통에서 퇴근하셨네요": "THREE letters. You clocked out after two", "박자 맞춰서요. 노래방은 잘 가시잖아요": "On the beat. You're fine at karaoke", "막긴 했는데 박자가 엇나갔어요": "Blocked, but off the beat", "의자를 지켰네요. 이 회사에서 가장 중요한 능력이에요": "You kept your chair. The most important skill here", "의자에 깔렸네요. 의자 싸움에서 졌어요": "Flattened by a chair. You lost the chair war", "내 칸에 올 때라니까요. 미리 막으면 허공이에요": "When it lands on YOU. Too early and you block air", "막긴 했는데 의자 바퀴가 하나 빠졌어요": "Blocked, but the chair lost a wheel", "반대로 잘 가네요. 시킨 반대로 하는 건 원래 잘하셨죠": "Nice reversing. You always did the opposite of what you're told", "보라색이라니까요. 색까지 칠해 드렸는데": "Purple. We even painted it for you", "반대로요, 반대로. 평소처럼 하면 안 돼요": "Opposite. OPPOSITE. Not like usual", "무너지기 전에 지나갔네요. 회사 생활 요약이에요": "Across before it collapsed. That's office life in a nutshell", "바닥이 무너졌어요. 쉬지 말랬잖아요": "The floor collapsed. I said no resting", "1.5초요. 커피 한 모금도 안 되는 시간이에요": "1.5 seconds. Not even one sip of coffee", "밀려나지 않았네요. 커리어도 이렇게만 하세요": "You didn't slide back. Do the same with your career", "가만히 있다 밀렸네요. 승진도 이렇게 밀려요": "Stood still and got pushed back. Promotions work the same", "쉬지 말고 지나가라니까요. 걷는 건 1번 과제였어요": "Keep moving. Walking was task one", "감전 안 됐네요. 산재 서류 안 써서 인사팀이 기뻐해요": "No shock. HR is thrilled to skip the injury paperwork", "지지직. 불꽃 튀면 기다리라니까요": "Bzzzt. Wait when sparks fly", "전기 흐를 때 들어가셨어요. 용기는 인정해요": "You stepped in while it was live. Bold, I'll give you that", "기다렸다 건넜네요. 인내심 가산점이에요": "You waited, then crossed. Bonus points for patience", "칸이 없는데 밟으셨어요. 자신감은 좋네요": "You stepped on a tile that wasn't there. Confident, at least", "깜박이면 기다리라니까요. 계약 갱신처럼요": "Wait when it blinks. Like your contract renewal", "상사 눈에 안 띄었네요. 직장인 최고의 덕목이에요": "The boss didn't notice you. The top office virtue", "찍혔어요. 다음 인사 평가 기대하세요": "You're on the list. Look forward to your review", "레이저 지나갈 땐 가만히요. 숨도 참으면 더 좋고요": "Freeze while the laser passes. Holding your breath helps", "사진엔 안 나왔지만 잘 걸었어요. 원래 인턴은 안 나와요": "You're not in the photo, but nice walking. Interns never are", "플래시는 해가 없다니까요. 그걸로 넘어지는 것도 재능이에요": "The flash is harmless. Tripping over it takes talent", "눈부셔도 걸으라니까요. 회사는 원래 눈부셔요": "Keep walking even if dazzled. The office is always blinding", "느리게 ×¼": "Slow ×¼", "지금! ": "Now! ", "보내세요!": "Let it go!", "일 안 하세요?": "Not working?", "근무 태만!": "Slacking!", "3초 서 있으면 다 보여요. 계단은 서 있으라고 있는 게 아니에요": "Stand still for 3 seconds and everyone notices. Stairs are not for standing"},
  zh: {"사원": "职员", "대리": "代理", "과장": "科长", "간부": "高管", "파티션 사무실": "隔间办公室", "개방형 오피스": "开放式办公室", "텅 빈 회의실": "空荡的会议室", "임원층": "高管楼层", "CEO실": "CEO办公室", "결재판은 두 번째 \"딱\"에 막는 거, 다들 아시던데요": "审批板要在第二声\"啪\"时挡，大家都知道的", "스테이플러는 돌아와요. 반대쪽도 막아 주셔야죠": "订书机会飞回来。另一边也得挡啊", "비행기 편대는 그쪽 키 꾹 누르고 계시면 되는데요": "纸飞机编队，按住那边的键不放就行了", "편지는 세 장이에요. 한 장 막고 끝난 줄 아셨어요?": "信是三封。挡了一封就以为完了？", "의자는 내 칸에 내려앉을 때 막으면 돼요. 쉬운 거예요": "椅子落到你那格时再挡。很简单的", "보라색 칸은 반대 화살표예요. 색까지 칠해 드렸잖아요": "紫色格要按反方向。都给你涂上颜色了", "깜박이면 기다렸다 건너세요. 1초면 다시 생겨요": "闪烁时先等等。一秒就会回来", "레이저 지나갈 땐 가만히 계세요. 눈치 좀 보시고요": "激光扫过时别动。有点眼力见吧", "경쟁 사원은 올라온 쪽 키로 막으세요. 뒤도 좀 보시고": "对手要用你上来那边的键挡。也看看身后", "커피는 막지 마세요. 그냥 보내 드리면 돼요, 그냥": "咖啡别挡。让它过去就行，过去就行", "형광등 깜박이면 1초 뒤 모니터예요. 말씀드렸을 텐데요": "灯一闪，一秒后就是显示器。应该说过了吧", "전화는 두 번째 벨에 받는 거, 기본이잖아요": "电话在第二声铃响时接，这是常识吧", "서류는 머리 넘어 반대쪽에서 와요. 그쪽 키요, 그쪽": "文件会越过头顶从另一边来。那边的键，那边", "포스트잇 색이 남은 횟수예요. 분홍5 파랑4 초록3 노랑2 흰1": "便利贴颜色=剩余次数。粉5 蓝4 绿3 黄2 白1", "서류가방은 \"펑\" 터질 때 막으세요. 타이밍만 보면 돼요": "公文包在\"砰\"的一声时挡。看准时机就行", "다음 계단 방향은 보고 누르셔야죠. 보이시잖아요": "按之前看看下一级台阶在哪边。看得见吧", "금 간 계단에서 쉬지 마세요. 1.5초면 무너져요": "别在裂开的台阶上休息。1.5秒就塌", "불꽃 튀면 기다렸다 건너세요. 감전은 산재 처리 안 돼요": "冒火花就先等再过。触电可不算工伤", "오르고 막아야 일수가 늘어요. 쉬는 건 퇴근하고 하시죠": "要爬要挡天数才会增加。休息等下班吧", "이 정도면 인사팀도 할 말이 없겠네요": "这水平，连人事部都无话可说了", "다음 분기에는 좀 더 기대해 볼게요": "下个季度再多期待一点吧", "괜찮아요, 다들 처음엔 그래요. 대부분은요": "没关系，大家一开始都这样。大部分人吧", "수고하셨어요. 짐은 박스에 담아 두시면 돼요": "辛苦了。东西装进箱子就行", "아, 거기까지 하시는구나": "哦，你就到这儿啊", "경쟁 사원은 오늘 야근 안 한대요": "听说对手今天都不加班", "사원증은 1층 안내데스크에 반납해 주세요": "工牌请交还到一楼前台", "열정은 잘 봤어요. 결과는, 네": "热情我们看到了。结果嘛，嗯", "회사는 기다려 주지 않아요. 저도 그렇고요": "公司不会等你。我也不会", "다시 하시게요? 의지 하나는 인정할게요": "还要再来？毅力倒是值得肯定", "눈은 얼굴에 면피가 모자라서 뚫었나요?": "眼睛是因为脸皮不够才开的洞吗？", "머리에 든 게 없으니 모니터에 맞아도 상관이 없나보네요": "脑子里没东西，被显示器砸也无所谓吧", "모처럼 해고되셨으니 잔디나 밟으면서 노세요": "难得被炒了，去草地上踩踩玩吧", "심하네요... 한심하다고요": "真过分……我是说，真可悲", "일은 하시면서 노시는거죠?": "你是一边上班一边摸鱼的吧？", "당신이 주식했으면 진작에 추락했겠어요": "你要是支股票，早就跌停了", "커피는 받아먹으라고 날라오는거지, 받아 쳐 드시면 예의가 아니죠": "咖啡是端给你喝的，打回去可不礼貌", "파쇄기가 필요하면 당신을 불러야겠어요, 하지만 파쇄기가 당신보다 효율적이네요": "需要碎纸机时就叫你，可惜碎纸机比你高效", "힘들어요? 어쩌라고요": "累吗？那又怎样", "우물바닥에 기면서 하늘을 나는 꿈을 꾼다고요?": "在井底爬着，还做着飞天的梦？", "당신같은 사람은 평범해요. 차고 넘치죠.": "像你这样的人很普通。多得是。", "저희는 인재를 원한거지 인간 재앙을 원하는게 아니라고요": "我们要的是人才，不是人灾", "들켰다!": "被发现了！", "F · 하트 +1": "F · 心 +1", "승급! ": "升职！", "경쟁 사원 들켰다!": "对手被发现！", "경쟁 사원 감전!": "对手触电！", "경쟁 사원 추락!": "对手坠落！", "떨어짐!": "掉下去了！", "커피!": "咖啡！", "◀ 이전": "◀ 上一个", "다음 ▶": "下一个 ▶", "닫기": "关闭", "장애물 보기": "障碍物演示", "꺼짐": "关", "켜짐": "开", "전체화면": "全屏", "보기": "查看", "시작하기": "开始", "업무 시작": "开始上班", "무한 모드": "无限模式", "연습 모드": "练习模式", "계속하기": "继续", "조작법": "操作方法", "설정": "设置", "메인으로": "返回主页", "1층부터 다시": "从1楼重来", "다시 하기": "再来一次", "기록 공유": "分享记录", "로비로": "返回大厅", "막기": "格挡", "📱↻<br>화면을 세로로 돌려 주세요": "📱↻<br>请把手机竖过来", "승급의 계단": "升职阶梯", "구조조정까지 D-30": "距离裁员 D-30", "v0.1 PoC · 승급의 계단 제작팀": "v0.1 PoC · 升职阶梯制作组", "총무팀": "总务部", "최고 ": "最高 ", "무한 최고 ": "无限最高 ", "F · 랭킹 오프라인": "F · 排行榜离线", "멈추기!": "别动！", "꾹!": "按住！", "막음 ": "挡住 ", " · 맞음 ": " · 被打 ", "ESC → 메인으로": "ESC → 返回主页", "점수 ×": "分数 ×", "일시정지": "暂停", "사운드": "声音", "볼륨": "音量", "화면": "画面", "배율 ×": "缩放 ×", " (창 크기에 맞춰 자동)": "（随窗口自动调整）", "장애물": "障碍物", "◀ ▶ 이동 · 막기 버튼 패링(꾹 누르기 가능) · Ⅱ 일시정지": "◀ ▶ 移动 · 格挡键弹反（可长按）· Ⅱ 暂停", "{L} {R} 이동 · {PL} {PR} 패링 · {P} 일시정지": "{L} {R} 移动 · {PL} {PR} 弹反 · {P} 暂停", "게임 멈추기": "暂停", "키 변경": "改键", "왼쪽 오르기": "向左爬", "오른쪽 오르기": "向右爬", "키를 누르세요…": "请按键……", "기본 키로": "恢复默认", "쓸 수 없는 키예요. 다른 키를 눌러 주세요": "这个键不能用，请按别的键", "이미 쓰고 있는 키예요. 다른 키를 눌러 주세요": "这个键已在使用，请按别的键", "새 키를 누르세요 · ESC 취소": "请按新的键 · ESC 取消", "바꿀 동작을 고르고 새 키를 누르세요": "选择动作，再按新的键", "같은 키를 고르면 서로 바뀌어요 · ESC는 늘 일시정지": "选已用的键会互换 · ESC 始终可暂停", "다음 계단 방향으로 한 칸 오르기 (아래 바깥 버튼)": "朝下一级台阶方向爬一格（下方外侧按钮）", "왼쪽 패링 (왼쪽 위 버튼, 꾹 누르면 계속)": "左侧弹反（左上按钮，长按持续）", "오른쪽 패링 (오른쪽 위 버튼)": "右侧弹反（右上按钮）", "일시정지 (왼쪽 위)": "暂停（左上）", "탭": "点击", "메뉴 결정 · 컷신 건너뛰기": "确认菜单 · 跳过过场", "다음 계단 방향으로 한 칸 오르기": "朝下一级台阶方向爬一格", "왼쪽 패링": "左侧弹反", "오른쪽 패링": "右侧弹反", "메뉴 결정 (방향키 선택·클릭)": "确认（方向键选择·点击）", "\"!\" 1초 뒤 도착 · 도착 직전 0.2초 안에 맞는 쪽 키 (소리의 박)": "\"!\"一秒后到达 · 到达前0.2秒内按对应方向（跟着节拍）", "11층~ 경쟁 사원 · 커피(× 표시: 막으면 하트 -1) · 15층~ 스테이플러(반대쪽)": "11楼~ 对手 · 咖啡（×：挡了扣1心）· 15楼~ 订书机（另一侧）", "20층~ 종이비행기(키 꾹) · 에스컬레이터 · 21층~ 모니터 · 금 간 계단": "20楼~ 纸飞机（长按）· 扶梯 · 21楼~ 显示器 · 裂开的台阶", "25층~ 편지 3장(박자) · 30층~ 젖은 계단 · 튀어 내려오는 의자(내 칸이면 막기)": "25楼~ 3封信（节拍）· 30楼~ 湿台阶 · 弹跳椅子（落在你那格就挡）", "31층~ 전화기 · 35층~ 거꾸로 칸(반대 키) · 41층~ 서류 · 사라지는 칸": "31楼~ 电话 · 35楼~ 反向格（反方向键）· 41楼~ 文件 · 消失的格子", "61층~ 상사의 눈 · 포스트잇(색=횟수) · 카메라 플래시(무해)": "61楼~ 上司之眼 · 便利贴（颜色=次数）· 相机闪光（无害）", "71층~ 서류가방(터질 때 막기)": "71楼~ 公文包（爆开时挡）", "틀린 방향·놓친 공격은 하트 -1, 새 층마다 하트 +1": "走错方向·漏挡攻击扣1心，每到新楼层加1心", "계단 오르기": "爬台阶", "다음 계단이 놓인 쪽 키 ({L} {R}). 틀리면 하트 -1, 오르고 막을수록 남은 일수가 늘어요": "按下一级台阶所在方向（{L} {R}）。按错扣1心，爬得越多挡得越多，剩余天数越多", "결재판": "审批板", "\"딱… 딱!\"의 두 번째 딱에 날아오는 쪽 키 ({PL} 왼쪽 · {PR} 오른쪽)": "\"啪……啪！\"第二声时按飞来那侧的键（{PL}左 · {PR}右）", "경쟁 사원": "竞争对手", "층 바닥을 걸어와 계단을 쫓아와요. 덤비는 순간 내가 올라온 쪽(뒤쪽) 키": "从楼层地面走来追上台阶。扑过来时按你上来那侧（身后）的键", "커피": "咖啡", "× 표시는 막지 마세요! 막으면 하트 -1, 그냥 두면 지나갑니다": "有×标记的别挡！挡了扣1心，不管它就会过去", "모니터": "显示器", "형광등이 깜박이면 위에서 떨어져요. 유리 깨지는 소리 1초 뒤에 막기": "日光灯一闪就会从上面掉下来。玻璃碎声后1秒格挡", "전화기": "电话", "아래에서 솟아올라요. 두 번째 벨이 울리는 순간에 막기": "从下方冒出来。第二声铃响时格挡", "서류": "文件", "던진 쪽 반대편에서 맞아요. \"!\"가 뜬 쪽(맞는 쪽) 키로": "会从投掷方的另一侧打来。按出现\"!\"那侧的键", "포스트잇": "便利贴", "막아도 튕겨 돌아와요. 색 = 남은 횟수 (분홍5 파랑4 초록3 노랑2 흰색1)": "挡了还会弹回来。颜色=剩余次数（粉5 蓝4 绿3 黄2 白1）", "서류가방": "公文包", "\"똑, 똑, 펑!\" 터지는 순간에 막기": "\"嗒、嗒、砰！\"爆开的瞬间格挡", "스테이플러": "订书机", "막으면 뒤로 튕겼다가 머리 위로 휘어 반대쪽에서 돌아와요. 반대쪽 키로 한 번 더 (↺)": "挡住后会弹回，从头顶绕到另一侧飞回。用另一侧的键再挡一次（↺）", "종이비행기 편대": "纸飞机编队", "날아오는 쪽 막기 키를 꾹 누르고 있기. 마지막 비행기까지 떼지 마세요": "按住飞来那侧的格挡键。直到最后一架都别松手", "편지 3연발": "三连信件", "같은 쪽에서 박자에 맞춰 세 장이 와요. 한 장씩 \"착, 착, 착\" 세 번 막기": "同一侧按节拍飞来三封。一封一封\"嚓、嚓、嚓\"挡三次", "튀어 내려오는 의자": "弹跳下来的椅子", "계단을 두 칸씩 튀며 내려와요. 내 칸에 내려앉을 때 맞으니 가만히 서서 오는 쪽 키로 막기": "每次弹跳两格下来。落到你那格时才会打中，站着不动按来的方向格挡", "의자 피하기": "躲开椅子", "의자가 내려앉는 칸에 없으면 맞지 않아요. 한 칸 올라 피하기": "不在椅子落下的格子就不会被打中。往上爬一格躲开", "거꾸로 칸": "反向格", "보라색 칸에서는 반대쪽 화살표를 눌러야 올라가요 (\"반대로!\")": "在紫色格上要按反方向才能上去（\"反过来！\"）", "금 간 계단": "裂开的台阶", "서 있으면 흔들리다 1.5초면 무너져요. 멈추지 말고 다음 칸으로": "站着会晃，1.5秒就塌。别停，去下一格", "내려가는 에스컬레이터": "下行扶梯", "쇠빛 칸에 가만히 서 있으면 아래로 밀려요. 쉬지 말고 지나가기": "站在金属格上会被往下推。别停下，走过去", "젖은 계단": "湿台阶", "불꽃이 튀면 멈추고, 전기가 흐르고 난 뒤에 건너기 (3초마다 감전)": "冒火花时停下，等电流过去再走（每3秒通电）", "사라지는 칸": "消失的格子", "하늘색 선 칸은 5초 있다가 1초 없어져요. 깜박이면 기다렸다가 다시 생기면 건너기": "天蓝色边的格子存在5秒后消失1秒。闪烁时先等，重新出现再走", "경쟁 사원과 사라지는 칸": "对手与消失的格子", "경쟁 사원도 사라지는 칸·전기가 흐르는 칸 앞에서는 멈춰 기다려요": "对手在消失的格子、通电的格子前也会停下等待", "경쟁 사원과 금 간 칸": "对手与裂开的格子", "경쟁 사원은 금 간 칸에 0.8초만 서 있어도 떨어지고, 젖은 칸에서 전기가 흐르면 감전돼요": "对手在裂开的格子上站0.8秒就会掉下去，湿格子通电时会触电", "경쟁 사원과 상사의 눈": "对手与上司之眼", "레이저가 지나갈 때 움직인 경쟁 사원은 들켜서 실격! 나는 레이저가 지나갈 때까지 가만히": "激光扫过时乱动的对手会被发现出局！你要一直别动直到激光过去", "상사의 눈": "上司之眼", "먼 곳에서 불꽃이 깜박이고 5초 뒤 거대한 레이저가 순식간에(0.6초) 화면을 쓸어내려요. 레이저가 내 위를 지날 때는 오르지 않기": "远处火光一闪，5秒后巨大激光瞬间（0.6秒）扫过画面。激光经过你时不要爬", "카메라 플래시": "相机闪光", "막을 수 없지만 피해도 없어요. 눈이 부셔도 계속 오르세요": "挡不了，但也没伤害。就算刺眼也继续爬", "지금!": "就是现在！", "반대로!": "反过来！", "장애물 보기 ": "障碍物演示 ", "누르지 마세요!": "别按！", "기다리기…": "等待……", "경쟁 사원도 기다려요": "对手也在等", "승급": "升职", "구조조정 대상": "裁员对象", "도달 층수": "到达楼层", "직급": "职级", "점수": "分数", "최고 콤보": "最高连击", "회 (점수 ×": "次 (分数 ×", "전체 랭킹": "总排名", "#-- (오프라인)": "#--（离线）", "층 도달 (PoC 종료)": "楼到达（PoC结束）", "무한 모드 · ": "无限模式 · ", "F 도달 (최고 ": "F到达 (最高 ", "남은 일수 소진": "剩余天数耗尽", "금 간 계단이 무너짐": "裂开的台阶塌了", "젖은 계단에서 감전": "在湿台阶上触电", "하트 소진": "心耗尽", "인사 평가 결과": "人事考核结果", "회 ×": "次 ×", "층 승급": "楼升职", "인사 평가표": "人事考核表", "결과 이미지를 저장했습니다": "已保存结果图片", "이미지 저장에 실패했습니다": "图片保存失败", "명문대, 자격증, 인턴 세 번. 겨우 들어온 대기업.": "名牌大学、证书、三次实习。好不容易进了大企业。", "오늘도 야근이다.": "今天又是加班。", "그런데 책상 위에 떨어진 통보 한 장.": "然而，桌上落下一张通知。", "\"30일 안에 승급 못 하면… 잘린다고?!\"": "\"30天内升不了职……就要被炒？！\"", "\"좋아. 꼭대기까지 올라가 주지.\"": "\"好。我就爬到顶给你们看。\"", "\"그리고 이 회사를… 통째로 날려 버리겠어.\"": "\"然后……把这家公司整个炸飞。\"", "구조조정까지 30일.": "距离裁员还有30天。", "\"오늘도 오른다. 꼭대기까지.\"": "\"今天也要爬。爬到顶。\"", "100층. 아무도 와 본 적 없는 꼭대기.": "100楼。从没有人到过的顶层。", "\"이걸로… 끝이다.\"": "\"这样……就结束了。\"", "\"…어? 꿈…이었나?\"": "\"……咦？是……梦吗？\"", "구조조정까지 D-30. …오늘도 출근이다.": "距离裁员 D-30。……今天也要上班。", "탭 · 건너뛰기": "点击 · 跳过", "Enter · 건너뛰기": "Enter · 跳过", "화면을 탭하면 시작 (소리 켜짐)": "点击屏幕开始（有声音）", "아무 키나 누르거나 클릭하면 시작 (소리 켜짐)": "按任意键或点击开始（有声音）", "업무 시작!": "开始上班！", "대기업 생존 액션": "大企业生存动作游戏", "인턴십": "实习", "인턴십 ": "实习 ", "인턴 과제 ": "实习任务 ", "시작": "开始", "다음 과제": "下一项", "합격": "合格", "인턴 수료": "实习结业", "과제 건너뛰기": "跳过任务", "계단 ": "还剩台阶 ", "칸 더": "格", "남은 업무 ": "剩余工作 ", "레이저가 지나갈 때까지 버티기": "激光扫过之前别动", "플래시를 맞으며 계단 ": "顶着闪光再爬 ", "축하해요. 수료증은 없어요. 정규직 전환은 업무 시작에서 직접 증명하세요": "恭喜。没有结业证书。想转正，去\"开始上班\"里自己证明", "인턴 첫날이죠? 계단은 오르라고 있는 거예요. 엘리베이터는 정규직 전용이고요": "实习第一天吧？楼梯是用来爬的。电梯只给正式员工用", "결재판이 날아와요. 막으세요. 맞으면 결재 대신 병원비가 나와요": "审批板飞过来了。挡住。被砸中可就不是批文，是医药费了", "옆 팀 인턴이에요. 당신 자리 노리는 중이고요. 등 뒤는 알아서 지키세요, 다들 그렇게 살아요": "隔壁组的实习生，正盯着你的位子。背后自己看好，大家都是这么活的", "부장님 커피예요. 막지 마세요. 그걸 쳐내는 인턴은 아마 당신이 처음일 거예요": "这是部长的咖啡。别挡。敢把它打飞的实习生，你大概是第一个", "형광등이 깜박이면 위를 보세요. 모니터가 떨어지는 건 시설팀 탓이지만, 맞는 건 당신 탓이에요": "日光灯一闪就往上看。显示器掉下来是后勤的锅，被砸中是你的锅", "전화는 두 번째 벨에 받으세요. 첫 벨에 받으면 할 일 없는 사람처럼 보여요": "电话响第二声再接。第一声就接，显得你很闲", "서류는 머리 위로 넘어가서 반대쪽을 쳐요. 던진 사람 말고 맞을 쪽을 보세요. 책임 소재처럼요": "文件会从头顶飞过去打另一侧。看落点，别看谁扔的。跟甩锅一样", "포스트잇은 한 번 막아서는 안 끝나요. 우리 회사 업무처럼요. 색깔이 남은 횟수예요": "便利贴挡一次可没完。跟这公司的活儿一样。颜色就是剩余次数", "서류가방은 \"펑\" 할 때 막으세요. 일찍 막으면 오버, 늦게 막으면 무능이에요": "公文包\"砰\"的时候挡。早了叫用力过猛，晚了叫能力不行", "스테이플러는 돌아와요. 한 번 막고 끝났다고 웃지 마세요. 반려된 보고서처럼 꼭 돌아와요": "订书机会飞回来。挡一次别急着笑。跟被退回的报告一样，一定会回来", "종이비행기는 꾹 누르고 계세요. 끝까지요. 야근처럼 중간에 손 떼면 다 날아가요": "纸飞机要一直按住。按到最后。跟加班一样，中途松手就全飞了", "편지는 세 통이에요. 한 통 막았다고 퇴근 준비하지 마세요": "信有三封。挡了一封别就开始收拾下班", "의자가 계단을 튀어 내려와요. 내 칸에 올 때 막거나 한 칸 올라가 피하세요. 의자 싸움은 원래 이래요": "椅子顺着台阶弹下来。落到你那格时挡，或者往上爬一格躲开。抢椅子本来就这么凶", "보라색 칸에선 반대로 누르세요. 회사에선 시킨 반대로 해야 할 때도 있어요. 오늘만요": "紫色格子要按反方向。在公司偶尔也得反着来。仅限今天", "금 간 계단에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요": "裂开的台阶上别歇。1.5秒就塌。当然，本来也不许歇", "내려가는 에스컬레이터예요. 가만히 있으면 밀려나요. 커리어도 똑같아요": "这是下行扶梯。站着不动就会被推下去。职业生涯也一样", "젖은 계단엔 전기가 흘러요. 불꽃이 튀면 기다리세요. 인턴은 산재 처리도 안 돼요": "湿台阶带电。冒火花就等着。实习生可不算工伤", "하늘색 칸은 5초 있다가 1초 사라져요. 깜박이면 기다리세요. 당신 계약처럼요": "天蓝色格子存在5秒，消失1秒。闪了就等。跟你的合同一样", "상사의 눈이에요. 레이저가 지나갈 땐 가만히 있으세요. 움직이면 찍혀요. 원래 그래요": "上司之眼。激光扫过时别动。一动就被盯上。向来如此", "카메라 플래시는 아무 해도 없어요. 사내 홍보용이에요. 인턴은 사진에 안 나오니까 그냥 오르세요": "相机闪光没有伤害，是公司宣传用的。实习生不会上照片，接着爬就行", "오, 해냈네요. 기대를 안 해서 더 놀랍네요": "哦，做到了。正因为没人指望，才更意外", "합격이에요. 축하는 따로 안 해 드려요": "合格。祝贺就不单独给了", "잘했어요. 정규직 전환이랑은 상관없지만요": "做得好。不过跟转正没关系", "이 정도는 다들 해요. 그래도 해냈으니 다음 거요": "这种程度大家都会。不过你做到了，下一个", "통과. 커피는 셀프예요": "通过。咖啡自己倒", "좋아요. 이걸 칭찬으로 듣진 마세요": "不错。别当成表扬", "다시요. 다들 한 번에 하던데": "再来。别人都是一次过的", "괜찮아요, 인턴이잖아요. 아직은요": "没事，你是实习生嘛。暂时还是", "그걸 맞네요. 신기하다": "这都能被打中。真稀奇", "방금 건 못 본 걸로 할게요. 한 번만요": "刚才那个我就当没看见。仅此一次", "다시 해 보세요. 어차피 무급이라 시간은 많잖아요": "再试试。反正没工资，你有的是时间", "설명 읽으셨죠? 읽기만 하셨구나": "说明看了吧？哦，只是看了啊", "인사팀엔 말 안 할게요. 아마도요": "我不会告诉人事部。大概吧", "ESC · 메뉴": "ESC · 菜单", "걷기": "走路", "{R} 키로 앞으로, {L} 키로 뒤로. 오늘은 바닥에서만 움직여요": "按{R}前进，按{L}后退。今天只在地面上走", "여긴 복도라 계단이 없어요. 계단은 정규직 되면 실컷 오르세요. 오늘은 앞으로 걷기부터요": "这里是走廊，没有楼梯。转正以后随便你爬。今天先从往前走开始", "바닥을 걸어와 옆에서 덤벼요. 덤비는 쪽 키로 막기": "从地面走过来，从旁边扑上来。按扑来那侧的键格挡", "바닥을 두 칸씩 튀며 굴러와요. 내 칸에 내려앉을 때 막거나, 한 칸 비켜서 피하기": "在地上两格两格地弹过来。落到你那格时格挡，或者让开一格", "의자가 튀어 와요. 내 칸에 올 때 막거나 비켜서 피하세요. 의자 싸움은 원래 이래요": "椅子弹过来了。落到你那格时挡住，或者让开。抢椅子本来就这么凶", "보라색 칸에서는 반대쪽 키를 눌러야 앞으로 가요 (\"반대로!\")": "在紫色格上要按反方向键才能前进（\"反过来！\"）", "금 간 바닥에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요": "裂开的地板上别歇。1.5秒就塌。当然，本来也不许歇", "쇠빛 칸에 가만히 서 있으면 뒤로 밀려요. 쉬지 말고 지나가기": "站在金属格上会被往回推。别停下，走过去", "에스컬레이터예요. 복도엔 계단이 없어서 바닥에 눕혀 놨어요. 가만히 있으면 밀려나요. 커리어도 똑같아요": "这是扶梯。走廊没楼梯，就把它放平了。站着不动就会被推回去。职业生涯也一样", "완벽!": "完美！", "그건 그냥 막은 거예요": "那只是挡住而已", "보낸 커피 ": "放过的咖啡 ", "완벽 막기 ": "完美格挡 ", "플래시를 맞으며 ": "顶着闪光再走 ", "앞으로 ": "还要前进 ", "걸을 줄은 아시네요. 이력서에 적어도 되겠어요": "原来你会走路。可以写进简历了", "앞으로 가랬지 춤추랬나요": "让你往前走，没让你跳舞", "걷기에서 막히는 인턴은 처음 봐요": "走路都能卡住的实习生，头一回见", "결재 세 번 받아냈네요. 우리 팀장님보다 빠르네요": "拿下三次审批。比我们组长还快", "결재판이 얼굴로 결재했네요": "审批板直接在你脸上批了", "두 번째 \"딱\"이라니까요. 숫자 세는 건 면접에서 봤는데": "是第二声\"啪\"。面试时你明明会数数", "막긴 했는데 결재는 반려예요": "挡是挡了，审批驳回", "옆 팀 인턴이 울면서 갔어요. 잘했어요, 아마도": "隔壁实习生哭着走了。干得好，大概吧", "벌써 자리 뺏겼네요. 빠르다": "位子已经被抢了。真快", "등 뒤를 보라니까요. 눈치 빠른 사람이 살아남아요": "让你看背后。会看眼色的人才能活下来", "막긴 했는데 그 인턴 아직 웃고 있어요": "挡是挡了，可那个实习生还在笑", "커피 세 잔이 무사히 부장님께 갔어요. 승진 확률 0.1% 올랐어요": "三杯咖啡平安送到部长手里。升职概率涨了0.1%", "부장님 커피를 쳤어요. 이력서 다시 쓰세요": "你把部长的咖啡打飞了。重新写简历吧", "막지 말라는 말이 그렇게 어려워요?": "\"别挡\"这两个字有那么难吗？", "모니터 살렸네요. 당신보다 비싼 건데": "显示器保住了。它比你值钱", "모니터가 당신보다 튼튼하네요": "显示器比你结实", "형광등 깜박일 때 뭐 하셨어요? 멍때리기?": "日光灯闪的时候你在干嘛？发呆？", "막긴 했는데 액정은 이미 금 갔어요": "挡是挡了，屏幕已经裂了", "두 번째 벨, 완벽해요. 전화 공포증은 없나 봐요": "第二声铃，完美。看来你不怕接电话", "전화를 얼굴로 받으셨어요": "你用脸接了电话", "벨 소리 두 번이요. 셀 수 있잖아요": "响两声。数到二你总会吧", "받긴 했는데 상대가 이미 끊었어요": "接是接了，对方已经挂了", "반대쪽에서 온다는 걸 아셨네요. 책임 회피 재능 있어요": "你知道它从另一边来。甩锅有天赋", "던진 사람만 보다가 맞았네요. 순진해라": "光盯着扔的人就挨了。真天真", "반대쪽이라니까요. 회사 생활 첫 교훈이에요": "说了是另一边。职场第一课", "막긴 했는데 서류에 커피 자국 남았어요": "挡是挡了，文件上留了咖啡渍", "포스트잇 다 처리했네요. 내일 또 붙어 있을 거예요": "便利贴都处理完了。明天还会再贴上", "포스트잇한테 졌어요. 종이한테요": "你输给了便利贴。一张纸", "색이 남은 횟수라니까요. 색맹 검사는 통과했잖아요": "颜色就是剩余次数。你视力检查不是过了吗", "떼긴 했는데 끈끈이가 남았어요": "撕是撕了，胶还在", "\"펑\"에 딱 맞췄네요. 폭탄 처리반 지원해 보세요": "正好卡在\"砰\"上。去报名拆弹组吧", "가방이 먼저 터졌네요. 당신 멘탈처럼": "包先炸了。跟你的心态一样", "\"똑, 똑\" 다음이 \"펑\"이에요. 리듬감 어디 갔어요": "\"嗒、嗒\"之后是\"砰\"。节奏感去哪了", "막긴 했는데 서류가 다 흩어졌어요": "挡是挡了，文件撒了一地", "두 번 다 막았네요. 반려 대응력 합격": "两次都挡住了。应对驳回能力合格", "돌아온다고 했잖아요. 보고서처럼": "说了会回来。跟报告一样", "한 번 막고 안심했죠? 회사 일은 늘 두 번 와요": "挡一次就放松了？公司的事总来两遍", "막긴 했는데 철심이 소매에 박혔어요": "挡是挡了，钉子扎进袖子了", "끝까지 누르고 있었네요. 야근 체질이에요": "一直按到最后。天生加班体质", "중간에 손 뗐죠? 칼퇴 마인드 보이네요": "中途松手了吧？准点下班的心思藏不住", "꾹 누르고 있으라는 게 그렇게 힘들어요?": "一直按着有那么难吗？", "세 통 다 받았네요. 해고 통지서는 아니었어요, 이번엔": "三封都接住了。这次不是解雇通知", "세 통이라니까요. 두 통에서 퇴근하셨네요": "说了三封。你两封就下班了", "박자 맞춰서요. 노래방은 잘 가시잖아요": "跟着节拍。KTV你不是挺行的吗", "막긴 했는데 박자가 엇나갔어요": "挡是挡了，节拍错了", "의자를 지켰네요. 이 회사에서 가장 중요한 능력이에요": "守住了椅子。这家公司最重要的能力", "의자에 깔렸네요. 의자 싸움에서 졌어요": "被椅子压了。抢椅子输了", "내 칸에 올 때라니까요. 미리 막으면 허공이에요": "落到你那格时挡。早了就是挡空气", "막긴 했는데 의자 바퀴가 하나 빠졌어요": "挡是挡了，椅子掉了一个轮子", "반대로 잘 가네요. 시킨 반대로 하는 건 원래 잘하셨죠": "反着走得不错。你本来就擅长反着来吧", "보라색이라니까요. 색까지 칠해 드렸는데": "说了是紫色。颜色都给你涂了", "반대로요, 반대로. 평소처럼 하면 안 돼요": "反着来，反着来。别跟平时一样", "무너지기 전에 지나갔네요. 회사 생활 요약이에요": "塌之前过去了。职场生活总结", "바닥이 무너졌어요. 쉬지 말랬잖아요": "地板塌了。说了别歇", "1.5초요. 커피 한 모금도 안 되는 시간이에요": "1.5秒。连一口咖啡都不够", "밀려나지 않았네요. 커리어도 이렇게만 하세요": "没被推回去。职业生涯也这样就好", "가만히 있다 밀렸네요. 승진도 이렇게 밀려요": "站着不动就被推回去了。升职也是这样", "쉬지 말고 지나가라니까요. 걷는 건 1번 과제였어요": "让你别停。走路是第一课", "감전 안 됐네요. 산재 서류 안 써서 인사팀이 기뻐해요": "没触电。不用写工伤报告，人事部很开心", "지지직. 불꽃 튀면 기다리라니까요": "滋滋滋。说了冒火花就等", "전기 흐를 때 들어가셨어요. 용기는 인정해요": "通电时你踩上去了。勇气可嘉", "기다렸다 건넜네요. 인내심 가산점이에요": "等了再过。耐心加分", "칸이 없는데 밟으셨어요. 자신감은 좋네요": "格子都没了你还踩。自信倒是挺足", "깜박이면 기다리라니까요. 계약 갱신처럼요": "闪了就等。跟续合同一样", "상사 눈에 안 띄었네요. 직장인 최고의 덕목이에요": "没被上司注意到。打工人最高美德", "찍혔어요. 다음 인사 평가 기대하세요": "被盯上了。期待你的下次考核吧", "레이저 지나갈 땐 가만히요. 숨도 참으면 더 좋고요": "激光扫过时别动。最好连气都别喘", "사진엔 안 나왔지만 잘 걸었어요. 원래 인턴은 안 나와요": "照片里没你，但走得不错。实习生本来就不上照片", "플래시는 해가 없다니까요. 그걸로 넘어지는 것도 재능이에요": "闪光没伤害。被它绊倒也算一种天赋", "눈부셔도 걸으라니까요. 회사는 원래 눈부셔요": "晃眼也要走。公司本来就晃眼", "느리게 ×¼": "慢放 ×¼", "지금! ": "现在！", "보내세요!": "放过它！", "일 안 하세요?": "不干活吗？", "근무 태만!": "消极怠工！", "3초 서 있으면 다 보여요. 계단은 서 있으라고 있는 게 아니에요": "站3秒大家都看得见。楼梯不是让你站着的"},
};
let LANG = (function () {
  const q = params.get('lang');
  if (LANGS.indexOf(q) >= 0) return q;
  try { const s = localStorage.getItem('stairs_lang'); if (LANGS.indexOf(s) >= 0) return s; } catch (e) {}
  if (BOT) return 'ko';
  const n = String(navigator.language || '').toLowerCase();
  return n.indexOf('ko') === 0 ? 'ko' : n.indexOf('zh') === 0 ? 'zh' : n ? 'en' : 'ko';
})();
function T(s) { if (LANG === 'ko' || typeof s !== 'string') return s; const d = I18N[LANG]; return Object.prototype.hasOwnProperty.call(d, s) ? d[s] : s; }
function RN(i) { return T(CONFIG.rankNames[i]); }   // 화면에 보이는 직급 이름
function fontFamily() { return LANG === 'zh' ? '"Noto Sans SC", "Microsoft YaHei", "PingFang SC", "Noto Sans KR", sans-serif' : '"Noto Sans KR", sans-serif'; }
function applyLangDom() {   // 화면 밖 글자 (탭 제목, 터치 버튼, 세로 안내). 문서가 없는 곳(node 검사)에서는 건너뛴다
  try {
    document.documentElement.lang = LANG === 'zh' ? 'zh-CN' : LANG;
    document.title = T('승급의 계단');
    ['parryL', 'parryR'].forEach(function (id) { const b = document.getElementById('t-' + id); if (b) b.setAttribute('aria-label', id === 'parryL' ? '◀ ' + T('막기') : T('막기') + ' ▶'); });   // 그림 버튼: 글은 읽기용 이름으로만 (막는 방향 포함)
    const rot = document.getElementById('rotate'); if (rot) rot.innerHTML = T('📱↻<br>화면을 세로로 돌려 주세요');
  } catch (e) {}
}
function cycleLang() {
  LANG = LANGS[(LANGS.indexOf(LANG) + 1) % LANGS.length];
  try { localStorage.setItem('stairs_lang', LANG); } catch (e) {}
  log('lang ' + LANG); applyLangDom();
}
// ==I18N-END==
const MUTE_PARAM = params.get('mute') === '1';
let SEED = params.has('seed') ? parseInt(params.get('seed'), 10) : NaN;
if (!isFinite(SEED)) SEED = (Date.now() & 0x7fffffff);

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;

/* ---------------------------------------------------------------------
 * 시험용 장치
 * ------------------------------------------------------------------- */
const assetErrors = [];
const logArr = [];
const S = window.__stairs = {
  ready: false, screen: 'title', floor: 1, rank: CONFIG.rankNames[0], hearts: CONFIG.maxHearts,
  days: CONFIG.startDays, score: 0, maxMult: 1, steps: 0,
  assetErrors: assetErrors, audioFormat: 'none', log: logArr,
  finalFloor: CONFIG.finalFloor, finalRank: CONFIG.rankNames[CONFIG.promoteFloors.length],
};
function log(msg) {
  logArr.push((run ? run.time.toFixed(2) : '0.00') + ' ' + msg);
  if (logArr.length > 500) logArr.shift();
}

/* ---------------------------------------------------------------------
 * 캔버스
 * ------------------------------------------------------------------- */
// 에셋 밀도: 2면 논리 해상도(320x180)의 2배로 그린 픽셀 아트를 절반 크기로 그린다 (sprite_definition.pixel_scale)
const PX = (window.SPRITE_DEF && window.SPRITE_DEF.pixel_scale) || 1;
const canvas = document.getElementById('game');
let ctx = canvas.getContext('2d');
let scale = 1;
const VIEW = { x0: 0, w: W, hudY: 0 };   // 보이는 판의 가로 범위 (논리 좌표). 휴대폰 세로로 판을 할 때만 좁아진다
const CROP_MIN_W = 100;         // 세로 화면에서 보이는 판의 가장 좁은 폭
let cropOn = false;
function wantCrop() {   // 휴대폰 세로 + 보통 · 무한 모드를 하는 중 (메뉴 · 일시정지 · 인턴십은 판 전체를 보인다: 글이 화면 폭에 맞춰져 있어서)
  try { return TOUCH && window.innerHeight > window.innerWidth && screen === 'play' && !menuMode() && !!run && !run.intern && (run.mode === 'normal' || run.mode === 'endless'); }
  catch (e) { return false; }   // 처음 resize() 때는 아직 screen · run 이 없다
}
function touchB() {   // 터치 버튼 크기: 화면 짧은 쪽의 약 27%를 20px 단위로 맞춘다 (픽셀이 고르게 커지게). 80~140px
  return Math.max(80, Math.min(140, Math.round(Math.min(window.innerWidth, window.innerHeight) * 0.27 / 20) * 20));
}
function touchPadH() { return Math.round(touchB() * 2.08 + 24); }   // 세로 화면에서 버튼 두 줄(막기 · 오르기)이 차지하는 높이
function phoneSideways() { return window.innerWidth > window.innerHeight && window.innerHeight <= 500; }   // 휴대폰을 가로로 든 때 (태블릿은 그대로 둔다)
function resize() {
  if (TOUCH) {   // 휴대폰: 화면을 꽉 채운다 (정수 배율이면 검은 테두리가 너무 넓다). 그림은 기기 픽셀 배율로 그려 또렷하게
    // 세로 화면: 판은 위, 버튼은 아래 빈 곳에 둔다 (판 아래에 버튼 자리만큼 띄운다)
    const pad = window.innerHeight > window.innerWidth ? touchPadH() : 0;
    let fit = Math.min(window.innerWidth / W, (window.innerHeight - pad) / H);
    cropOn = wantCrop(); VIEW.x0 = 0; VIEW.w = W;
    if (cropOn) {   // 세로 화면에서 판을 하는 동안: 버튼 위 빈 곳을 높이로 꽉 채우고, 양옆은 플레이어(가운데) 둘레만 보인다
      fit = (window.innerHeight - pad) / H;
      VIEW.w = Math.min(W, window.innerWidth / fit);
      if (VIEW.w < CROP_MIN_W) { VIEW.w = CROP_MIN_W; fit = window.innerWidth / CROP_MIN_W; }   // 너무 좁으면 덜 키운다
      VIEW.x0 = W / 2 - VIEW.w / 2;
      VIEW.hudY = (8 + touchB() * 0.5 + 4) / fit;   // 명판은 왼쪽 위 일시정지 버튼 아래로
    }
    canvas.style.marginBottom = pad + 'px';
    const k = Math.max(1, Math.ceil(fit * (window.devicePixelRatio || 1)));
    scale = k; canvas.width = Math.ceil(VIEW.w * k); canvas.height = H * k;
    canvas.style.width = (VIEW.w * fit) + 'px'; canvas.style.height = (H * fit) + 'px';
    ctx.setTransform(k, 0, 0, k, -VIEW.x0 * k, 0); ctx.imageSmoothingEnabled = false;
    return;
  }
  // 아트 픽셀이 화면 픽셀에 딱 맞도록 배율을 PX의 배수로 고른다 (창이 너무 작으면 1배)
  const k = Math.floor(Math.min(window.innerWidth / (W * PX), window.innerHeight / (H * PX)));
  scale = k >= 1 ? k * PX : Math.max(1, Math.floor(Math.min(window.innerWidth / W, window.innerHeight / H)));
  canvas.width = W * scale; canvas.height = H * scale;
  canvas.style.width = (W * scale) + 'px'; canvas.style.height = (H * scale) + 'px';
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.imageSmoothingEnabled = false;
}
window.addEventListener('resize', resize);
resize();

/* ---------------------------------------------------------------------
 * 에셋 로딩 (실패해도 멈추지 않음)
 * ------------------------------------------------------------------- */
const DEF = window.SPRITE_DEF || null;
if (!DEF) assetErrors.push('SPRITE_DEF:missing');
const D = DEF || { sprites: {}, images: {}, sounds: {} };
const ASSET_DIR = (D.assets_dir || 'assets').replace(/\/$/, '');
const SPRITE_IDS = ['player', 'rival', 'projectiles', 'warning', 'stairs', 'hud_icons', 'props', 'commuter', 'sticky', 'staff', 'obstacles',
                    'cs_hero', 'cs_paper', 'cs_fx', 'cs_boom', 'cs_button', 'cs_hand'];   // cs_*: 컷신 (2배 밀도, tools/cutscenes/make_cutscenes.py)
const IMAGE_IDS = ['bg_zone1', 'bg_zone2', 'bg_zone3', 'bg_zone4', 'bg_zone5', 'title_bg', 'logo', 'bg_lobby', 'bg_result', 'bg_practice', 'bg_intern',
                   'cs_office_night', 'cs_office_fg', 'cs_desk_close', 'cs_desk_morning', 'cs_rage_bg', 'cs_window_tall', 'cs_ceo_room', 'cs_ceo_fg', 'cs_button_close', 'cs_tower_night', 'cs_office_morning', 'cs_office_morning_fg'];
const SOUND_IDS = ['bgm_loop', 'bgm_loop_tense', 'amb_office', 'sfx_step', 'sfx_parry', 'sfx_parry_perfect', 'sfx_hit', 'sfx_warning', 'sfx_promote', 'sfx_gameover', 'sfx_click', 'sfx_phone_ring', 'sfx_cue_clipboard', 'sfx_cue_rival', 'sfx_cue_paper', 'sfx_monitor_shatter', 'sfx_light_flicker', 'sfx_cue_coffee', 'sfx_stair_crack', 'sfx_camera_flash', 'sfx_cue_suitcase', 'bgm_stage1', 'bgm_stage2', 'bgm_stage3', 'bgm_stage4', 'bgm_stage5', 'sfx_electric',
                   'sfx_cue_stapler', 'sfx_cue_sticky', 'sfx_cue_airplane', 'sfx_gaze_warn', 'sfx_gaze_laser', 'sfx_vanish', 'sfx_escalator',
                   'sfx_cue_chair', 'sfx_cue_envelope',   // 새 장애물마다 다른 소리 (2026-11-25)
                   'sfx_cs_type', 'sfx_cs_slam', 'sfx_cs_stamp', 'sfx_cs_rage', 'sfx_cs_whoosh', 'sfx_cs_button', 'sfx_cs_boom', 'sfx_cs_alarm', 'sfx_cs_title'];   // 컷신
const A = { sprites: {}, images: {} };
let pending = 0;
let assetsReady = false;
function assetDone() {
  pending--;
  if (pending <= 0) { assetsReady = true; }
}
function loadImage(kind, id, def, store) {
  if (!def || !def.file) { assetErrors.push(kind + ':' + id + (def ? ':no-file' : ':no-def')); return; }
  const rec = { img: new Image(), ok: false, def: def, fw: def.frame_w || 0, fh: def.frame_h || 0 };
  store[id] = rec;
  pending++;
  rec.img.onload = function () {
    rec.ok = true;
    if (kind === 'sprite' && !(rec.fw > 0 && rec.fh > 0)) { rec.ok = false; assetErrors.push('sprite:' + id + ':no-frame-size'); }
    assetDone();
  };
  rec.img.onerror = function () { assetErrors.push(kind + ':' + id + ':' + def.file); assetDone(); };
  rec.img.src = ASSET_DIR + '/' + def.file;
}
SPRITE_IDS.forEach(function (id) { loadImage('sprite', id, D.sprites && D.sprites[id], A.sprites); });
IMAGE_IDS.forEach(function (id) { loadImage('image', id, D.images && D.images[id], A.images); });
if (pending === 0) assetsReady = true;
setTimeout(function () { assetsReady = true; }, 8000);

function rowOf(def, variant) {
  const v = def.variants;
  if (!v) return 0;
  if (Array.isArray(v)) { const i = v.indexOf(variant); return i < 0 ? 0 : i; }
  return (variant in v) ? v[variant] : 0;
}

/* drawSprite: 로드 실패 시 색 사각형(fallback) */
function drawSprite(id, variant, anim, t, x, y, o) {
  o = o || {};
  const sc = o.scale || 1;
  const rec = A.sprites[id];
  const usable = !!(rec && rec.ok && rec.fw > 0 && rec.fh > 0);
  let dw, dh;
  const ds = (rec && rec.def && rec.def.draw_scale) || 1;   // 시트마다 그릴 때 배율 (원래 해상도 그대로 넣은 그림을 같은 크기로, 2026-12-03)
  if (usable) { dw = o.dw || rec.fw * sc * ds / PX; dh = o.dh || rec.fh * sc * ds / PX; }
  else { dw = o.dw || (o.fw || 10) * sc; dh = o.dh || (o.fh || 10) * sc; }
  let dx = x, dy = y;
  const anc = o.anchor || 'bc';
  if (anc === 'bc') { dx = x - dw / 2; dy = y - dh; }
  else if (anc === 'c') { dx = x - dw / 2; dy = y - dh / 2; }
  else if (anc === 'tc') { dx = x - dw / 2; }
  dx = Math.round(dx * PX) / PX; dy = Math.round(dy * PX) / PX;
  if (!usable) {
    if (!o.nofb) { ctx.fillStyle = o.color || PAL.gray; ctx.fillRect(dx, dy, Math.round(dw), Math.round(dh)); }
    return false;
  }
  const row = rowOf(rec.def, variant);
  const an = rec.def.animations && rec.def.animations[anim];
  let col = 0;
  if (an && an.frames && an.frames.length) {
    let n = Math.floor(Math.max(0, t) * (an.fps || 1));
    if (ONCE.has(anim)) n = Math.min(n, an.frames.length - 1); else n = n % an.frames.length;
    col = an.frames[n];
  }
  if (o.rot || o.sx !== undefined || o.sy !== undefined || o.filter) {
    // 회전·눌림·필터: 그림 가운데를 기준으로 돌리고 줄인다
    ctx.save(); ctx.translate(dx + dw / 2, dy + dh / 2); ctx.rotate(o.rot || 0);
    ctx.scale((o.flip ? -1 : 1) * (o.sx === undefined ? 1 : o.sx), o.sy === undefined ? 1 : o.sy);
    if (o.filter) ctx.filter = o.filter;
    ctx.drawImage(rec.img, col * rec.fw, row * rec.fh, rec.fw, rec.fh, -dw / 2, -dh / 2, dw, dh);
    ctx.restore();
    return true;
  }
  if (o.flip) {
    ctx.save();
    ctx.translate(dx + dw, dy); ctx.scale(-1, 1);
    ctx.drawImage(rec.img, col * rec.fw, row * rec.fh, rec.fw, rec.fh, 0, 0, dw, dh);
    ctx.restore();
  } else {
    ctx.drawImage(rec.img, col * rec.fw, row * rec.fh, rec.fw, rec.fh, dx, dy, dw, dh);
  }
  return true;
}
function drawImg(id, x, y, w, h, fallback) {
  const rec = A.images[id];
  if (rec && rec.ok) { ctx.drawImage(rec.img, x, y, w, h); return true; }
  if (fallback) { ctx.fillStyle = fallback; ctx.fillRect(x, y, w, h); }
  return false;
}
function spScale(id, maxH) {
  const rec = A.sprites[id];
  if (!rec || !rec.ok) return 2;
  return Math.max(1, Math.floor(maxH / (rec.fh / PX)));
}

/* ---------------------------------------------------------------------
 * 사운드 (첫 입력 이후 재생, ogg 불가 시 mp3)
 * ------------------------------------------------------------------- */
const Snd = {
  unlocked: false, muted: MUTE_PARAM, vol: 0.5, format: 'none', loops: {}, pools: {}, rr: {},
};
(function detectFormat() {
  try {
    const a = document.createElement('audio');
    if (a.canPlayType('audio/ogg; codecs="vorbis"')) Snd.format = 'ogg';
    else if (a.canPlayType('audio/mpeg')) Snd.format = 'mp3';
  } catch (e) { Snd.format = 'none'; }
  S.audioFormat = Snd.format;
})();
function makeAudio(id) {
  if (Snd.format === 'none') return null;
  const d = D.sounds && D.sounds[id];
  if (!d || !d.files) { assetErrors.push('sound:' + id + (d ? ':no-files' : ':no-def')); return null; }
  const order = Snd.format === 'mp3' ? ['mp3', 'ogg'] : ['ogg', 'mp3'];
  const srcs = [];
  order.forEach(function (k) { if (d.files[k]) srcs.push(ASSET_DIR + '/' + d.files[k]); });
  if (!srcs.length) { assetErrors.push('sound:' + id + ':no-files'); return null; }
  const a = new Audio();
  a.preload = 'auto'; a.loop = !!d.loop;
  let i = 0;
  a.addEventListener('error', function () {
    if (i + 1 < srcs.length) { i++; a.src = srcs[i]; }
    else { a._failed = true; assetErrors.push('sound:' + id + ':' + srcs[i]); }
  });
  a.src = srcs[0];
  return a;
}
function loopEl(id) {
  if (!(id in Snd.loops)) Snd.loops[id] = makeAudio(id);
  return Snd.loops[id];
}
function sfx(id) {
  if (!Snd.unlocked || Snd.muted) return;
  try {
    if (!Snd.pools[id]) { Snd.pools[id] = [makeAudio(id), makeAudio(id), makeAudio(id)]; Snd.rr[id] = 0; }
    const pool = Snd.pools[id];
    const a = pool[Snd.rr[id] = (Snd.rr[id] + 1) % pool.length];
    if (!a || a._failed) return;
    a.volume = clamp(CONFIG.sfxVolume * Snd.vol, 0, 1);
    try { a.playbackRate = slowMo; a.preservesPitch = slowMo === 1; } catch (e) {}   // 인턴십 느린 시간: 박자 소리도 같이 느리게
    try { a.currentTime = 0; } catch (e) {}
    const p = a.play(); if (p && p.catch) p.catch(function () {});
  } catch (e) {}
}
let audioKey = null, audioSyncT = 0;
// 구간(20층)마다 다른 음악: 1~20 사무실, 21~40 개방형, 41~60 회의실, 61~80 임원층, 81~100 CEO실 (없으면 기존 루프)
const STAGE_BGM = ['bgm_stage1', 'bgm_stage2', 'bgm_stage3', 'bgm_stage4', 'bgm_stage5'];
function desiredBgm() {
  if (screen === 'result' || screen === 'cutscene') return null;   // 컷신은 효과음과 사무실 소리만
  if ((screen === 'play' || screen === 'pause') && run) {
    const id = STAGE_BGM[Math.min(4, Math.floor((run.floor - 1) / 20))];   // 배경 구간(61~99층 한 구간)과 달리 음악은 20층마다
    if (D.sounds && D.sounds[id]) return id;
    if (run.floor >= CONFIG.tenseFloor) return 'bgm_loop_tense';
  }
  return 'bgm_loop';
}
function syncAudio(force) {
  if (!Snd.unlocked) return;
  const key = desiredBgm() + '|' + Snd.muted + '|' + Snd.vol + '|' + (screen === 'pause');
  if (!force && key === audioKey && time - audioSyncT < 1) return;
  audioKey = key; audioSyncT = time;
  const want = {};
  if (!Snd.muted) {
    const b = desiredBgm();
    if (b) want[b] = CONFIG.bgmVolume * (screen === 'pause' ? 0.4 : 1);
    want.amb_office = CONFIG.ambVolume;
  }
  ['bgm_loop', 'bgm_loop_tense', 'amb_office'].concat(STAGE_BGM).forEach(function (id) {
    if (id.indexOf('bgm_stage') === 0 && !(id in want) && !(id in Snd.loops)) return;   // 안 쓴 구간 음악은 만들지 않는다
    const a = loopEl(id);
    if (!a || a._failed) return;
    if (id in want) {
      a.volume = clamp(want[id] * Snd.vol, 0, 1);
      if (a.paused) { const p = a.play(); if (p && p.catch) p.catch(function () {}); }
    } else if (!a.paused) a.pause();
  });
}
function unlockAudio() {
  if (Snd.unlocked) return;
  Snd.unlocked = true;
  syncAudio(true);
}

/* ---------------------------------------------------------------------
 * 저장
 * ------------------------------------------------------------------- */
const save = { floor: 1, score: 0, endless: 0 };
try {
  save.endless = parseInt(localStorage.getItem('stairs_best_endless'), 10) || 0;   // 무한 모드 최고 층은 따로
  save.floor = parseInt(localStorage.getItem('stairs_best_floor'), 10) || 1;
  save.score = parseInt(localStorage.getItem('stairs_best_score'), 10) || 0;
} catch (e) {}
function writeSave() {
  try {
    localStorage.setItem('stairs_best_floor', String(save.floor));
    localStorage.setItem('stairs_best_score', String(save.score));
    localStorage.setItem('stairs_best_endless', String(save.endless));
  } catch (e) {}
}

/* ---------------------------------------------------------------------
 * 상태
 * ------------------------------------------------------------------- */
let screen = 'title';
let cs = null;   // 재생 중인 컷신 { id, t, onEnd, fired }
let time = 0;
let focus = 0;
let run = null;
let result = null;
let resultLock = 0;
let settingsOpen = false;
/* 조작 키 (설정 › 키 변경에서 바꾼다. 이 브라우저에 기억). ESC는 늘 일시정지·뒤로이고 다른 동작에 줄 수 없다 */
const KEY_DEFAULTS = { stepL: 'ArrowLeft', stepR: 'ArrowRight', parryL: 'KeyZ', parryR: 'KeyC', pause: 'Escape' };
const KEY_ACTIONS = [['stepL', '왼쪽 오르기'], ['stepR', '오른쪽 오르기'], ['parryL', '왼쪽 패링'], ['parryR', '오른쪽 패링'], ['pause', '게임 멈추기']];
const KEY_NAMES = {
  ArrowLeft: '←', ArrowRight: '→', ArrowUp: '↑', ArrowDown: '↓', Escape: 'ESC', Space: 'Space', Enter: 'Enter', NumpadEnter: 'N Enter', Backspace: 'Back',
  ShiftLeft: 'L Shift', ShiftRight: 'R Shift', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Quote: "'", BracketLeft: '[', BracketRight: ']',
  Backslash: '\\', Minus: '-', Equal: '=', Backquote: '`', NumpadAdd: 'N+', NumpadSubtract: 'N-', NumpadMultiply: 'N*', NumpadDivide: 'N/', NumpadDecimal: 'N.',
  Insert: 'Ins', Delete: 'Del', Home: 'Home', End: 'End', PageUp: 'PgUp', PageDown: 'PgDn',
};
function keyAllowed(c) { return Object.prototype.hasOwnProperty.call(KEY_NAMES, c) || /^(Key[A-Z]|Digit[0-9]|Numpad[0-9])$/.test(c); }   // Ctrl·Alt·F1~F12·Tab 등 브라우저가 쓰는 키는 뺀다
function keyName(c) { return KEY_NAMES[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'N'); }
let KEYS = (function () {
  const k = Object.assign({}, KEY_DEFAULTS);
  try {
    const v = JSON.parse(localStorage.getItem('stairs_keys') || '{}');
    for (const a in k) if (typeof v[a] === 'string' && keyAllowed(v[a]) && (a === 'pause' || v[a] !== 'Escape')) k[a] = v[a];
  } catch (e) {}
  const used = Object.keys(k).map(function (a) { return k[a]; });
  return new Set(used).size === used.length ? k : Object.assign({}, KEY_DEFAULTS);
})();
let keysOpen = false, keyWait = null, keyNote = '';   // 키 변경 창, 새 키를 기다리는 동작, 안내 한 줄
function saveKeys() { if (run) run.held = [false, false]; try { localStorage.setItem('stairs_keys', JSON.stringify(KEYS)); } catch (e) {} }
function bindKey(c) {   // 이미 쓰는 키를 고르면 두 동작의 키를 서로 바꾼다
  const a = keyWait; keyNote = '';
  if (c === 'Escape') { keyWait = null; if (a === 'pause') { KEYS.pause = 'Escape'; saveKeys(); } return; }
  if (!keyAllowed(c)) { keyNote = '쓸 수 없는 키예요. 다른 키를 눌러 주세요'; return; }
  const other = Object.keys(KEYS).filter(function (k) { return k !== a && KEYS[k] === c; })[0];
  if (other && KEYS[a] === 'Escape') { keyNote = '이미 쓰고 있는 키예요. 다른 키를 눌러 주세요'; return; }
  if (other) KEYS[other] = KEYS[a];
  KEYS[a] = c; keyWait = null; saveKeys(); sfx('sfx_click');
}
function openKeys() { keysOpen = true; keyWait = null; keyNote = ''; focus = 0; }
function closeKeys() { keysOpen = false; keyWait = null; focus = 0; }
function KT(s) {   // 글 속의 {L} {R} {PL} {PR} {P}를 지금 키 이름으로
  return T(s).replace(/\{(L|R|PL|PR|P)\}/g, function (m, k) { return keyName(KEYS[{ L: 'stepL', R: 'stepR', PL: 'parryL', PR: 'parryR', P: 'pause' }[k]]); });
}
let helpOpen = false; // 조작법 화면
let QA_HOOK = null;   // QA: 그리기 자리를 알린다 (평소에는 null. tools/qa_physics.js가 쓴다)
let demo = null;      // 장애물 보기 (조작법·결과 화면에서 연다)
let runCount = 0;
let toastText = '', toastUntil = 0;
const padUntil = [0, 0, 0, 0]; // ←, →, Z, C 키 아이콘 발광
let st = null; // 계단 생성기

function newStairs(seed) {
  st = { rng: mulberry32(seed ^ 0x9e3779b1), dirs: [], x: [0], runLen: 0 };
}
function ensureStairs(n) {
  while (st.dirs.length < n) {
    let d;
    if (st.dirs.length === 0) { d = st.rng() < 0.5 ? -1 : 1; st.runLen = 1; }
    else {
      const last = st.dirs[st.dirs.length - 1];
      if (st.runLen >= CONFIG.stairRunMax || st.rng() >= CONFIG.stairKeepProb) { d = -last; st.runLen = 1; }
      else { d = last; st.runLen++; }
    }
    st.dirs.push(d);
    st.x.push(st.x[st.x.length - 1] + d * CONFIG.stepW);
  }
}
function dirAt(i) { if (run && run.flat) return 1; ensureStairs(i + 1); return st.dirs[i]; }
function stairX(i) { if (run && run.flat) return i * CONFIG.stepW; ensureStairs(i + 1); return st.x[i]; }
function stairY(i) { return run && run.flat ? 0 : -i * CONFIG.stepH; }   // 칸 윗면 높이 (인턴십의 평평한 바닥은 모두 0)
function flatTile(kind, i) { return !!(run.tiles && run.tiles[kind] && run.tiles[kind].indexOf(i) >= 0); }   // 인턴십: 그 과제에 필요한 칸만
function floorOfSteps(n) { return 1 + Math.floor(n / CONFIG.stairsPerFloor); }
function zoneOf(f) { return f <= 20 ? 1 : f <= 40 ? 2 : f <= 60 ? 3 : f <= 99 ? 4 : 5; }

// mode: 'normal'(1~100층), 'endless'(무한: 1층부터 모든 장애물, 끝없음), 'practice'(연습: 제자리에서 막기만, 시간 제한·게임 오버 없음)
// 한 판의 상태를 새로 만든다 (계단 생성기 st도 새로). startRun과 장애물 보기(demo)가 같이 쓴다
function makeRun(seed, mode) {
  newStairs(seed);
  const r = {
    seed: seed, rng: mulberry32(seed), decor: mulberry32(seed ^ 0x5bd1e995),
    time: 0, steps: 0, floor: 1, rankIdx: 0,
    hearts: CONFIG.maxHearts, days: CONFIG.startDays,
    score: 0, combo: 0, mult: 1, maxMult: 1, maxCombo: 0, parries: 0, lastKind: null,
    nextAttack: CONFIG.firstAttackDelay, lastImpact: -9,
    projs: [], sparks: [], texts: [], leavers: [],
    parryStart: [-9, -9], parryEnd: [-9, -9], parryCd: [0, 0],
    hitTimer: 0, stepTimer: 0, lastStepT: -9, downT: -9, parryHitT: -9, parryHitSide: 0, parryVar: 0, shake: 0, flash: 0,   // lastStepT: 마지막으로 오른 때 (그리기용)
    pvx: 0, pvy: 0, camX: 0, camY: 0,
    facing: dirAt(0), animState: '', animStart: 0,
    botT: 0, ended: null, endTimer: 0, rivalIdx: 8,
    crackT: 0, nextFlash: CONFIG.flashGap, camFlash: null, shockCycle: -1,
    mode: mode, hits: 0, forceType: null,
    escT: 0, gazeT0: null, gazeHitCycle: -1, gazeKey: -1, vanishPhase: 0, held: [false, false], fallers: [],   // fallers: 계단 장애물에 당한 경쟁 사원   // 새 장애물 상태, held = Z·C를 누르고 있는지
  };
  if (mode === 'practice') {                   // 연습: 층 바닥이 있는 칸에 서서 시작, 카메라도 바로 그 자리
    r.steps = (CONFIG.practiceFloor - 1) * CONFIG.stairsPerFloor; r.floor = CONFIG.practiceFloor;
    r.pvx = r.camX = stairX(r.steps); r.pvy = r.camY = stairY(r.steps); r.facing = dirAt(r.steps);
  }
  return r;
}
function startRun(mode) {
  if (typeof mode !== 'string') mode = 'normal';
  const seed = SEED + runCount; runCount++;
  run = makeRun(seed, mode);
  screen = 'play'; focus = 0; settingsOpen = false; closeKeys();
  log('run start seed=' + seed + ' mode=' + mode);
}

/* ---------------------------------------------------------------------
 * 게임 규칙
 * ------------------------------------------------------------------- */
function diffT(r) {   // 보통은 20층 구간마다, 무한은 60층에 걸쳐 끝까지, 연습은 가운데 값으로 고정
  if (r.mode === 'endless') return clamp((r.floor - 1) / CONFIG.endlessRampFloors, 0, 1);
  if (r.mode === 'practice') return CONFIG.practiceDiff;
  return clamp(((r.floor - 1) % 20) / 19, 0, 1);
}   // 승급 구간(20층)마다 다시 쉬워진다
function drainMult(r) { return lerp(CONFIG.drainStart, r.mode === 'normal' ? CONFIG.normalDrainEnd : CONFIG.drainEnd, diffT(r)); }
function attackInterval(r) {
  const base = lerp(CONFIG.attackIntervalStart, CONFIG.attackIntervalEnd, diffT(r)) * (r.mode === 'normal' ? CONFIG.normalAttackEase : 1) / CONFIG.attackRate;
  return base * (1 + (r.rng() * 2 - 1) * CONFIG.attackJitter);
}
function addText(s, x, y, color) { run.texts.push({ s: s, x: x, y: y, t: 0, color: color || PAL.text }); }
function playerScreenX() { return Math.round(160 + (run.pvx - run.camX)); }
const PLAYER_Y = 128;

function keyStep(dir) {
  padUntil[dir < 0 ? 0 : 1] = time + 0.12;
  doStep(dir);
}
function keyParry(side) {
  padUntil[side < 0 ? 2 : 3] = time + 0.12;
  doParry(side);
}
function tileShare(v) { return v * (run && run.mode === 'normal' && !run.fullTiles ? CONFIG.normalTileShare : 1); }   // 보통 모드는 계단 장애물 칸이 25% 적다 (2026-12-03). 장애물 보기 장면은 그 칸을 보여 주려고 그대로
// 금 간 계단: 21층부터 일부 칸 (층이 바뀌는 칸은 빼고, 칸 번호로 정해져 매번 같다)
// 젖은 계단(WET HAZARD): 30층부터 일부 칸 (층이 바뀌는 칸, 금 간 칸은 빼고, 칸 번호로 정해져 매번 같다)
function isWet(i) {
  if (run && run.flat) return flatTile('wet', i);
  if (run && run.mode === 'practice') return false;   // 연습 모드에는 계단 장애물이 없다
  const from = run && run.mode === 'endless' ? 3 : CONFIG.wetFromFloor;
  if (floorOfSteps(i) < from || i % CONFIG.stairsPerFloor === 0 || isCracked(i)) return false;
  return (((i * 2246822519) >>> 0) % 1000) / 1000 < tileShare(CONFIG.wetShare);
}
// 전기 상태: live(지금 흐름), warn(곧 흐름, 불꽃), shockIn(다음에 흐르기까지 초)
function hz(n) { const x = Math.sin(n * 12.9898) * 43758.5453; return x - Math.floor(x); }   // 그리기용 고정 난수 (0~1, 게임 규칙과 무관)
function zap(x1, y1, x2, y2, core, glowC) {   // 번개 한 마디: 푸른 번짐 + 하얀 심 (아트 픽셀 단위)
  const n = Math.max(1, Math.round(Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1)) * PX));
  for (let k = 0; k <= n; k++) {
    const x = Math.round((x1 + (x2 - x1) * k / n) * PX) / PX, y = Math.round((y1 + (y2 - y1) * k / n) * PX) / PX;
    rect(x - 0.5, y - 0.5, 1 + 1 / PX, 1 + 1 / PX, glowC, 0.55); rect(x, y, 1 / PX, 1 / PX, core);
  }
}
function dashRect(x, y, w, h, c, a, ph) {   // 점선 테두리 (ph: 흐르는 위상)
  for (let t = 0; t < w; t += 2) if (Math.floor(t / 2 + ph) % 2 === 0) { rect(x + t, y, 1, 1 / PX * 2, c, a); rect(x + t, y + h - 1 / PX * 2, 1, 1 / PX * 2, c, a); }
  for (let t = 0; t < h; t += 2) if (Math.floor(t / 2 + ph) % 2 === 0) { rect(x, y + t, 1 / PX * 2, 1, c, a); rect(x + w - 1 / PX * 2, y + t, 1 / PX * 2, 1, c, a); }
}
function shockState(t) {
  const P = CONFIG.shockPeriod, ph = t % P, start = P - CONFIG.shockTime;
  return { live: ph >= start, warn: ph >= start - CONFIG.shockWarn && ph < start, shockIn: ph >= start ? 0 : start - ph, cycle: Math.floor(t / P) };
}
function isCracked(i) {
  if (run && run.flat) return flatTile('cracked', i);
  if (run && run.mode === 'practice') return false;   // 연습 모드에는 계단 장애물이 없다
  const from = run && run.mode === 'endless' ? 2 : CONFIG.crackFromFloor;   // 무한 모드는 2층부터
  if (floorOfSteps(i) < from || i % CONFIG.stairsPerFloor === 0) return false;
  return (((i * 2654435761) >>> 0) % 1000) / 1000 < tileShare(CONFIG.crackShare);
}
// 내려가는 에스컬레이터: 20층부터 일부 칸 (층이 바뀌는 칸, 금 간·젖은 칸은 빼고, 칸 번호로 정해진다)
function isEscalator(i) {
  if (run && run.flat) return flatTile('escalator', i);
  if (run && run.mode === 'practice') return false;
  const from = run && run.mode === 'endless' ? 4 : CONFIG.escalatorFromFloor;
  if (floorOfSteps(i) < from || i % CONFIG.stairsPerFloor === 0 || isCracked(i) || isWet(i)) return false;
  return (((i * 3266489917) >>> 0) % 1000) / 1000 < tileShare(CONFIG.escalatorShare);
}
// 사라지는 칸: 41층부터 일부 칸 (층이 바뀌는 칸, 다른 장애물 칸은 빼고). 모두 같은 박자로 5초 있고 1초 없어진다
function isVanish(i) {
  if (run && run.flat) return flatTile('vanish', i);
  if (run && run.mode === 'practice') return false;
  const from = run && run.mode === 'endless' ? 5 : CONFIG.vanishFromFloor;
  if (floorOfSteps(i) < from || i % CONFIG.stairsPerFloor === 0 || isCracked(i) || isWet(i) || isEscalator(i)) return false;
  return (((i * 668265263) >>> 0) % 1000) / 1000 < tileShare(CONFIG.vanishShare);
}
// 거꾸로 칸: 35층부터 일부 칸 (층이 바뀌는 칸, 다른 계단 장애물 칸은 빼고). 그 칸에서는 반대쪽 화살표를 눌러야 오른다
function isReverse(i) {
  if (run && run.flat) return flatTile('reverse', i);
  if (run && run.mode === 'practice') return false;
  const from = run && run.mode === 'endless' ? 6 : CONFIG.reverseFromFloor;
  if (floorOfSteps(i) < from || i % CONFIG.stairsPerFloor === 0 || isCracked(i) || isWet(i) || isEscalator(i) || isVanish(i)) return false;
  return (((i * 1597334677) >>> 0) % 1000) / 1000 < tileShare(CONFIG.reverseShare);
}
function needDir(i) { return isReverse(i) ? -dirAt(i) : dirAt(i); }   // i번 칸에서 오르려면 눌러야 하는 쪽
function vanishState(r) {
  const show = CONFIG.vanishShow, P = show + CONFIG.vanishHide, ph = (r.time + r.vanishPhase) % P;
  return { gone: ph >= show, warn: ph >= show - CONFIG.vanishWarn && ph < show, goneIn: ph < show ? show - ph : 0, backIn: ph >= show ? P - ph : 0 };
}
// 상사의 눈: 61층에 처음 닿은 때부터 (예고 5초 → 훑기 1.5초 → 쉬기)를 되풀이. 멀리서 쏜 레이저 띠가 화면 위에서 아래로 내려온다 (y = 띠 가운데, 화면 좌표)
const GAZE_BODY_Y = PLAYER_Y - 14, GAZE_BODY_H = 14;   // 플레이어 몸 가운데와 반 높이 (레이저가 몸에 걸쳤는지)
const GAZE_SRC_Y = 50;                                 // 레이저가 시작되는 먼 불꽃의 높이 (화면 좌표). 번갈아 왼쪽·오른쪽
function gazeSrcX(cycle) { return cycle % 2 ? 252 : 68; }
function gazeState(r) {
  if (r.mode === 'practice' || r.gazeT0 === null) return null;
  const P = CONFIG.gazeWarn + CONFIG.gazeSweep + CONFIG.gazeRest, e = r.time - r.gazeT0;
  const ph = e % P, cycle = Math.floor(e / P);
  if (ph < CONFIG.gazeWarn) return { warn: true, left: CONFIG.gazeWarn - ph, cycle: cycle };
  if (ph < CONFIG.gazeWarn + CONFIG.gazeSweep) {
    const u = (ph - CONFIG.gazeWarn) / CONFIG.gazeSweep, half = CONFIG.gazeWidth / 2;
    return { sweep: true, u: u, y: lerp(GAZE_SRC_Y, H + half, u), cycle: cycle };   // 불꽃 높이에서 화면 아래 끝까지
  }
  return { rest: true, cycle: cycle };
}
function gazeOnPlayer(r) { const g = gazeState(r); return !!(g && g.sweep && Math.abs(g.y - GAZE_BODY_Y) < CONFIG.gazeWidth / 2 + GAZE_BODY_H); }
function doStep(dir) {
  const r = run;
  if (!r || r.ended || screen !== 'play' || r.mode === 'practice') return;   // 연습: 계단을 오르지 않는다
  const need = needDir(r.steps);                 // 거꾸로 칸에서는 반대쪽
  if (r.flat && dir !== need && !isReverse(r.steps)) {   // 인턴십(평평한 바닥): 반대쪽 키는 한 칸 뒤로 (벌 없음)
    if (r.steps > r.flatMin) { r.steps--; r.crackT = 0; r.escT = 0; r.stepTimer = 0.14; r.lastStepT = r.time; sfx('sfx_step'); }
    r.facing = -1; return;
  }
  if (dir !== need) {
    log('wrong direction');
    r.facing = dirAt(r.steps);
    r.lastKind = isReverse(r.steps) ? 'reverse' : 'wrong'; loseHeart('wrong');
    return;
  }
  if (gazeOnPlayer(r) && r.gazeHitCycle !== gazeState(r).cycle) {   // 상사의 눈이 나를 비추는 동안 움직였다
    r.gazeHitCycle = gazeState(r).cycle;
    log('gaze caught'); r.lastKind = 'gaze';
    addText('들켰다!', playerScreenX(), PLAYER_Y - 30, PAL.red);
    loseHeart('gaze');
    if (r.ended) return;
  }
  r.steps++; r.crackT = 0; r.escT = 0; r.idleT = 0;   // 일하는 중 (가만히 선 시간 초기화)
  if (isCracked(r.steps)) { sfx('sfx_stair_crack'); log('crack step'); }   // 금 간 계단에 올라섰다
  r.days = Math.min(CONFIG.maxDays, r.days + CONFIG.stepDays);
  r.score += CONFIG.stepPoints * r.mult;
  r.stepTimer = 0.14; r.lastStepT = r.time;
  r.facing = dirAt(r.steps);
  sfx('sfx_step');
  const nf = floorOfSteps(r.steps);
  if (nf > r.floor && !r.flat) {   // 인턴십 바닥에는 층이 없다
    r.floor = nf;
    r.score += CONFIG.floorPoints * r.mult;
    log('floor ' + nf);
    if (r.hearts < CONFIG.maxHearts) {  // 새 층 도착: 하트 회복 (층 표시와 한 줄로 보여 겹치지 않게)
      r.hearts = Math.min(CONFIG.maxHearts, r.hearts + CONFIG.floorHeal);
      addText(nf + T('F · 하트 +1'), 160, 70, PAL.green);
      log('heart +1 (floor) hearts=' + r.hearts);
    } else {
      addText(nf + 'F', 160, 70, PAL.text);
    }
    if (CONFIG.promoteFloors.indexOf(nf) >= 0) promote(nf);
    if (r.mode === 'normal' && nf >= CONFIG.finalFloor && !r.ended) { sfx('sfx_promote'); log('finish ' + nf + 'F'); endRun('promote', 'floor' + nf); }   // 90층: PoC 마무리
  }
}
function doParry(side) {
  const r = run;
  if (!r || r.ended || screen !== 'play') return;
  const s = side < 0 ? 0 : 1;
  if (r.time < r.parryCd[s]) return;
  r.parryStart[s] = r.time;
  r.parryEnd[s] = r.time + CONFIG.parryWindow;
  r.parryCd[s] = r.parryEnd[s] + CONFIG.parryCooldown;
  r.parryVar = (r.parryVar + 1) % 3;   // 막기 동작: 누를 때마다 곧게 막기 → 두 손 밀기 → 위로 쳐내기 (그리기용)
}
function loseHeart(reason) {
  const r = run;
  if (r.mode === 'practice' || r.mode === 'intern') {   // 연습·인턴십: 하트를 잃지 않고 맞은 수만 센다. 인턴십은 그 과제를 다시 한다
    r.hits++; r.combo = 0; r.mult = 1; r.hitTimer = 0.35; r.shake = 0.25; r.flash = 0.35; r.hitVar = Math.floor(Math.random() * HIT_VAR.length);
    sfx('sfx_hit'); log('hit (' + reason + ') ' + r.mode);
    if (r.mode === 'intern') internFail(r.lastKind || reason);
    return;
  }
  r.hearts--; r.combo = 0; r.mult = 1;
  r.hitTimer = 0.35; r.shake = 0.25; r.flash = 0.35; r.hitVar = Math.floor(Math.random() * HIT_VAR.length);
  sfx('sfx_hit');
  log('heart -1 (' + reason + ') hearts=' + r.hearts);
  if (r.hearts <= 0) { r.hearts = 0; sfx('sfx_gameover'); endRun('gameover', 'hearts'); }
}
function promote(f) {
  const r = run;
  r.hearts = Math.min(CONFIG.maxHearts, r.hearts + CONFIG.promoteHeal);
  r.rankIdx = Math.min(CONFIG.rankNames.length - 1, r.rankIdx + 1);
  sfx('sfx_promote');
  log('promote -> ' + CONFIG.rankNames[r.rankIdx] + ' (' + f + 'F)');
  if (f >= CONFIG.finalFloor) { endRun('promote', 'floor' + f); return; }
  // 20·40·60·80층: 승급 문구를 띄우고 계속 오른다. 날아오던 장애물은 그대로 둔다 (결정 2026-11-20)
  addText(T('승급! ') + RN(r.rankIdx - 1) + ' → ' + RN(r.rankIdx), 160, 56, PAL.green);
}
function endRun(kind, cause) {
  const r = run;
  if (r.mode === 'intern' && kind === 'gameover') { internFail(cause); return; }   // 인턴십은 끝나지 않고 그 과제를 다시 한다
  r.ended = { kind: kind, cause: cause };
  r.endTimer = CONFIG.endDelay;
  r.projs.forEach(function (p) { p.done = true; });
  if (kind === 'gameover') log('gameover ' + cause);
}
// 공격 종류: 결재판(기본), 경쟁 사원(11층~), 전화기(31층~), 서류(41층~)
function pickType(r) {
  r = r.mode === 'normal' ? r : Object.assign({}, r, { floor: 999 });   // 무한·연습: 처음부터 모든 공격
  const w = [['clipboard', 1], ['rival', r.floor >= CONFIG.rivalFromFloor ? CONFIG.weightRival : 0],
             ['phone', r.floor >= CONFIG.phoneFromFloor ? CONFIG.weightPhone : 0], ['paper', r.floor >= CONFIG.paperFromFloor ? CONFIG.weightPaper : 0],
             ['monitor', r.floor >= CONFIG.monitorFromFloor ? CONFIG.weightMonitor : 0],
             ['coffee', r.floor >= CONFIG.coffeeFromFloor ? CONFIG.weightCoffee : 0], ['sticky', r.floor >= CONFIG.stickyFromFloor ? CONFIG.weightSticky : 0],
             ['suitcase', r.floor >= CONFIG.suitcaseFromFloor ? CONFIG.weightSuitcase : 0],
             ['stapler', r.floor >= CONFIG.staplerFromFloor ? CONFIG.weightStapler : 0], ['airplane', r.floor >= CONFIG.airplaneFromFloor ? CONFIG.weightAirplane : 0],
             ['envelope', r.floor >= CONFIG.envelopeFromFloor ? CONFIG.weightEnvelope : 0], ['chair', r.floor >= CONFIG.chairFromFloor ? CONFIG.weightChair : 0]];
  let x = r.rng() * w.reduce(function (s, e) { return s + e[1]; }, 0);
  for (let i = 0; i < w.length; i++) { if (x < w[i][1]) return w[i][0]; x -= w[i][1]; }
  return 'clipboard';
}
function spawnAttack() {
  const r = run;
  const side = r.rng() < 0.5 ? -1 : 1;
  const picked = pickType(r), type = r.forceType || picked, rival = type === 'rival';   // forceType: 장애물 보기에서만 쓴다
  let impact = r.time + CONFIG.warnTime + (rival ? CONFIG.rivalWalk : 0) + (type === 'monitor' ? CONFIG.flickerTime : 0);
  if (impact - r.lastImpact < CONFIG.minAttackGap) impact = r.lastImpact + CONFIG.minAttackGap;
  r.lastImpact = impact;
  // side는 맞는 쪽(패링 키). 경쟁 사원은 가장 가까운 층 바닥(floorStep)을 걸어 들어와 멈춘 뒤 "!" 1.0초 후 뛰어올라(내려와) 근접 공격.
  // 서류는 반대쪽(from)에서 던져져 머리 위로 넘어온다
  // 경쟁 사원은 플레이어가 그 바닥보다 높이 올라가 있으면(또는 올라가면) 계단 아래 끝에서 계단을 따라 쫓아 올라와 바로 뒤 칸에서 친다.
  // 이때 막는 쪽은 경쟁 사원이 있는 쪽 = 플레이어가 마지막으로 오른 방향의 반대쪽이다 (치기 직전 0.3초에 정해짐)
  const p = { side: side, from: type === 'paper' ? -side : side, type: type,
              enterT: impact - CONFIG.warnTime - (rival ? CONFIG.rivalWalk : 0), spawnT: impact - CONFIG.warnTime, impactT: impact, done: false,
              // 모니터는 형광등이 먼저 깜박인 뒤(warnT~spawnT) 유리가 깨지며 나타난다. spin·wob·ph는 불규칙한 회전 값
              warnT: r.time, spin: (r.decor() < 0.5 ? -1 : 1) * (4 + r.decor() * 6), wob: 1.5 + r.decor() * 3, ph: r.decor() * 6.28,
              hp: type === 'sticky' ? 1 + Math.floor(r.rng() * CONFIG.stickyMax) : 1,
              debris: r.decor() < 0.5 ? 'document' : 'clipboard',   // 서류가방에서 쏟아질 것
              returned: false, k: 0,                                // 스테이플러: 돌아왔는지, 종이비행기·편지: 지나간 수
              passed: false, hopped: false, cueK: 0, fallT: null,
              ax: stairX(r.steps), ay: stairY(r.steps), s0: r.steps };   // 정해진 길: 생길 때 플레이어가 서 있던 자리(world)로 날아간다 (따라가지 않는다)   // 의자: 머리 위로 넘어가는지
  if (type === 'chair') {   // 의자: 위 계단(오를 쪽)에서 생길 때 플레이어 칸의 계단 줄을 따라 내려온다 (정해진 길)
    p.side = p.from = dirAt(r.steps); p.spawnT = p.impactT - 3 * CONFIG.chairHop;
    p.up = 0; while (p.up < 6 && dirAt(r.steps + p.up) === p.side) p.up++;                          // 위로 같은 줄에 이어진 칸 수
    p.down = 0; while (p.down < 8 && r.steps - 1 - p.down >= 0 && dirAt(r.steps - 1 - p.down) === p.side) p.down++;   // 아래로
  }
  if (rival) Object.assign(p, { locked: false, phase: 'walk', wx: r.camX + side * (W / 2 + 16), ri: 0,
                                floorStep: Math.round(r.steps / CONFIG.stairsPerFloor) * CONFIG.stairsPerFloor });   // 가장 가까운 층 바닥(위 또는 아래)
  r.projs.push(p);
  log(type + ' spawn');
  if (type === 'monitor') sfx('sfx_light_flicker');     // 형광등 깜박이는 소리 (유리 깨짐은 spawnT에)
  else if (type !== 'phone' && type !== 'coffee') sfx('sfx_warning');   // 커피는 경고음 없이 높은 "헤이!"만
}
// 경쟁 사원 위치(월드): 걷기·서 있기는 층 바닥 위(wx), 오르기는 계단 칸(ri, 소수)
function rivalPos(p) {
  if (p.phase !== 'climb') return { x: p.wx, y: stairY(p.floorStep) };
  const i = Math.floor(p.ri), f = p.ri - i;
  return { x: lerp(stairX(i), stairX(i + 1), f), y: run && run.flat ? 0 : -p.ri * CONFIG.stepH };
}
function updateRival(p, dt) {
  const r = run;
  if (p.done) return;
  if (r.flat) p.floorStep = r.steps;   // 인턴십: 경쟁 사원은 같은 바닥을 걸어와 옆에서 덤빈다
  const above = r.steps > p.floorStep, wx0 = p.wx, ri0 = p.ri, ph0 = p.phase;
  if (p.phase === 'walk' || p.phase === 'stand') {
    // 플레이어가 바닥보다 위면 계단 아래 끝으로, 아니면 플레이어 옆으로 걷는다
    const tx = above ? stairX(p.floorStep) : stairX(r.steps) + p.side * 14, d = tx - p.wx;
    p.wx += Math.sign(d) * Math.min(Math.abs(d), CONFIG.rivalSpeed * dt);
    p.phase = Math.abs(tx - p.wx) < 0.5 ? (above ? 'climb' : 'stand') : 'walk';
    if (p.phase === 'climb') p.ri = p.floorStep;
  } else if (p.ri < r.steps - 1) {
    // 계단을 따라 쫓아 오른다. 다음 칸이 사라졌거나(곧 사라지거나) 전기가 흐르면(곧 흐르면) 그 앞 칸에서 기다린다
    let nr = Math.min(r.steps - 1, p.ri + CONFIG.rivalClimb * dt);
    const c = Math.floor(nr + 1e-6);
    const was = p.waiting;
    p.waiting = false;
    if (c > Math.floor(p.ri + 1e-6) && nr > c + 1e-9 && rivalBlocked(r, c + 1)) { nr = c; p.waiting = true; }
    else if (Math.abs(p.ri - Math.round(p.ri)) < 1e-6 && rivalBlocked(r, Math.round(p.ri) + 1)) { nr = p.ri; p.waiting = true; }
    if (p.waiting && !was) log('rival wait ' + (Math.round(nr) + 1));
    p.ri = nr;
  } else p.waiting = false;
  const moved = p.wx !== wx0 || p.ri !== ri0 || (ph0 !== p.phase && p.phase !== 'stand');
  if (moved && rivalGazeCaught(p)) return;                           // 상사의 눈이 비추는 동안 움직였다: 실격
  if (p.phase === 'climb' && rivalTileHazards(p, dt)) return;      // 계단 장애물에 당했다 (떨어짐·감전)
  const ready = p.phase === 'stand' || (p.phase === 'climb' && p.ri >= r.steps - 1 - 1e-6);
  if (p.locked) return;
  if (p.phase === 'climb' && ready) p.side = -dirAt(r.steps - 1);   // 바로 뒤 칸: 플레이어가 온 쪽
  if (r.time >= p.impactT - CONFIG.rivalLeap) {
    if (ready) { p.locked = true; log('rival lock ' + (p.phase === 'climb' ? 'stairs' : 'floor')); }
    else p.impactT = r.time + CONFIG.rivalLeap;                    // 아직 따라잡지 못했다: 붙을 때까지 치지 않는다
  }
}
// 경쟁 사원 × 상사의 눈: 레이저 띠가 경쟁 사원 몸에 걸쳐 있는 동안 움직이면 들켜서 실격 (치지 못하고 사라진다)
function rivalGazeCaught(p) {
  const r = run, g = gazeState(r);
  if (!g || !g.sweep) return false;
  const rp = rivalPos(p), bx = 160 + (rp.x - r.camX), by = PLAYER_Y + (rp.y - r.camY) - GAZE_BODY_H;   // 경쟁 사원 몸 가운데 (화면)
  if (bx < -8 || bx > W + 8) return false;                             // 화면 밖(레이저가 닿지 않는 곳)
  if (Math.abs(g.y - by) >= CONFIG.gazeWidth / 2 + GAZE_BODY_H) return false;
  p.done = true;
  r.fallers.push({ wx: rp.x, wy: rp.y, t0: r.time, kind: 'gaze', side: p.side });
  r.score += CONFIG.parryPoints;                                       // 덤 점수 (콤보는 그대로)
  log('rival gaze');
  sfx('sfx_hit');
  addText('경쟁 사원 들켰다!', 160 + (rp.x - r.camX), PLAYER_Y + (rp.y - r.camY) - 30, PAL.green);
  return true;
}
// 경쟁 사원 × 계단 장애물
function rivalBlocked(r, n) {   // 경쟁 사원이 n번 칸에 올라서지 않고 기다리는지
  const vs = vanishState(r), sh = shockState(r.time);
  return (isVanish(n) && (vs.gone || vs.goneIn < CONFIG.rivalVanishWait)) || (isWet(n) && (sh.live || sh.warn));
}
function rivalTileHazards(p, dt) {   // 경쟁 사원이 서 있는 칸의 장애물. 당하면 true (그 경쟁 사원은 치지 못하고 사라진다)
  const r = run, i = Math.round(p.ri);
  if (Math.abs(p.ri - i) > 1e-6) { p.crackT = 0; p.escT = 0; return false; }   // 칸 사이를 지나는 중
  let kind = null;
  if (isWet(i) && shockState(r.time).live) kind = 'shock';
  else if (isVanish(i) && vanishState(r).gone) kind = 'vanish';
  if (isCracked(i)) { p.crackT = (p.crackT || 0) + dt; if (!kind && p.crackT >= CONFIG.rivalCrackTime) kind = 'cracked'; } else p.crackT = 0;
  if (isEscalator(i)) {                                    // 에스컬레이터: 서 있으면 경쟁 사원도 밀려 내려간다
    p.escT = (p.escT || 0) + dt;
    if (p.escT >= CONFIG.escalatorPush && i > p.floorStep) { p.escT = 0; p.ri = i - 1; log('rival pushed'); sfx('sfx_escalator'); p.downT = r.time; }
  } else p.escT = 0;
  if (!kind) return false;
  p.done = true;
  const rp = rivalPos(p);
  r.fallers.push({ wx: rp.x, wy: rp.y, t0: r.time, kind: kind, side: p.side });
  r.score += CONFIG.parryPoints;                           // 덤 점수 (콤보는 그대로)
  log(kind === 'shock' ? 'rival shock' : 'rival fall ' + kind);
  sfx(kind === 'shock' ? 'sfx_electric' : kind === 'vanish' ? 'sfx_vanish' : 'sfx_stair_crack');
  addText(kind === 'shock' ? '경쟁 사원 감전!' : '경쟁 사원 추락!', 160 + (rp.x - r.camX), PLAYER_Y + (rp.y - r.camY) - 30, PAL.green);
  return true;
}
function botTick(dt) {
  const r = run;
  r.botT += dt;
  // 봇: 다음 칸이 젖었고 전기가 흐르는 중이거나 곧 흐르면 건너지 않고 기다린다
  const sh = shockState(r.time), wetAhead = isWet(r.steps + 1) && (sh.live || sh.shockIn < 0.3);
  // 기다릴지 정하기 (끝나는 것 > 하트 -1 > 기다림 순으로 피한다):
  //   다음 칸이 끝나는 칸(전기가 흐르거나 곧 흐르는 젖은 칸)이면 기다린다
  //   지금 칸이 끝나는 칸(곧 전기가 흐르는 젖은 칸, 무너지기 직전의 금 간 칸)이면 오른다
  //   다음 사라지는 칸들(이어진 것까지)을 다 건널 시간이 없으면 기다린다
  //   상사의 레이저가 내 몸 위쪽 가까이 내려왔거나 몸에 걸쳐 있으면 기다린다 (지금 칸이 곧 사라지면 빼고)
  const gz = gazeState(r), vs = vanishState(r);
  let vrun = 0; while (vrun < 6 && isVanish(r.steps + 1 + vrun)) vrun++;
  const vanishBad = vrun > 0 && (vs.gone || vs.goneIn < 0.2 + vrun * CONFIG.botStepInterval);
  const hereFatal = (isWet(r.steps) && !sh.live && sh.shockIn < 0.45) || (isCracked(r.steps) && r.crackT > 1.0);
  const hereVanishSoon = isVanish(r.steps) && vs.goneIn < 0.45;
  const gazeNear = !!(gz && gz.sweep && gz.y < GAZE_BODY_Y + CONFIG.gazeWidth / 2 + GAZE_BODY_H + 4);   // 빨라서 훑는 동안은 몸을 지나갈 때까지 기다린다
  const wait = wetAhead || (!hereFatal && (vanishBad || (gazeNear && !hereVanishSoon)));
  if (r.botT >= CONFIG.botStepInterval) { if (wait) r.botT = CONFIG.botStepInterval; else { r.botT -= CONFIG.botStepInterval; keyStep(needDir(r.steps)); } }
  if (r.ended) return;
  // 종이비행기 편대: 첫 비행기 도착 botParryLead 전부터 날아오는 쪽 키를 누르고 있는다
  r.held = [false, false];
  r.projs.forEach(function (p) { if (p.type === 'airplane' && !p.done && r.time >= p.impactT - CONFIG.botParryLead) r.held[p.side < 0 ? 0 : 1] = true; });
  r.projs.forEach(function (p) {
    if (p.done || p.type === 'airplane') return;
    const ch = p.type === 'chair' ? chairHitT(r, p) : null; if (p.type === 'chair' && !ch) return;   // 의자: 내 칸에 내려앉을 때만 막는다
    const tti = (ch ? ch.t : p.type === 'envelope' ? p.impactT + p.k * CONFIG.envelopeGap : p.impactT) - r.time;
    const s = p.side < 0 ? 0 : 1;
    if (p.type !== 'coffee' && p.locked !== false && tti > 0 && tti <= CONFIG.botParryLead && r.time >= r.parryCd[s]) keyParry(p.side);
  });
}
function updatePlay(dt) {
  const r = run;
  r.time += dt;
  r.hitTimer = Math.max(0, r.hitTimer - dt);
  r.stepTimer = Math.max(0, r.stepTimer - dt);
  r.shake = Math.max(0, r.shake - dt);
  r.flash = Math.max(0, r.flash - dt);
  const tx = stairX(r.steps), ty = stairY(r.steps);
  const k1 = Math.min(1, dt * 22);
  r.pvx += (tx - r.pvx) * k1; r.pvy += (ty - r.pvy) * k1;
  r.camX += (r.pvx - r.camX) * Math.min(1, dt * 8); r.camY = r.pvy;
  r.sparks.forEach(function (s) { s.x += s.vx * dt; s.y += s.vy * dt; s.vy += 120 * dt; s.t += dt; });
  r.sparks = r.sparks.filter(function (s) { return s.t < 0.4; });
  r.texts.forEach(function (t) { t.t += dt; t.y -= 14 * dt; });
  r.texts = r.texts.filter(function (t) { return t.t < 0.8; });
  r.leavers = r.leavers.filter(function (l) { return r.time - l.t0 < 0.5; });
  r.fallers = r.fallers.filter(function (f) { return r.time - f.t0 < 0.8; });
  if (CONFIG.showRivalCameo && !r.flat && r.rivalIdx < r.steps - 3) r.rivalIdx = r.steps + 8 + Math.floor(r.decor() * 6);

  if (r.ended) {
    r.endTimer -= dt;
    if (r.endTimer <= 0) finishRun();
    return;
  }
  if (BOT && !demo) botTick(dt);   // 장애물 보기는 자기 자동 조작을 쓴다
  if (r.ended) return;

  if (r.mode !== 'practice' && r.mode !== 'intern') r.days -= dt / CONFIG.dayDuration * drainMult(r);   // 연습: 시간 제한 없음
  const sh = shockState(r.time);                // 젖은 계단: 전기가 흐르는 순간 그 칸에 있으면 감전
  if (sh.live && sh.cycle !== r.shockCycle) {
    r.shockCycle = sh.cycle;
    let near = false;
    for (let i = Math.max(0, r.steps - 8); i < r.steps + 14 && !near; i++) near = isWet(i);
    if (near) { sfx('sfx_electric'); log('shock pulse'); }
  }
  if (sh.live && isWet(r.steps)) { log('shock hit'); sfx('sfx_electric'); sfx('sfx_gameover'); endRun('gameover', 'shock'); return; }
  if (isCracked(r.steps)) {                    // 금 간 계단에 너무 오래 서 있으면 무너진다
    r.crackT += dt;
    if (r.crackT >= CONFIG.crackTime) { log('crack fall'); sfx('sfx_stair_crack'); sfx('sfx_gameover'); endRun('gameover', 'cracked'); return; }
  }
  if (isEscalator(r.steps)) {                  // 내려가는 에스컬레이터: 가만히 서 있으면 한 칸씩 밀려 내려간다
    r.escT += dt;
    if (r.escT >= CONFIG.escalatorPush) { r.escT = 0; r.steps = Math.max(0, r.steps - 1); r.crackT = 0; r.facing = dirAt(r.steps); log('escalator push'); sfx('sfx_escalator'); r.downT = r.time; }
  } else r.escT = 0;
  if (isVanish(r.steps) && vanishState(r).gone) {   // 사라지는 칸: 없어지면 그 아래 칸으로 떨어진다
    log('vanish fall'); sfx('sfx_vanish'); r.lastKind = 'vanish'; r.downT = r.time;
    while (r.steps > 0 && isVanish(r.steps)) r.steps--;
    r.crackT = 0; r.escT = 0; r.facing = dirAt(r.steps);
    addText('떨어짐!', playerScreenX(), PLAYER_Y - 30, PAL.red);
    loseHeart('vanish');
    if (r.ended) return;
  }
  if (r.mode !== 'practice' && r.mode !== 'intern' && r.gazeT0 === null && r.floor >= CONFIG.gazeFromFloor) { r.gazeT0 = r.time; log('gaze start'); }
  const gz = gazeState(r);                     // 상사의 눈: 예고·훑기가 시작될 때 소리
  if (gz && !gz.rest) {
    const key = gz.cycle * 2 + (gz.sweep ? 1 : 0);
    if (key !== r.gazeKey) { r.gazeKey = key; if (gz.warn) { sfx('sfx_gaze_warn'); log('gaze warn'); } else { sfx('sfx_gaze_laser'); log('gaze sweep'); r.shake = Math.max(r.shake, 0.18); } }
  }
  if (r.floor >= CONFIG.flashFromFloor || r.mode !== 'normal') {      // 카메라 플래시 (무한·연습은 처음부터): 막을 수 없지만 피해도 없다
    r.nextFlash -= dt;
    if (r.nextFlash <= 0) {
      r.camFlash = { t: CONFIG.flashTime, x: 20 + r.decor() * (W - 40), y: 20 + r.decor() * 60 };
      r.nextFlash = CONFIG.flashGap * (0.6 + r.decor() * 0.8);
      sfx('sfx_camera_flash'); log('flash');
    }
  }
  if (r.camFlash) { r.camFlash.t -= dt; if (r.camFlash.t <= 0) r.camFlash = null; }
  if (r.days <= 0) { r.days = 0; sfx('sfx_gameover'); endRun('gameover', 'days'); return; }
  // "일 안 하세요?" (2026-12-15): 보통·무한 모드에서 오르지도 막지도 않고 idleLimit초면 하트 -1. 기다려야 하는 때(상사의 눈, 다음 칸이 젖은 칸·사라지는 칸)는 세지 않는다
  if ((r.mode === 'normal' || r.mode === 'endless') && !r.noIdle) {
    const g = gazeState(r), wait = !!(g && (g.warn || g.sweep)) || isWet(r.steps + 1) || (isVanish(r.steps + 1) && (vanishState(r).gone || vanishState(r).warn));
    if (!wait) r.idleT = (r.idleT || 0) + dt;
    if (r.idleT >= CONFIG.idleLimit) {
      r.idleT = 0; log('idle'); r.lastKind = 'idle';
      addText('근무 태만!', playerScreenX(), PLAYER_Y - 30, PAL.red);
      loseHeart('idle');
      if (r.ended) return;
    }
  }

  if (r.time >= r.nextAttack) { spawnAttack(); r.nextAttack = r.time + attackInterval(r); }

  for (let i = 0; i < r.projs.length; i++) {
    const p = r.projs[i];
    if (p.type === 'rival') updateRival(p, dt);
    if (p.type === 'monitor' && !p.shattered && r.time >= p.spawnT) { p.shattered = true; sfx('sfx_monitor_shatter'); }   // 유리 깨짐 (도착 1.0초 전)
    // 패링 타이밍 소리: 소리의 박이 패링하기 가장 좋은 순간(도착 0.1초 전)에 온다. 경쟁 사원은 막을 쪽이 정해진 뒤에만
    const cue = CONFIG.cues[p.type];
    if (cue && p.type !== 'chair' && !p.cued && !p.done && p.locked !== false && r.time >= p.impactT - cue[1]) { p.cued = true; sfx(cue[0]); log('cue ' + p.type); }
    if (p.type === 'chair') {                  // 튀어 내려오는 의자: 두 칸씩 튀며 내려오고, 플레이어 몸에 닿는 순간 맞는다 (그 순간 오는 쪽 막기가 켜져 있으면 막힌다)
      if (p.done) continue;
      if (p.fallT !== null) { if (r.time >= p.fallT + 0.6) p.done = true; continue; }   // 계단 밖으로 떨어지는 중
      const c = chairPos(p, r.time);
      if (c.phase === 'fall') { p.fallT = c.tPeak; log('chair off'); continue; }       // 앞에 칸이 없다
      const nh = chairHitT(r, p);
      if (nh && p.cueK !== nh.k && r.time >= nh.t - CONFIG.cues.chair[1]) { p.cueK = nh.k; sfx('sfx_cue_chair'); log('cue chair'); }
      if (c.phase !== 'pre' && chairTouches(r, c)) {                                    // 몸에 닿았다
        const cs = p.side < 0 ? 0 : 1; p.done = true;
        if (r.parryStart[cs] <= r.time && r.time <= r.parryEnd[cs]) gainParry(r, p, r.time);
        else { r.lastKind = 'chair'; loseHeart('attack'); }
        if (r.ended) break;
      }
      continue;
    }
    if (p.type === 'envelope') {               // 편지 3연발: 한 장씩 도착할 때 그 쪽 막기가 켜져 있어야 한다
      if (p.done) continue;
      const es = p.side < 0 ? 0 : 1;
      while (p.cueK < CONFIG.envelopeCount && r.time >= p.impactT + p.cueK * CONFIG.envelopeGap - 0.35) { p.cueK++; sfx('sfx_cue_envelope'); }
      while (!p.done && p.k < CONFIG.envelopeCount && r.time >= p.impactT + p.k * CONFIG.envelopeGap) {
        const th = p.impactT + p.k * CONFIG.envelopeGap;
        if (r.parryStart[es] <= th && th <= r.parryEnd[es]) { p.k++; gainParry(r, p, th); }
        else { log('envelope miss ' + p.k); p.k++; r.lastKind = 'envelope'; loseHeart('attack'); if (r.ended) break; }   // 맞은 한 장만 없어지고 남은 편지는 계속 온다 (사람이 정함 2026-12-03)
      }
      if (r.ended) break;
      if (p.k >= CONFIG.envelopeCount) p.done = true;
      continue;
    }
    if (p.type === 'airplane') {               // 종이비행기 편대: 비행기마다 도착할 때 날아오는 쪽 키를 누르고 있어야 한다
      if (p.done) continue;
      const hs = p.side < 0 ? 0 : 1;
      while (!p.done && p.k < CONFIG.airplaneCount && r.time >= p.impactT + p.k * CONFIG.airplaneGap) {
        if (r.held[hs]) { p.k++; sfx('sfx_click'); }
        else { p.done = true; log('airplane miss ' + p.k); r.lastKind = 'airplane'; loseHeart('attack'); }
      }
      if (r.ended) break;
      if (!p.done && p.k >= CONFIG.airplaneCount) { p.done = true; gainParry(r, p); }
      continue;
    }
    if (p.done || r.time < p.impactT) continue;
    p.done = true;
    if (p.type === 'rival') { const rp = rivalPos(p); r.leavers.push({ side: p.side, t0: r.time, wx: rp.x, wy: rp.y }); }
    const s = p.side < 0 ? 0 : 1, parried = r.parryStart[s] <= p.impactT && p.impactT <= r.parryEnd[s];
    if (p.type === 'coffee') {   // 커피: 막으면 하트 -1, 그냥 두면 지나간다
      if (parried) { log('coffee parried'); r.lastKind = 'coffee'; addText('커피!', playerScreenX() + p.side * 10, PLAYER_Y - 30, PAL.red); loseHeart('coffee'); if (r.ended) break; }
      else { log('coffee dodged'); if (r.intern) r.intern.dodged++; }
      continue;
    }
    if (parried) {
      gainParry(r, p);
      if (p.type === 'stapler' && !p.returned) {   // 스테이플러: 부메랑처럼 반대쪽에서 돌아온다
        p.returned = true; p.side = -p.side; p.from = p.side; p.done = false; p.cued = false; p.spawnT = r.time; p.impactT = r.time + CONFIG.staplerReturn; p.ax = stairX(r.steps); p.ay = stairY(r.steps);
        log('stapler return');
      }
      if (p.type === 'sticky' && p.hp > 1) {   // 포스트잇: 튕겨 나갔다가 같은 쪽으로 돌아온다. 남은 횟수(색)가 하나 준다
        p.hp--; p.done = false; p.bounce = true; p.cued = false; p.spawnT = r.time; p.impactT = r.time + CONFIG.warnTime; p.ax = stairX(r.steps); p.ay = stairY(r.steps);
        log('sticky bounce hp=' + p.hp);
      }
    } else {
      r.lastKind = p.type; loseHeart('attack');
      if (r.ended) break;
    }
  }
  r.projs = r.projs.filter(function (p) { return !p.done; });
}
// 막기에 성공했을 때 (점수·콤보·일수·불꽃·글자). 종이비행기 편대는 다 막은 뒤 한 번
// 의자가 다음에 플레이어 칸에 내려앉는 때 {k, t} (내려앉지 않으면 null). 의자는 생길 때 칸(s0)에서 6, 4, 2, 0, -2 ... 칸에 내려앉는다
// 의자 자리(world, 의자 가운데). 생길 때 칸(s0)의 계단 줄을 따라: 첫 실제 칸(j = 6, 4, 2, 0 중 up 이하로 가장 높은 칸)까지는 층참에서 떨어져 들어오고,
// 두 칸씩 30px 아치로 튀며(칸 윗면에 내려앉는다), 앞에 칸이 없는 튀기는 꼭대기부터 그대로 떨어진다. phase: pre·drop·hop·fall
const CHAIR_ARC = 30;
function chairPos(p, T) {
  const s = p.side, n0 = p.s0, hop = CONFIG.chairHop, dx = Math.abs(stairX(n0 + 1) - stairX(n0)) || CONFIG.stepW;
  const L = function (j) { return [stairX(n0) + s * j * dx, stairY(n0 + j) - 7]; };
  const kF = Math.max(0, Math.ceil((6 - p.up) / 2)), jF = 6 - 2 * kF, kOff = Math.floor((6 + p.down) / 2) + 1, tPeak = p.spawnT + (kOff - 0.5) * hop;
  const t = T - p.spawnT;
  if (T >= tPeak) { const a = L(8 - 2 * kOff), b = L(6 - 2 * kOff), e = T - tPeak; return { x: (a[0] + b[0]) / 2 + (b[0] - a[0]) / hop * e, y: (a[1] + b[1]) / 2 - CHAIR_ARC + 350 * e * e, phase: 'fall', e: e, tPeak: tPeak }; }
  if (t < 0) { const q = L(6); return { x: q[0], y: q[1] - (p.up < 6 ? 40 : 0), phase: 'pre', tPeak: tPeak }; }
  if (t < kF * hop) { const u = t / (kF * hop), a = L(6), b = L(jF); return { x: lerp(a[0], b[0], u), y: lerp(a[1] - 40, b[1], u * u), phase: 'drop', u: u, tPeak: tPeak }; }
  const f = t / hop, k = Math.floor(f), u = f - k, a = L(6 - 2 * k), b = L(4 - 2 * k);
  return { x: lerp(a[0], b[0], u), y: lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * CHAIR_ARC, phase: 'hop', u: u, tPeak: tPeak };
}
// 의자 상자(가운데 ±7, ±8)가 플레이어 몸(발, 가로 ±6, 높이 26)에 닿는가. 플레이어 자리는 보이는 자리(pvx, pvy: 칸 사이를 미끄러지는 중이면 그 자리)
function chairTouches(r, c) {
  const fx = r.pvx, fy = r.pvy;
  return Math.abs(c.x - fx) < 13 && c.y + 8 > fy - 26 && c.y - 8 < fy;
}
// 의자가 다음에 플레이어 몸에 닿을 때 {k, t} (1.5초 안에, 플레이어가 지금 자리에 그대로 있다면). 없으면 null
function chairHitT(r, p) {
  if (p.fallT !== null) return null;
  for (let i = 1; i <= 90; i++) {
    const T = r.time + i / 60, c = chairPos(p, T);
    if (c.phase === 'fall') return null;
    if (c.phase !== 'pre' && chairTouches(r, c)) return { k: Math.round(T * 60), t: T };
  }
  return null;
}
function gainParry(r, p, th) {   // th: 맞는 순간 (편지는 장마다 다르다)
  r.parryHitT = r.time; r.parryHitSide = p.side;   // 막기 성공 프레임 (그리기용)
  r.parries++; r.combo++; r.idleT = 0;   // 막는 것도 일이다
  r.mult = Math.min(CONFIG.maxMult, 1 + Math.floor(r.combo / CONFIG.comboPerMult));   // 3연속마다 ×1, 최대 ×10
  r.maxMult = Math.max(r.maxMult, r.mult);
  r.maxCombo = Math.max(r.maxCombo, r.combo);
  r.days = Math.min(CONFIG.maxDays, r.days + CONFIG.parryDays);
  r.score += CONFIG.parryPoints * r.mult;
  const s = p.side < 0 ? 0 : 1, perfect = p.type === 'airplane' || Math.abs((th === undefined ? p.impactT : th) - r.parryStart[s] - CONFIG.parryWindow / 2) <= CONFIG.parryPerfect;
  sfx(perfect ? 'sfx_parry_perfect' : 'sfx_parry');   // 완벽하게 막으면 더 짜릿한 소리
  if (r.intern && !r.intern.failAt && r.intern.doneAt === null) {   // 인턴십: 완벽 막기만 센다
    if (perfect) { r.intern.perfect++; addText('완벽!', playerScreenX(), PLAYER_Y - 44, PAL.green); }
    else addText(INTERN_LINES[INTERN[r.intern.i].id].np || '그건 그냥 막은 거예요', playerScreenX(), PLAYER_Y - 44, '#E3B65C');
  }
  const px = playerScreenX() + p.side * 10;
  for (let k = 0; k < 8; k++) {
    const a = r.decor() * Math.PI * 2;
    r.sparks.push({ x: px, y: PLAYER_Y - 14, vx: Math.cos(a) * 50, vy: Math.sin(a) * 50 - 20, t: 0, color: k % 2 ? PAL.text : PAL.green });
  }
  if (!r.intern) addText('+' + CONFIG.parryDays, px, PLAYER_Y - 42, PAL.green);   // 인턴십엔 남은 일수가 없다
  log('parry ok combo=' + r.combo + ' x' + r.mult);
}
function finishRun() {
  const r = run;
  const kind = r.ended.kind;
  let newBest;
  if (r.mode === 'endless') { newBest = r.floor > save.endless; save.endless = Math.max(save.endless, r.floor); }   // 무한 모드 기록은 따로
  else {
    newBest = r.floor > save.floor || r.score > save.score;
    if (r.floor > save.floor) save.floor = r.floor;
    if (r.score > save.score) save.score = r.score;
  }
  writeSave();
  result = {
    kind: kind, cause: r.ended.cause, floor: r.floor, rankIdx: r.rankIdx, mode: r.mode,
    score: r.score, maxMult: r.maxMult, maxCombo: r.maxCombo, newBest: newBest,
    tip: r.ended.cause === 'cracked' ? 'cracked' : r.ended.cause === 'shock' ? 'shock' : r.ended.cause === 'days' ? 'days' : (r.lastKind || 'clipboard'), t0: time, stamped: false,
    taunt: kind !== 'promote' && Math.random() < TAUNT_CHANCE ? TAUNTS[Math.floor(Math.random() * TAUNTS.length)] : null,   // 가끔 비꼬는 한마디 (게임 난수와 무관)
  };
  log('result ' + kind);
  if (kind === 'promote' && r.mode === 'normal' && r.floor >= CONFIG.finalFloor) {   // 100층 엔딩: 버튼을 누르고… 책상에서 깨어난다 (꿈)
    playCutscene('ending', function () { screen = 'result'; focus = 0; resultLock = 0.5; result.t0 = time; });
    return;
  }
  screen = 'result'; focus = 0; resultLock = 0.5;
}

/* ---------------------------------------------------------------------
 * UI 보조
 * ------------------------------------------------------------------- */
function rect(x, y, w, h, c, a) {
  if (a !== undefined) ctx.globalAlpha = a;
  ctx.fillStyle = c; ctx.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
  if (a !== undefined) ctx.globalAlpha = 1;
}
function frameRect(x, y, w, h, c) {
  rect(x, y, w, 1, c); rect(x, y + h - 1, w, 1, c); rect(x, y, 1, h, c); rect(x + w - 1, y, 1, h, c);
}
function txt(s, x, y, o) {
  o = o || {};
  s = T(s);
  ctx.font = (o.bold ? 'bold ' : '') + (LANG === 'zh' && /[㐀-鿿]/.test(s) ? Math.max(6, o.size || 8) : (o.size || 8)) + 'px ' + fontFamily();   // 중국어는 6px 아래로는 읽히지 않는다
  ctx.textAlign = o.align || 'left';
  ctx.textBaseline = o.base || 'top';
  x = Math.round(x); y = Math.round(y);
  let mw = o.fit || 0;   // fit: 언어와 상관없이 이 너비 안에. 영어·중국어는 글자 길이가 달라 칸(또는 화면) 밖으로 나가지 않게 가로로 줄인다 (한국어는 그대로)
  if (LANG !== 'ko' && !mw) mw = o.maxW || (ctx.textAlign === 'center' ? 2 * Math.min(x, W - x) - 4 : ctx.textAlign === 'right' ? x - 2 : W - x - 2);
  const draw = function (xx, yy) { if (mw > 0) ctx.fillText(s, xx, yy, mw); else ctx.fillText(s, xx, yy); };
  if (o.shadow !== false) { ctx.fillStyle = PAL.bg; draw(x + 1, y + 1); }
  ctx.fillStyle = o.color || PAL.text;
  draw(x, y);
}
function wrapLines(s, maxW, o) {   // 영어·중국어 긴 줄을 두 줄로 (한국어는 한 줄 그대로)
  s = T(s);
  if (LANG === 'ko') return [s];
  ctx.font = (o.bold ? 'bold ' : '') + (o.size || 8) + 'px ' + fontFamily();
  if (ctx.measureText(s).width <= maxW) return [s];
  let best = -1, mid = s.length / 2;
  for (let i = 1; i < s.length - 1; i++) {
    const ok = LANG === 'zh' ? /[，。、；：！？）\s·]/.test(s[i - 1]) || /[·\s]/.test(s[i]) : s[i] === ' ';
    if (ok && (best < 0 || Math.abs(i - mid) < Math.abs(best - mid))) best = i;
  }
  if (best < 0) best = Math.round(mid);
  return [s.slice(0, best).trim(), s.slice(best).trim()];
}
function txtO(s, x, y, o) {   // 테두리 글자: 어떤 배경에서도 읽히게 (짙은 1px 테두리)
  const d = Object.assign({}, o, { color: '#0E0F12', shadow: false });
  txt(s, x - 1, y, d); txt(s, x + 1, y, d); txt(s, x, y - 1, d); txt(s, x, y + 1, d);
  txt(s, x, y, Object.assign({}, o, { shadow: false }));
}
function btn(id, label, x, y, w, h, fn, size) { return { id: id, label: label, x: x, y: y, w: w, h: h, fn: fn, size: size }; }

function openSettings() { settingsOpen = true; focus = 0; }
function closeSettings() { settingsOpen = false; focus = 0; }
function openHelp() { helpOpen = true; focus = 0; }
function closeHelp() { helpOpen = false; focus = 0; }
function toast(s) { toastText = s; toastUntil = time + 2.5; }
function toTitle() { screen = 'title'; focus = 0; settingsOpen = false; helpOpen = false; closeKeys(); }

function getButtons() {
  if (demo) {
    return [
      btn('dprev', '◀ 이전', 8, 158, 48, 16, function () { demoGo(demo.idx - 1); }, 8),
      btn('dnext', '다음 ▶', 60, 158, 48, 16, function () { demoGo(demo.idx + 1); }, 8),
      btn('dclose', '닫기', 264, 158, 48, 16, closeDemo, 8),
    ];
  }
  if (helpOpen) return [btn('demo', '장애물 보기', 60, 150, 96, 14, function () { openDemo('climb'); }), btn('close', '닫기', 164, 150, 96, 14, closeHelp)];
  if (keysOpen) {
    return KEY_ACTIONS.map(function (a, i) {
      return btn('key_' + a[0], keyWait === a[0] ? '키를 누르세요…' : keyName(KEYS[a[0]]), 160, 36 + i * 17, 98, 14, function () { keyWait = a[0]; keyNote = ''; });
    }).concat([
      btn('kreset', '기본 키로', 62, 144, 94, 16, function () { KEYS = Object.assign({}, KEY_DEFAULTS); keyWait = null; keyNote = ''; saveKeys(); }),
      btn('kclose', '닫기', 164, 144, 94, 16, closeKeys),
    ]);
  }
  if (settingsOpen) {
    return [
      Object.assign(btn('snd', Snd.muted ? '꺼짐' : '켜짐', 170, 34, 88, 14, function () { Snd.muted = !Snd.muted; syncAudio(true); }), { off: Snd.muted }),
      btn('vdn', '-', 170, 52, 24, 14, function () { Snd.vol = clamp(Math.round((Snd.vol - 0.1) * 10) / 10, 0, 1); syncAudio(true); }),
      btn('vup', '+', 234, 52, 24, 14, function () { Snd.vol = clamp(Math.round((Snd.vol + 0.1) * 10) / 10, 0, 1); syncAudio(true); }),
      btn('fs', '전체화면', 170, 70, 88, 14, function () {
        try {
          if (document.fullscreenElement) document.exitFullscreen();
          else { const p = document.documentElement.requestFullscreen(); if (p && p.catch) p.catch(function () {}); }
        } catch (e) {}
      }),
      btn('help', '보기', 170, 96, TOUCH ? 88 : 42, 14, openHelp),
    ].concat(TOUCH ? [] : [btn('keys', '키 변경', 216, 96, 42, 14, openKeys)], [   // 터치 화면은 버튼이 정해져 있다
      btn('demo', '보기', 170, 114, 88, 14, function () { openDemo('climb'); }),   // 장애물 보기 (장애물마다 대처법 장면)
      btn('close', '닫기', 110, 144, 100, 16, closeSettings),
      Object.assign(btn('lang', LANG_LABEL[LANG], 250, 17, 16, 13, cycleLang, 7), { lang: true }),   // 언어 (설정 창 제목 옆)
    ]);
  }
  if (screen === 'play' && run && run.intern && run.intern.card) return [internCardBtn()];
  switch (screen) {
    case 'title':
      return [
        Object.assign(btn('start', '시작하기', 122, 98, 76, 18, function () { screen = 'lobby'; focus = 0; }, 10), { tone: 'red' }),
        Object.assign(btn('settings', '', 298, 4, 18, 18, openSettings), { icon: 'gear' }),
        Object.assign(btn('lang', LANG_LABEL[LANG], 278, 4, 18, 18, cycleLang, 7), { lang: true }),   // 언어 (설정 옆)
      ];
    case 'lobby':
      return [
        Object.assign(btn('work', '업무 시작', 104, 150, 112, 18, function () { startNormal(); }, 10), { tone: 'red' }),   // 05-2 요소 4 (ESC: 타이틀로)
        btn('endless', '무한 모드', 224, 150, 84, 18, function () { startRun('endless'); }, 8),
        btn('intern', '인턴십', 12, 150, 84, 18, startIntern, 8),   // 연습 모드 대신 (2026-12-15)
        Object.assign(btn('settings', '', 226, 5, 18, 18, openSettings), { icon: 'gear' }),   // 설정 (층 명판과 D-30 사이)
        Object.assign(btn('lang', LANG_LABEL[LANG], 206, 5, 18, 18, cycleLang, 7), { lang: true }),   // 언어 (설정 옆)
      ];
    case 'pause':
      return [
        btn('resume', '계속하기', 100, 66, 120, 14, function () { screen = 'play'; focus = 0; }),
        btn('help', '조작법', 100, 84, 120, 14, openHelp),
        btn('settings', '설정', 100, 102, 120, 14, openSettings),
        btn('main', '메인으로', 100, 120, 120, 14, function () { log('quit to title'); toTitle(); }),
      ].concat(run && run.intern ? [btn('skip', '과제 건너뛰기', 100, 138, 120, 14, internSkip)] : [], [
        Object.assign(btn('lang', LANG_LABEL[LANG], 222, 102, 16, 14, cycleLang, 7), { lang: true }),   // 언어 (설정 옆)
      ]);
    case 'result':
      return [
        Object.assign(btn('again', result && result.kind === 'promote' ? '1층부터 다시' : '다시 하기', 63, 155, 62, 16, function () { if (!result || result.mode === 'normal') startNormal(); else startRun(result.mode); }, 8), { tone: 'red' }),   // 05-5 요소 5
        btn('share', '기록 공유', 129, 155, 62, 16, shareResult, 8),                                                                                     // 요소 2
        btn('lobby', '로비로', 195, 155, 62, 16, function () { screen = 'lobby'; focus = 0; }, 8),                                                       // 로비로 돌아가기 (ESC와 같다)
        Object.assign(btn('settings', '', 298, 4, 18, 18, openSettings), { icon: 'gear' }),   // 설정 (장애물 보기도 여기서)
        Object.assign(btn('lang', LANG_LABEL[LANG], 278, 4, 18, 18, cycleLang, 7), { lang: true }),   // 언어 (설정 옆)
      ];
  }
  return [];
}
function activate(b) {
  if (!b) return;
  sfx('sfx_click');
  b.fn();
}

/* ---------------------------------------------------------------------
 * 입력
 * ------------------------------------------------------------------- */
function menuMode() { return screen !== 'play' || !!(run && run.intern && run.intern.card) || settingsOpen || keysOpen || helpOpen || !!demo; }
window.addEventListener('keydown', function (e) {
  unlockAudio();
  const c = e.code;
  if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Space', 'Tab'].indexOf(c) >= 0) e.preventDefault();
  if (keyWait || (!menuMode() && !e.ctrlKey && !e.metaKey && Object.keys(KEYS).some(function (a) { return KEYS[a] === c; }))) e.preventDefault();   // 고른 키가 브라우저 단축 동작(빠른 찾기 등)을 부르지 않게
  if (e.repeat) return;
  if (keyWait) { bindKey(c); return; }
  if (screen === 'cutscene') { if (cs && cs.gate) { cs.gate = false; return; } if (c === 'Enter' || c === 'NumpadEnter' || c === 'Escape' || c === 'Space') skipCutscene(); return; }   // 첫 입력은 소리를 켜고 인트로 시작

  if (c === 'Escape') {
    if (demo) { closeDemo(); return; }
    if (helpOpen) { closeHelp(); return; }
    if (keysOpen) { closeKeys(); return; }
    if (settingsOpen) { closeSettings(); return; }
    if (screen === 'play') { screen = 'pause'; focus = 0; return; }
    if (screen === 'pause') { screen = 'play'; focus = 0; return; }
    if (screen === 'lobby') { toTitle(); return; }
    if (screen === 'result') { screen = 'lobby'; focus = 0; return; }
    return;
  }
  if (!menuMode()) {
    if (c === KEYS.stepL) keyStep(-1);
    else if (c === KEYS.stepR) keyStep(1);
    else if (c === KEYS.pause) { screen = 'pause'; focus = 0; }
    else if (c === KEYS.parryL) { keyParry(-1); if (run) run.held[0] = true; }   // held: 종이비행기 편대는 누르고 있어야 한다
    else if (c === KEYS.parryR) { keyParry(1); if (run) run.held[1] = true; }
    return;
  }
  if (c === KEYS.pause && screen === 'pause' && !settingsOpen && !keysOpen && !helpOpen && !demo && !/^Arrow|Enter$|^Space$/.test(c)) { screen = 'play'; focus = 0; return; }   // 바꾼 일시정지 키로도 다시 계속 (메뉴 키면 메뉴가 먼저)
  const bs = getButtons();
  if (!bs.length) return;
  if (c === 'ArrowUp' || c === 'ArrowLeft') focus = (focus + bs.length - 1) % bs.length;
  else if (c === 'ArrowDown' || c === 'ArrowRight' || c === 'Tab') focus = (focus + 1) % bs.length;
  else if (c === 'Enter' || c === 'NumpadEnter' || c === 'Space') {
    if (screen === 'result' && resultLock > 0) return;
    activate(bs[focus % bs.length]);
  }
});
function logicalPos(e) {
  const r = canvas.getBoundingClientRect();
  return { x: VIEW.x0 + (e.clientX - r.left) / r.width * VIEW.w, y: (e.clientY - r.top) / r.height * H };
}
function hitButton(p) {
  const bs = getButtons();
  for (let i = 0; i < bs.length; i++) {
    const b = bs[i];
    if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) return i;
  }
  return -1;
}
canvas.addEventListener('mousemove', function (e) {
  if (!menuMode()) return;
  const i = hitButton(logicalPos(e));
  if (i >= 0) focus = i;
});
canvas.addEventListener('mousedown', function (e) {
  unlockAudio();
  canvas.focus();
  if (screen === 'cutscene') { if (cs && cs.gate) { cs.gate = false; return; } skipCutscene(); return; }
  if (!menuMode()) return;
  const i = hitButton(logicalPos(e));
  if (i >= 0) {
    focus = i; keyWait = null;
    if (screen === 'result' && resultLock > 0) return;
    activate(getButtons()[i]);
  }
});
window.addEventListener('keyup', function (e) {
  if (!run) return;
  if (e.code === KEYS.parryL) run.held[0] = false;
  else if (e.code === KEYS.parryR) run.held[1] = false;
});
window.addEventListener('blur', function () { if (run) run.held = [false, false]; });
document.addEventListener('visibilitychange', function () {
  if (document.hidden && screen === 'play') { screen = 'pause'; focus = 0; }
});

/* ---------------------------------------------------------------------
 * 휴대폰 터치 조작: 키보드와 같은 동작을 버튼으로 (← → 오르기 = 아래 바깥, Z C 막기 = 그 위 안쪽, Ⅱ 일시정지).
 * 막기는 누르고 있는 동안 꾹(종이비행기 편대)으로 친다 — Z · C 키를 누르고 있는 것과 같다. 메뉴 · 컷신은 화면을 탭(클릭과 같음).
 * 버튼은 HTML로 캔버스 위에 띄워 여러 손가락을 따로 받는다. 판을 하는 동안에만 보인다.
 * ------------------------------------------------------------------- */
const touchUI = { el: null, on: false, lastFs: 0 };
function touchPress(id, down) {
  if (down) unlockAudio();
  if (screen !== 'play' || menuMode()) return;
  if (id === 'pause') { if (down) { screen = 'pause'; focus = 0; } return; }
  if (id === 'stepL') { if (down) keyStep(-1); }
  else if (id === 'stepR') { if (down) keyStep(1); }
  else if (id === 'parryL') { if (down) keyParry(-1); if (run) run.held[0] = down; }
  else if (id === 'parryR') { if (down) keyParry(1); if (run) run.held[1] = down; }
}
function goFullscreen() {   // 휴대폰: 탭할 때 전체 화면 + 세로 고정 (브라우저가 허락하는 곳에서만, 안 되면 그냥 둔다)
  const de = document.documentElement, now = performance.now();
  if (document.fullscreenElement || !de.requestFullscreen || now - touchUI.lastFs < 3000) return;
  touchUI.lastFs = now;
  de.requestFullscreen({ navigationUI: 'hide' }).then(function () {
    const o = window.screen && window.screen.orientation;   // (게임의 screen 변수와 다른, 브라우저의 화면 정보)
    if (o && o.lock) o.lock('portrait').catch(function () {});
  }).catch(function () {});
}
/* 터치 버튼 그림: 20×20 픽셀 그림을 그려 키운다 (오르기는 가로로 긴 32×20) (HUD 키 아이콘과 같은 짙은 바깥 테두리 · 밝은 안쪽 테두리, 누르면 초록).
 * 오르기 = 화살표, 막기 = 방패 (테두리 빨강, 누르면 빨강), 일시정지 = 두 막대 */
function touchPic(id, down) {
  const step = id === 'stepL' || id === 'stepR', W = step ? 32 : 20;
  const c = document.createElement('canvas'); c.width = W; c.height = 20;
  const g = c.getContext('2d');
  const px = function (x, y, w, h, col) { g.fillStyle = col; g.fillRect(x, y, w, h); };
  const parry = id === 'parryL' || id === 'parryR';
  const face = down ? (parry ? '#C24A64' : PAL.green) : '#2B2E35', rim = parry ? (down ? '#FFD0D8' : '#C24A64') : (down ? PAL.text : '#C9CCD1');
  const ink = down && !parry ? PAL.bg : PAL.text;
  px(1, 0, W - 2, 20, '#121317'); px(0, 1, W, 18, '#121317');           // 짙은 바깥 테두리 (모서리 한 칸 깎음)
  px(2, 1, W - 4, 18, rim); px(1, 2, W - 2, 16, rim);                    // 밝은 안쪽 테두리
  px(3, 2, W - 6, 16, face); px(2, 3, W - 4, 14, face);
  px(3, 16, W - 6, 1, 'rgba(0,0,0,.35)'); px(W - 4, 3, 1, 14, 'rgba(0,0,0,.2)'); // 아래·오른쪽 그늘
  px(3, 3, W - 7, 1, 'rgba(255,255,255,.18)');                          // 위 빛
  if (step) {                                                            // 긴 화살표 ◀━ ━▶ (머리 5칸 + 대)
    const L = id === 'stepL';
    for (let y = 5; y <= 14; y++) {
      const d = Math.abs(y - 9.5) - 0.5, w = 5 - d;
      if (L) px(6 + d, y, w, 1, ink); else px(W - 6 - 5, y, w, 1, ink);
    }
    if (L) px(11, 8, W - 17, 4, ink); else px(6, 8, W - 17, 4, ink);     // 긴 화살 대
  } else if (parry) {                                                    // 방패
    const sh = [[5, 4, 10], [5, 5, 10], [5, 6, 10], [5, 7, 10], [5, 8, 10], [5, 9, 10], [6, 10, 8], [7, 11, 6], [8, 12, 4], [9, 13, 2]];
    sh.forEach(function (r) { px(r[0] - 1, r[1], r[2] + 2, 1, '#141518'); });
    px(4, 3, 12, 1, '#141518'); px(9, 14, 2, 1, '#141518');
    sh.forEach(function (r, i) { px(r[0], r[1], r[2], 1, i < 2 ? '#A9B57C' : '#8A9A5B'); });
    const PL = id === 'parryL';                                           // 방패 가운데: 막는 방향 화살표 (왼쪽 막기 ◀, 오른쪽 막기 ▶)
    for (let k = 0; k < 3; k++) px(PL ? 6 + k : 13 - k, 8 - k, 1, 2 + 2 * k, '#E8E6DF');   // 화살촉
    px(PL ? 9 : 6, 8, 5, 2, '#E8E6DF');                                    // 화살 대
  } else {                                                               // 일시정지 Ⅱ
    px(6, 5, 3, 10, ink); px(11, 5, 3, 10, ink);
  }
  return c.toDataURL();
}
function sizeTouchUI() {
  if (!touchUI.el) return;
  const b = touchB();
  touchUI.el.style.setProperty('--b', b + 'px');
}
function buildTouchUI() {
  const css = document.createElement('style');
  css.textContent = [
    '#touch{position:fixed;left:0;top:0;right:0;bottom:0;pointer-events:none;z-index:5;display:none;-webkit-user-select:none;user-select:none;',
    '--b:100px;--m:max(8px,env(safe-area-inset-bottom));--s:max(8px,env(safe-area-inset-left));--e:max(8px,env(safe-area-inset-right))}',
    '#touch.on{display:block}',
    '#touch button{position:absolute;pointer-events:auto;touch-action:none;width:var(--b);height:var(--b);border:0;border-radius:0;padding:0;margin:0;',
    'background:var(--up) center/100% 100% no-repeat;image-rendering:pixelated;opacity:.88;font-size:0;color:transparent;',
    '-webkit-tap-highlight-color:transparent;outline:none}',
    '#touch button.dn{background-image:var(--dn);opacity:1}',
    '#touch button.step{width:calc(var(--b)*1.6)}',
    '#t-stepL{left:var(--s);bottom:var(--m)}#t-stepR{right:var(--e);bottom:var(--m)}',
    '#t-parryL{left:calc(var(--s) + var(--b)*.55);bottom:calc(var(--m) + var(--b)*1.08)}',
    '#t-parryR{right:calc(var(--e) + var(--b)*.55);bottom:calc(var(--m) + var(--b)*1.08)}',
    '#touch #t-pause{width:calc(var(--b)*.5);height:calc(var(--b)*.5);left:var(--s);top:max(8px,env(safe-area-inset-top))}',
    '#rotate{display:none;position:fixed;left:0;top:0;right:0;bottom:0;z-index:9;background:#1E1F22;color:#E8E6DF;',
    'align-items:center;justify-content:center;text-align:center;font:bold 18px "Noto Sans KR",sans-serif;line-height:1.6}',
    '@media (orientation:landscape) and (max-height:500px){#rotate{display:flex}}',   // 휴대폰은 세로로만
    'canvas{touch-action:manipulation}'
  ].join('');
  document.head.appendChild(css);
  const el = document.createElement('div'); el.id = 'touch';
  [['stepL', '◀', 'step'], ['parryL', '막기', 'parry'], ['parryR', '막기', 'parry'], ['stepR', '▶', 'step'], ['pause', 'Ⅱ', 'pause']].forEach(function (d) {
    const b = document.createElement('button'); b.id = 't-' + d[0]; b.className = d[2]; b.type = 'button';
    b.setAttribute('aria-label', d[1]);
    b.style.setProperty('--up', 'url(' + touchPic(d[0], false) + ')'); b.style.setProperty('--dn', 'url(' + touchPic(d[0], true) + ')');
    const up = function () { if (!b.classList.contains('dn')) return; b.classList.remove('dn'); touchPress(d[0], false); };
    b.addEventListener('pointerdown', function (e) {
      e.preventDefault(); e.stopPropagation();
      try { b.setPointerCapture(e.pointerId); } catch (err) { /* 손가락 하나 = 버튼 하나 */ }
      b.classList.add('dn'); touchPress(d[0], true);
    });
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up);
    b.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    el.appendChild(b);
  });
  document.body.appendChild(el); touchUI.el = el;
  sizeTouchUI(); window.addEventListener('resize', sizeTouchUI);
  const rot = document.createElement('div'); rot.id = 'rotate'; rot.innerHTML = '📱↻<br>화면을 세로로 돌려 주세요';
  document.body.appendChild(rot);
  document.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') goFullscreen(); }, true);
  window.addEventListener('orientationchange', function () { setTimeout(resize, 200); });
  window.addEventListener('resize', function () {   // 휴대폰을 가로로 돌리면 '세로로 돌려 주세요'가 덮으므로 판은 멈춘다
    if (phoneSideways() && screen === 'play') { screen = 'pause'; focus = 0; }
  });
}
function updateTouchUI() {   // 판을 하는 동안에만 버튼을 보인다. 숨길 때 누르고 있던 막기는 놓는다
  if (!touchUI.el) return;
  const want = screen === 'play' && !menuMode();
  if (want === touchUI.on) return;
  touchUI.on = want; touchUI.el.classList.toggle('on', want);
  if (!want) { touchUI.el.querySelectorAll('button.dn').forEach(function (b) { b.classList.remove('dn'); }); if (run) run.held = [false, false]; }
}
if (TOUCH) buildTouchUI();
applyLangDom();

/* ---------------------------------------------------------------------
 * 그리기 - 공통
 * ------------------------------------------------------------------- */
function drawButtons() {
  const bs = getButtons();
  if (focus >= bs.length) focus = 0;
  bs.forEach(function (b, i) {
    const f = i === focus;
    if (b.lang) {   // 언어 버튼: 톱니바퀴 버튼과 같은 모양, 글자는 지금 언어
      rect(b.x, b.y, b.w, b.h, PAL.bg, f ? 0.9 : 0.6);
      frameRect(b.x, b.y, b.w, b.h, f ? PAL.text : PAL.gray);
      txt(b.label, b.x + b.w / 2, b.y + b.h / 2 + 0.5, { align: 'center', base: 'middle', size: b.size || 7, bold: true, maxW: b.w - 2 });
      return;
    }
    if (b.icon) {   // 아이콘만 있는 버튼 (타이틀의 톱니바퀴)
      rect(b.x, b.y, b.w, b.h, PAL.bg, f ? 0.9 : 0.6);
      frameRect(b.x, b.y, b.w, b.h, f ? PAL.text : PAL.gray);
      if (!drawSprite('hud_icons', 'default', b.icon, 0, b.x + (b.w - 12) / 2, b.y + (b.h - 12) / 2, { anchor: 'tl', dw: 12, dh: 12, nofb: true })) txt('설정', b.x + b.w / 2, b.y + b.h / 2, { align: 'center', base: 'middle', size: 6 });
      return;
    }
    const red = b.tone === 'red';
    rect(b.x, b.y, b.w, b.h, red ? (f ? '#B84545' : PAL.red) : b.off ? '#4A4E55' : (f ? PAL.green : PAL.gray));   // 꺼짐은 고른 때도 회색 (테두리로 고른 것을 보인다)
    frameRect(b.x, b.y, b.w, b.h, f ? PAL.text : PAL.bg);
    if (red) frameRect(b.x + 1, b.y + 1, b.w - 2, b.h - 2, '#6E2626');
    txt(b.label, b.x + b.w / 2, b.y + b.h / 2 + 0.5, { align: 'center', base: 'middle', size: b.size || 8, color: b.off ? '#E8E6DF' : f && !red ? PAL.bg : PAL.text, shadow: !f || red, maxW: b.w - 4 });
  });
}
function drawHeart(x, y, full) {
  const ok = drawSprite('hud_icons', 'default', full ? 'heart' : 'heart_empty', 0, x, y, { anchor: 'tl', dw: 12, dh: 12, nofb: true });
  if (!ok) { rect(x, y, 10, 10, full ? PAL.red : PAL.gray, full ? 1 : 0.5); }
}
function drawBadgeIcon(x, y, size) {
  const ok = drawSprite('hud_icons', 'default', 'badge', 0, x, y, { anchor: 'tl', dw: size, dh: size, nofb: true });
  if (!ok) rect(x, y, size, size, PAL.green);
}

/* ---------------------------------------------------------------------
 * 05-1 타이틀
 * ------------------------------------------------------------------- */
// 타이틀 거리의 사원들: 서로 다른 속도로 좌우로 걷고, 화면 밖으로 나가면 반대편에서 다시 들어온다
function drawCommuters() {
  for (let i = 0; i < CONFIG.commuters; i++) {
    const dir = i % 3 === 1 ? -1 : 1, v = 9 + ((i * 7) % 5) * 1.6, span = W + 28;
    const x = (((20 + i * 64 + (i % 2) * 17 + dir * v * time) % span) + span) % span - 14;
    const at = time * (v / 11) + i * 0.37;
    drawSprite('commuter', 'default', 'walk', at, x, 166 - Math.abs(Math.sin(at * 7)) * 1.5, { scale: 24 / 19, fw: 10, fh: 20, nofb: true, flip: dir < 0 });   // 걸으며 들썩 (새 타이틀 배경의 거리 위, 2026-12-02) · 키를 플레이어(24px)에 맞춤 (2026-12-03)
  }
}
function drawTitle() {
  const titleOk = drawImg('title_bg', 0, 0, W, H, PAL.bg);
  drawCommuters();
  if (!titleOk) {
    // 어두운 빌딩 숲 + 가운데 본사 꼭대기만 불빛
    const hs = [60, 90, 50, 110, 70, 130, 55, 95, 65];
    for (let i = 0; i < hs.length; i++) rect(i * 36 - 4, H - hs[i], 30, hs[i], PAL.gray, 0.35);
    rect(136, 40, 48, 140, PAL.gray, 0.6);
    rect(150, 52, 20, 10, PAL.text);
  }
  const lg = A.images.logo;
  if (lg && lg.ok) {
    const iw = lg.img.naturalWidth, ih = lg.img.naturalHeight;
    const s = Math.min(1 / PX, 280 / iw, 70 / ih);
    ctx.drawImage(lg.img, Math.round((W - iw * s) / 2), 34, iw * s, ih * s); // 05-1 컨셉: 본사 앞 가운데 명판
    if (LANG !== 'ko') txtO('승급의 계단', 160, 34 + ih * s + 5, { align: 'center', size: 9, bold: true, color: '#F2C46A', maxW: 260 });   // 로고 그림은 한국어라 아래에 그 언어 이름
  } else {
    rect(50, 20, 220, 48, PAL.bg, 0.8);
    frameRect(50, 20, 220, 48, PAL.red);
    txt('승급의 계단', 160, 30, { align: 'center', size: 26, bold: true });
    txt('구조조정까지 D-30', 160, 58, { align: 'center', size: 8, color: PAL.green });
  }
  drawButtons();
  txt('v0.1 PoC · 승급의 계단 제작팀', 160, 172, { align: 'center', size: 6, color: PAL.gray });
}

/* ---------------------------------------------------------------------
 * 05-2 로비
 * ------------------------------------------------------------------- */
// 05-2 요소 3: 목걸이(올리브 끈)에 걸린 사원증 카드
function drawIdCard(x, y, rIdx) {
  const rank = CONFIG.rankNames[rIdx];
  rect(x + 27, 0, 4, y - 6, '#6E7A49'); rect(x + 43, 0, 4, y - 6, '#6E7A49');             // 목걸이 끈
  rect(x + 28, 0, 1, y - 6, PAL.green); rect(x + 44, 0, 1, y - 6, PAL.green);
  rect(x + 29, y - 9, 16, 12, '#9AA0A8'); frameRect(x + 29, y - 9, 16, 12, '#44484E');    // 집게
  rect(x, y, 74, 108, PAL.text); frameRect(x, y, 74, 108, PAL.gray);
  rect(x + 1, y + 1, 72, 13, PAL.green); rect(x + 30, y + 5, 14, 3, '#4E5733');           // 올리브 머리띠, 줄 구멍
  rect(x + 15, y + 19, 44, 48, '#3A3D43'); rect(x + 18, y + 22, 38, 42, '#9AA0A8');        // 사진
  drawSprite('player', rank, 'idle', time, x + 37, y + 64, { scale: 1.6, fw: 16, fh: 28, color: RANK_COLORS[rIdx] });
  [['NAME', '○○○'], ['TITLE', rank], ['DEPARTMENT', '총무팀']].forEach(function (row, i) {
    const yy = y + 73 + i * 11;
    txt(row[0], x + 5, yy, { size: 5, bold: true, color: '#2A2C31', shadow: false });
    txt(row[1], x + (row[0].length > 5 ? 44 : 28), yy, { size: 5, color: PAL.gray, shadow: false, maxW: 71 - (row[0].length > 5 ? 44 : 28) });
    rect(x + 4, yy + 8, 66, 1, '#9AA0A8', 0.6);
  });
}
// 로비 사원: 왼쪽 끝 ↔ 오른쪽 끝을 걷고, 끝에서 pause초 머문다 (커피를 마시다 서 있기)
function lobbyWalker(t, x0, x1, speed, pause) {
  const walk = (x1 - x0) / speed, P = 2 * (walk + pause), ph = ((t % P) + P) % P;
  if (ph < walk) return { x: x0 + speed * ph, dir: 1, anim: 'walk', at: ph };
  if (ph < walk + pause) return { x: x1, dir: -1, anim: ph - walk < pause * 0.6 ? 'coffee' : 'idle', at: ph - walk };
  if (ph < 2 * walk + pause) { const q = ph - walk - pause; return { x: x1 - speed * q, dir: -1, anim: 'walk', at: q }; }
  return { x: x0, dir: 1, anim: 'idle', at: ph - 2 * walk - pause };
}
function drawLobbyStaff() {
  const o = { fw: 16, fh: 24, nofb: true };
  // 자리에 앉은 직원 셋은 뺐다 (2026-12-02): 새 로비 배경의 책상 · 의자 · 화분 자리와 맞지 않았다. 바닥을 오가는 직원만 둔다
  const w = lobbyWalker(time + 2, 96, 236, 14, 3);                                           // 바닥을 오가는 사원
  drawSprite('staff', 'a', w.anim, w.at, Math.round(w.x), 148, Object.assign({ flip: w.dir < 0 }, o));
}
function drawLobby() {
  // 컨셉 05-2: 형광등 천장의 파티션 사무실(배경 bg_lobby) 위에 층 표시, D-30, 사원증, 화이트보드 기록, 업무 시작
  if (!drawImg('bg_lobby', 0, 0, W, H, null)) { drawImg('bg_zone1', 0, 0, W, H, PAL.bg); rect(0, 0, W, H, PAL.bg, 0.5); }
  // drawLobbyStaff(): 로비 사원은 그리지 않는다 (2026-12-02, 사람이 정함 — 그림이 새 로비 배경과 맞지 않았다)
  const rIdx = CONFIG.promoteFloors.filter(function (f) { return save.floor >= f; }).length;
  rect(124, 3, 72, 13, PAL.bg, 0.92); frameRect(124, 3, 72, 13, '#9AA0A8');                 // 1 층·직급
  txt('1F', 148, 9.5, { align: 'center', base: 'middle', size: 8, bold: true });
  txt(CONFIG.rankNames[0], 172, 9.5, { align: 'center', base: 'middle', size: 6, color: '#9AA0A8' });
  rect(248, 5, 64, 18, PAL.red); frameRect(248, 5, 64, 18, PAL.text); frameRect(249, 6, 62, 16, '#6E2626');   // 2 D-30
  txt('D-' + CONFIG.startDays, 280, 14.5, { align: 'center', base: 'middle', size: 11, bold: true });
  drawIdCard(12, 38, rIdx);                                                                 // 3 사원증
  rect(244, 80, 68, 22, PAL.bg, 0.9); frameRect(244, 80, 68, 22, PAL.gray);                // 5 화이트보드 위 기록
  txt(T('최고 ') + save.floor + 'F', 278, 87, { align: 'center', base: 'middle', size: 7, bold: true, maxW: 64 });
  txt(T('무한 최고 ') + save.endless + T('F · 랭킹 오프라인'), 278, 96, { align: 'center', base: 'middle', size: 5, color: '#9AA0A8', maxW: 66 });
  drawButtons();                                                                            // 4 업무 시작
}

/* ---------------------------------------------------------------------
 * 05-3 플레이
 * ------------------------------------------------------------------- */
// 사람 그림 크기 (1 = 원래 크기)
const MAN_SCALE = 1;
// 계단을 달려 오르는 몸짓. a = 한 칸 오르기 진행(0 → 1, 0.14초), run = 계속 오르는 중인 정도(1 → 멈추면 0.4초에 걸쳐 0).
// 한 칸마다 낮고 빠르게 들썩이고(발을 딛는 순간 살짝 눌림), 오르는 쪽으로 앞으로 기운다
function runFx(a, run, dir, h) {
  const s = a > 0 && a < 1 ? Math.sin(a * Math.PI) : 0;
  const sy = 1 + 0.05 * s - (a > 0.75 && a < 1 ? 0.06 * Math.sin((a - 0.75) / 0.25 * Math.PI) : 0);
  return { dy: -s * 2.5 + (1 - sy) * h / 2, sx: 1 + (1 - sy) * 0.8, sy: sy, rot: dir * (0.07 + 0.08 * run) * Math.max(run, s) };
}
// 위협 위 표시(!, ×, ↺, 꾹!, …)를 보일지: 10층까지만. 연습 모드와 장애물 보기에서는 늘 보인다 (결정 2026-11-25)
function showMarks() { return !!demo || run.mode === 'practice' || run.mode === 'intern' || run.floor <= 10; }
const PARRY_VAR = ['', '2', '3'];
const HIT_VAR = ['', '2', '3', '4', '5'];   // 맞은 자세: 맞을 때마다 다섯 중 하나 (발차기 젖힘, 날아가듯 뒤로, 배를 움켜쥠, 무릎 꿇음, 돌며 비틀 — PixelLab, 사람이 정함 2026-12-03)   // 막기 동작 이름 뒤에 붙는 것 (곧게 막기, 두 손 밀기, 위로 쳐내기)
function playerAnim(r) {
  let s = 'idle';
  if (r.ended) s = r.ended.kind === 'promote' ? 'proud' : r.ended.cause === 'hearts' ? 'ko' : 'hit' + HIT_VAR[r.hitVar || 0];   // 하트 0: 날아가 쓰러지는 동작 (사람이 정함 2026-12-03)
  else if (r.hitTimer > 0) s = 'hit' + HIT_VAR[r.hitVar || 0];
  else if (r.time - r.parryHitT < 0.17) s = (r.parryHitSide < 0 ? 'parry_hit_left' : 'parry_hit_right') + PARRY_VAR[r.parryVar];   // 막기 성공: 손이 번쩍 → 몸이 밀림
  else if (r.time >= r.parryStart[0] && r.time < r.parryEnd[0]) s = 'parry_left' + PARRY_VAR[r.parryVar];
  else if (r.time >= r.parryStart[1] && r.time < r.parryEnd[1]) s = 'parry_right' + PARRY_VAR[r.parryVar];
  else if (r.time - r.downT < 0.3) s = 'down';                          // 밀려 내려가기·떨어지기: 웅크려 내려 딛기
  else if (r.stepTimer > 0) s = r.steps % 2 ? 'climb_r' : 'climb_l';    // 칸마다 무릎을 번갈아 든다
  if (r.animState !== s) { r.animState = s; r.animStart = r.time; }
  return s;
}
function drawFlatTile(sx, sy, i, w, h) {   // 인턴십 바닥 칸: 연수실 비닐 바닥 (칸마다 줄눈, 윗면에 노랑·검정 안전 테이프)
  const x0 = sx - w / 2, tint = (i % 2) ? '#C4C4C0' : '#CBCBC7';
  // 그 과제의 계단 장애물 칸은 밝은 바닥에서도 한눈에 보이게 칸 전체를 그 색으로 (무늬는 계단과 같은 표시를 위에 그린다)
  const hc = isReverse(i) ? '#8E5BC4' : isEscalator(i) ? '#6E747C' : isWet(i) ? '#4F9CC4' : isCracked(i) ? '#9C7B62' : isVanish(i) ? '#BFE9FF' : null;
  rect(x0, sy, w, h, hc || tint); rect(x0, sy + h, w, 3, hc ? '#2A2C31' : '#A9A9A4');
  if (hc) frameRect(x0, sy, w, h, '#1E1F22');
  if (isCracked(i)) for (let k = 0; k < 6; k++) rect(x0 + 4 + k * 2.4, sy + 2 + (k % 3) * 2.5, 1.5, 1, '#3A2A20');
  rect(x0, sy, 1, h, '#9E9E99', 0.8);
  if (!hc) for (let t = 0; t < w; t += 4) rect(x0 + t, sy, 2, 1.5, Math.floor((t + i * w) / 4) % 2 ? '#E3B65C' : '#2A2C31');
  return true;
}
function drawPlayWorld() {
  const r = run;
  const zone = zoneOf(r.floor), practice = r.mode === 'practice';
  // 연습 모드: 계단 없는 평범한 사무실(로비 배경), 플레이어는 사무실 바닥에 선다
  if (practice) {   // 옆에서 본 사무실(bg_practice): 가구는 플레이어 크기, 발 높이에 바닥이 있어 경쟁 사원도 그 위를 걷는다
    if (!drawImg('bg_practice', 0, 0, W, H, null)) { drawImg('bg_lobby', 0, 0, W, H, PAL.bg); rect(0, PLAYER_Y + 2, W, H, '#3A3D42'); }
    [[30, 'cooler'], [96, 'plant'], [228, 'boxes'], [296, 'cabinet']].forEach(function (pr) {
      drawSprite('props', 'default', pr[1], 0, pr[0], PLAYER_Y + 2, { anchor: 'bc', fw: 16, fh: 24, nofb: true });
    });
  }
  else if (r.flat) {   // 인턴십: 밝은 사무실 복도 (바닥이 발 높이에 오게 46px(논리 23px) 위로)
    rect(0, 0, W, H, '#BBC3CD');
    if (!drawImg('bg_intern', 0, -23, W, H, null)) drawImg('bg_practice', 0, 0, W, H, PAL.bg);
  }
  else drawImg('bg_zone' + zone, 0, 0, W, H, PAL.bg);
  if (!practice && !r.flat && (!A.images['bg_zone' + zone] || !A.images['bg_zone' + zone].ok)) {
    // 아래로 흐르는 가로줄로 위로 오르는 느낌
    const off = (-r.camY) % 24;
    for (let y = -24; y < H + 24; y += 24) rect(0, y + off, W, 1, PAL.gray, 0.25);
  }
  if (!r.flat) rect(0, 0, W, H, PAL.bg, 0.15);
  // 상사의 눈 (배경): 눈은 보이지 않는다. 예고 5초 동안 화면이 붉어지고 먼 배경에 불꽃 하나가 천천히 나타났다 사라졌다 하며
  // (상사의 눈인지 아닌지 모르게), 훑을 때는 그 불꽃에서 거대한 레이저가 부채꼴로 퍼져 화면 전체를 위에서 아래로 쓸어내린다
  const gz = gazeState(r);
  if (gz && !r.flat) { drawGazeBackdrop(); drawDecoyGlints(); }   // 인턴십 연수실은 밝아서 밤 배경 장식은 그리지 않는다                   // 61층부터: 레이저 나오는 자리의 반짝이는 배경 + 배경 곳곳의 가짜 불꽃 (진짜와 같은 모양·박자)
  if (gz && (gz.warn || gz.sweep)) {
    const sx0 = gazeSrcX(gz.cycle), sy0 = GAZE_SRC_Y;
    if (gz.warn) {
      const k = 1 - gz.left / CONFIG.gazeWarn, late = gz.left < 1.5;
      rect(0, 0, W, H, '#C0302E', 0.12 * k);                            // 예고 동안 화면이 조금씩 붉어진다
      const e = CONFIG.gazeWarn - gz.left, fade = 0.5 - 0.5 * Math.cos(e * 2 * Math.PI / 1.25);   // 불꽃 하나: 1.25초마다 천천히 나타났다 사라짐
      drawGlint(sx0, sy0, 2 + (late ? 2 : 0) + fade * 1.5, fade * Math.min(1, e / 0.6));
    } else {
      const half = CONFIG.gazeWidth / 2, top = gz.y - half;
      rect(0, 0, W, H, '#C0302E', 0.08);                                // 훑는 동안 화면 전체가 붉게 번쩍
      for (let yy = sy0; yy < top; yy += 3) {                           // 불꽃에서 띠까지 부채꼴로 퍼지는 빛
        const t = (yy - sy0) / Math.max(1, top - sy0), w = lerp(14, W * 2.4, t);
        rect(sx0 - w / 2, yy, w, 3, '#C0302E', 0.2); rect(sx0 - w * 0.12, yy, w * 0.24, 3, '#FF5A4E', 0.3);
      }
      rect(0, top - 6, W, 6, '#C0302E', 0.14); rect(0, top + CONFIG.gazeWidth, W, 6, '#C0302E', 0.14);   // 바깥 번짐
      rect(0, top, W, CONFIG.gazeWidth, '#C0302E', 0.36);
      rect(0, gz.y - 6, W, 12, '#FF5A4E', 0.45); rect(0, gz.y - 3, W, 6, '#FFB0A0', 0.6); rect(0, gz.y - 1, W, 2, '#FFFFFF', 0.9);   // 뜨거운 하얀 심
      drawGlint(sx0, sy0, 10, 1);
    }
  }

  if (!practice) {   // ---- 계단, 층 바닥, 소품, 난간 (연습 모드에는 없다)
  const spf = CONFIG.stairsPerFloor;
  const RAIL = ['#4E5733', '#44484E', '#5C4F3B', '#5E2323', '#8A6A2E'][zone - 1];
  const PROPS = ['cooler', 'boxes', 'plant', 'cabinet'];
  // 층 바닥(콘크리트 슬래브)과 그 위 소품: 층이 바뀌는 칸 높이에 화면 끝까지 깐다
  if (!r.flat) for (let i = Math.floor((r.steps - 6) / spf) * spf; i <= r.steps + 14; i += spf) {
    if (i <= 0) continue;
    const sy = PLAYER_Y + (-i * CONFIG.stepH - r.camY);
    if (sy > H + 10 || sy < -40) continue;
    const h = (i * 2654435761) >>> 0, cx = 160 + (stairX(i) - r.camX);
    [-1, 1].forEach(function (side, k) {
      const px = cx + side * (64 + ((h >>> (k * 8)) % 50));
      drawSprite('props', 'default', PROPS[(h >>> (16 + k * 4)) % PROPS.length], 0, px, sy, { anchor: 'bc', fw: 16, fh: 24, nofb: true });
    });
    rect(0, sy, W, 7, '#4E5259'); rect(0, sy, W, 1, '#7B8088'); rect(0, sy + 7, W, 2, '#141518', 0.55);
  }
  // 계단 받침(stringer): 디딤판 아래를 계단 기울기대로 비스듬히 깎아, 아래가 뚫린 계단처럼 보이게 한다 (컨셉 05-3)
  const tileW = CONFIG.stepW * 2, tileH = CONFIG.stepH;
  const STR = ["#3A4226", "#33363C", "#463A2B", "#461A1A", "#5E4820"], STR_EDGE = ["#2C3320", "#26282C", "#352C20", "#341313", "#463618"];
  if (!r.flat) for (let i = r.steps + 14; i >= Math.max(0, r.steps - 6); i--) {
    const sx = 160 + (stairX(i) - r.camX);
    const sy = PLAYER_Y + (stairY(i) - r.camY);
    if (sy > H + 10 || sy < -30) continue;
    if (isVanish(i) && vanishState(r).gone) continue;   // 사라진 칸은 받침도 없다
    const d = Math.sign(stairX(i + 1) - stairX(i)) || 1, half = CONFIG.stepW / 2;
    for (let c = 0; c < half * 2 * PX; c++) {
      const x = sx - half + c / PX, u = Math.round((tileH * 0.6 - d * (x + 0.5 / PX - sx) * (tileH / (half * 2))) * PX) / PX;
      rect(x, sy + tileH, 1 / PX, u, STR[zone - 1]);
      rect(x, sy + tileH + u - 1 / PX, 1 / PX, 1 / PX, STR_EDGE[zone - 1]);
    }
  }
  // 계단 디딤판
  const floorLabels = [];
  for (let i = r.steps + (r.flat ? 9 : 14); i >= Math.max(0, r.steps - (r.flat ? 9 : 6)); i--) {
    const sx = 160 + (stairX(i) - r.camX);
    const sy = PLAYER_Y + (stairY(i) - r.camY);
    if (sy > H + 10 || sy < -10) continue;
    const landing = !r.flat && i % spf === 0;
    // 금 간 계단: 위에 서 있으면 시간이 갈수록 흔들리고 붉어지며 부스러기가 떨어진다
    const cracked = isCracked(i), shake = cracked && i === r.steps ? r.crackT / CONFIG.crackTime : 0;
    const jx = shake ? Math.round(Math.sin(r.time * 70) * shake * 1.5 * PX) / PX : 0;
    const sdef = A.sprites.stairs && A.sprites.stairs.def, hasCrack = !!(sdef && sdef.animations && sdef.animations.cracked);
    const wet = isWet(i), hasWet = !!(sdef && sdef.animations && sdef.animations.wet);
    // 사라지는 칸: 없어진 동안은 윤곽만, 없어지기 1초 전부터 깜박인다. 윗면의 하늘색 선이 표시
    const van = isVanish(i), vst = vanishState(r);
    if (van && vst.gone) {   // 없어진 칸: 발 디딜 곳 없음 — 붉은 점선 테두리와 X (올라서면 떨어진다)
      const x0 = sx - CONFIG.stepW / 2;
      rect(x0, sy, CONFIG.stepW, tileH, '#FF5A4A', 0.08);
      dashRect(x0, sy, CONFIG.stepW, tileH, '#FF6A5E', 0.85, r.time * 6);
      for (let k = 0; k < 5; k++) { rect(sx - 2.5 + k, sy + 2 + k, 1, 1, '#FF8A7A', 0.8); rect(sx + 2.5 - k - 1, sy + 2 + k, 1, 1, '#FF8A7A', 0.8); }
      continue;
    }
    const vanK = van && vst.warn ? 1 - vst.goneIn / CONFIG.vanishWarn : 0;   // 없어지기까지 다가올수록 1
    if (van && vst.warn && Math.floor(time * (10 + vanK * 14)) % 2 === 0) ctx.globalAlpha = 0.35;
    const ok = r.flat ? drawFlatTile(sx, sy, i, CONFIG.stepW, tileH) : drawSprite('stairs', 'zone' + zone, cracked && hasCrack ? 'cracked' : wet && hasWet ? 'wet' : 'tile', time, sx + jx, sy, { anchor: 'tc', dw: tileW, dh: tileH, nofb: true });
    ctx.globalAlpha = 1;
    if (van) rect(sx - CONFIG.stepW / 2, sy, CONFIG.stepW, 1, '#9FE0FF', 0.8);
    if (vanK > 0) {   // 없어지기 직전: 붉은·하늘색 테두리가 번쩍이고 아래로 부서져 내린다
      const x0 = sx - CONFIG.stepW / 2, blink = Math.floor(time * (8 + vanK * 16)) % 2;
      frameRect(x0, sy, CONFIG.stepW, tileH, blink ? '#FF6A5E' : '#9FE0FF');
      for (let k = 0; k < 3 + Math.floor(vanK * 6); k++) rect(x0 + hz(k * 7 + i) * CONFIG.stepW, sy + tileH + ((r.time * 40 + k * 5) % 10) * vanK, 1, 1, '#9FE0FF', 0.8);
    }
    if (isReverse(i)) {     // 거꾸로 칸: 보라색 윗면과 엇갈린 화살표
      const x0 = sx - CONFIG.stepW / 2, w = CONFIG.stepW, cx = sx, cy = sy + 6;
      rect(x0, sy, w, 2, '#B07CE0', 0.9); rect(x0, sy + 2, w, 1, '#6E4A99', 0.7);
      rect(cx - 5, cy - 2, 7, 1, '#D4A5FF'); rect(cx - 5, cy - 3, 1, 3, '#D4A5FF');      // ← 위
      rect(cx - 2, cy + 1, 7, 1, '#D4A5FF'); rect(cx + 4, cy, 1, 3, '#D4A5FF');          // → 아래
    }
    if (isEscalator(i)) {   // 내려가는 에스컬레이터: 쇠빛 디딤판 위로 홈이 내려가는 쪽으로 흐른다
      const x0 = sx - CONFIG.stepW / 2, w = CONFIG.stepW, down = -(Math.sign(stairX(i) - stairX(i - 1)) || 1);
      rect(x0, sy, w, 3, '#9AA0A8', 0.6);
      for (let g = 0; g < 5; g++) { const gx = ((g * 4.4 + down * r.time * 14) % w + w) % w; rect(x0 + gx, sy, 1, 3, '#2A2C31', 0.85); }
      rect(x0, sy + 3, w, 1, '#E3B65C', 0.7);
      for (const ax of [x0 + w * 0.3, x0 + w * 0.7]) { rect(ax - 2, sy + 6, 5, 1, '#E3B65C', 0.9); rect(ax - 1, sy + 7, 3, 1, '#E3B65C', 0.9); rect(ax, sy + 8, 1, 1, '#E3B65C', 0.9); }   // 아래 화살표
    }
    if (wet) {   // 전기: 예고 때는 전선 끝에서 불꽃이 튀고, 흐를 때는 물 위로 번개가 친다
      const sh = shockState(r.time), x0 = sx - CONFIG.stepW / 2, w = CONFIG.stepW;
      if (sh.live) {   // 흐르는 동안: 칸이 번쩍이고, 지그재그 번개 네 줄이 위로 치솟고, 불꽃이 사방으로 튄다 (올라서 있으면 감전)
        const fl = Math.floor(r.time * 30);
        rect(x0 - 2, sy - 4, w + 4, tileH + 6, '#7FD8FF', 0.2 + 0.14 * (fl % 2));
        rect(x0, sy, w, tileH, '#E8FBFF', fl % 3 === 0 ? 0.5 : 0.18);
        const c = fl % 2 ? '#FFF6B0' : '#E8FBFF';
        for (let x = 0; x < w; x += 1 / PX) rect(x0 + x, sy - 1 + Math.round(Math.sin((x + r.time * 40) * 3.1) * 1.5 * PX) / PX, 1 / PX, 1 / PX, c);
        for (let b = 0; b < 4; b++) {
          const sd = fl * 7 + b * 13 + i * 3; let bx = x0 + w * (0.12 + 0.25 * b) + (hz(sd) - 0.5) * 4, by = sy;
          const hgt = 8 + hz(sd + 1) * 10;
          for (let k = 0; k < 5; k++) { const nx = bx + (hz(sd + k * 5 + 2) - 0.5) * 6, ny = by - hgt / 5; zap(bx, by, nx, ny, '#FFFFFF', '#7FD8FF'); bx = nx; by = ny; }
        }
        for (let k = 0; k < 10; k++) { const sd = fl * 11 + k * 17 + i; rect(x0 - 3 + hz(sd) * (w + 6), sy - 2 - hz(sd + 1) * 14, 1, 1, k % 2 ? '#FFFFFF' : '#FFF6B0'); }
      } else if (sh.warn) {   // 예고: 흐르기가 다가올수록 불꽃이 잦아지고 커지며, 0.3초 전부터 노란 테두리가 깜박인다
        const k = 1 - sh.shockIn / CONFIG.shockWarn, fl = Math.floor(r.time * 24);
        for (let q = 0; q < 2 + Math.floor(k * 7); q++) {
          const sd = fl * 5 + q * 19 + i; if (hz(sd + 3) > 0.35 + k * 0.5) continue;
          const bx = x0 + hz(sd) * w, by = sy; zap(bx, by, bx + (hz(sd + 1) - 0.5) * 4, by - 2 - k * 5 * hz(sd + 2), '#FFF6B0', '#E3C24A');
        }
        if (sh.shockIn < 0.3 && fl % 2) frameRect(x0, sy, w, tileH, '#FFE680');
      }
    }
    if (cracked && !shake) {   // 멀리서도 보이게: 금 간 자리에 붉은 실금 (서 있으면 무너진다)
      const x0 = sx - CONFIG.stepW / 2;
      for (let k = 0; k < 4; k++) rect(x0 + CONFIG.stepW * (0.3 + k * 0.1), sy + 1 + k, 1, 1, '#E0584C', 0.7);
    }
    if (shake) {   // 서 있는 동안: 금이 퍼지며 붉게 고동치고, 무너지기 직전엔 테두리가 번쩍이며 덩어리가 떨어진다
      const x0 = sx - CONFIG.stepW / 2 + jx, pulse = 0.5 + 0.5 * Math.sin(r.time * (8 + shake * 22));
      rect(x0, sy, CONFIG.stepW, tileH, PAL.red, (0.25 + 0.35 * pulse) * shake);
      const n = 2 + Math.floor(shake * 6);
      for (let k = 0; k < n; k++) {   // 갈라지는 금 (가운데에서 퍼진다)
        let cx = sx + jx, cy = sy + tileH / 2;
        for (let s2 = 0; s2 < 3; s2++) { const nx = cx + (hz(k * 9 + s2 + i) - 0.5) * 10 * shake, ny = cy + (hz(k * 9 + s2 + i + 4) - 0.5) * tileH; zap(cx, cy, nx, ny, '#FFB0A0', '#B02A22'); cx = nx; cy = ny; }
      }
      if (shake > 0.6 && Math.floor(r.time * 16) % 2) frameRect(x0, sy, CONFIG.stepW, tileH, '#FF6A5E');
      for (let d = 0; d < 4 + Math.floor(shake * 8); d++) rect(x0 + ((d * 37 + r.steps * 11) % CONFIG.stepW), sy + tileH + ((r.time * 60 + d * 9) % 16), 1 + (d % 2), 1 + (d % 2), '#3A3D43');
    }
    if (!ok) {
      rect(sx - tileW / 2, sy, tileW, tileH, landing ? PAL.red : PAL.gray);
      rect(sx - tileW / 2, sy, tileW, 2, landing ? PAL.text : PAL.green);
    }
    if (landing && i > 0) floorLabels.push([(i / spf + 1) + 'F', sx, sy + 8]);
  }
  floorLabels.forEach(function (l) { rect(l[1] - 8, l[2] - 1, 16, 9, '#141518', 0.55); txt(l[0], l[1], l[2], { size: 6, align: 'center', color: PAL.text }); });   // 층 표시는 칸 위에, 짙은 바탕
  // 난간: 칸마다 기둥, 이웃 칸 기둥끼리 손잡이로 잇는다 (아트 픽셀 단위로 그려 계단처럼 각지게)
  if (!r.flat) for (let i = Math.max(0, r.steps - 6); i < r.steps + 14; i++) {
    const ax = 160 + (stairX(i) - r.camX), ay = PLAYER_Y + (stairY(i) - r.camY);
    const bx = 160 + (stairX(i + 1) - r.camX), by = ay - CONFIG.stepH;
    if (ay > H + 20 || ay < -20) continue;
    rect(ax - 0.5, ay - 12, 1, 12, RAIL, 0.9);
    const n = Math.max(1, Math.round(Math.max(Math.abs(bx - ax), Math.abs(by - ay)) * PX));
    for (let s = 0; s <= n; s++) rect(Math.round((ax + (bx - ax) * s / n) * PX) / PX - 0.5, Math.round((ay - 12 + (by - ay) * s / n) * PX) / PX, 1, 1 / PX * 2, RAIL);
  }
  } else {           // 연습 모드: 발밑 그림자
    rect(playerScreenX() - 9, PLAYER_Y + 1, 18, 2, '#0A0B0D', 0.45);   // 발밑 그림자
  }
  // 경쟁 사원 (장식)
  if (CONFIG.showRivalCameo && !r.flat && r.floor < CONFIG.rivalFromFloor && r.rivalIdx >= r.steps - 3 && r.rivalIdx <= r.steps + 14) {
    const sx = 160 + (stairX(r.rivalIdx) - r.camX);
    const sy = PLAYER_Y + (-r.rivalIdx * CONFIG.stepH - r.camY);
    ctx.globalAlpha = 0.75;
    drawSprite('rival', 'default', 'idle', time, sx, sy + 1, { scale: MAN_SCALE, fw: 14 * MAN_SCALE, fh: 26 * MAN_SCALE, color: PAL.red, flip: dirAt(r.rivalIdx) < 0 });   // 계단 아래 끝에 서 있는 경쟁 사원 (서 있기)
    ctx.globalAlpha = 1;
  }
  // 플레이어
  const px = playerScreenX();
  const anim = playerAnim(r);
  const rc = RANK_COLORS[r.rankIdx];
  const po = { scale: MAN_SCALE, fw: 16 * MAN_SCALE, fh: 28 * MAN_SCALE, color: rc, flip: r.facing < 0 && anim.indexOf('parry') !== 0 };   // 막기 프레임은 막는 쪽을 본다 (왼쪽 · 오른쪽 그림이 따로) — 뒤집지 않는다
  let pdy = 0;
  if (anim === 'climb_r' || anim === 'climb_l' || anim === 'idle') {                                  // 계단을 달려 오르는 몸짓 (막기·맞기 동작은 그대로)
    const since = r.time - r.lastStepT, run = clamp(1 - (since - 0.14) / 0.4, 0, 1), mdir = dirAt(Math.max(0, r.steps - 1));
    const fx = runFx(r.stepTimer > 0 ? 1 - r.stepTimer / 0.14 : 0, run, mdir, 28 * MAN_SCALE);
    po.sx = fx.sx; po.sy = fx.sy; po.rot = fx.rot; pdy = fx.dy;
    if (r.stepTimer > 0) {                                                  // 발밑 먼지: 디딘 칸 뒤쪽으로 흩어진다
      const k = 1 - r.stepTimer / 0.14;
      for (let j = 0; j < 3; j++) rect(px - mdir * (5 + k * (6 + j * 4)), PLAYER_Y + 1 - k * (2 + j * 2), 2, 2, '#C9CCD1', 0.6 * (1 - k));
    }
  }
  for (let dy = -30; dy <= 0; dy += 2) { const k = (dy + 15) / 17, w = Math.sqrt(Math.max(0, 1 - k * k)) * 13; rect(px - w, PLAYER_Y + dy, w * 2, 2, '#F2E6D0', 0.06); }   // 플레이어 뒤 은은한 빛
  if (QA_HOOK) QA_HOOK('player', null, px, PLAYER_Y + 2 + pdy);
  drawSprite('player', CONFIG.rankNames[r.rankIdx], anim, r.time - r.animStart, px, PLAYER_Y + 2 + pdy, po);
  // 투척물 + 예고
  // 월드 좌표 -> 화면 좌표 (경쟁 사원 발 위치)
  const sx = function (wx) { return 160 + (wx - r.camX); };
  const sy = function (wy) { return PLAYER_Y + (wy - r.camY) + 1; };
  r.leavers.forEach(function (l) {
    const k = (r.time - l.t0) / 0.5;
    ctx.globalAlpha = clamp(1 - k, 0, 1);
    drawSprite('rival', 'default', 'leave', r.time - l.t0, sx(l.wx) + l.side * k * 90, sy(l.wy), { scale: MAN_SCALE, fw: 14 * MAN_SCALE, fh: 26 * MAN_SCALE, color: PAL.red, flip: l.side < 0 });
    ctx.globalAlpha = 1;
  });
  r.fallers.forEach(function (f) {   // 계단 장애물에 당한 경쟁 사원: 감전은 하얗게 떨다 사라지고, 떨어지면 돌며 아래로
    const t = r.time - f.t0, k = t / 0.8, o = { scale: MAN_SCALE, fw: 14 * MAN_SCALE, fh: 26 * MAN_SCALE, color: PAL.red, flip: f.side < 0 };
    if (f.kind === 'shock') {
      ctx.globalAlpha = clamp(1 - k, 0, 1);
      drawSprite('rival', 'default', 'walk', 0, sx(f.wx) + Math.sin(t * 80) * 1.5, sy(f.wy), o);
      ctx.globalAlpha = 1;
      if (Math.floor(t * 20) % 2) rect(sx(f.wx) - 8, sy(f.wy) - 26, 16, 26, '#9FE0FF', 0.5 * (1 - k));
    } else if (f.kind === 'gaze') {   // 상사의 눈에 들켰다: 그 자리에 굳어 붉게 깜박이며 사라진다
      ctx.globalAlpha = clamp(1 - k, 0, 1);
      drawSprite('rival', 'default', 'idle', 0, sx(f.wx), sy(f.wy), o);
      ctx.globalAlpha = 1;
      if (Math.floor(t * 12) % 2 === 0) rect(sx(f.wx) - 8, sy(f.wy) - 26, 16, 26, '#FF5A4A', 0.45 * (1 - k));
    } else {
      ctx.globalAlpha = clamp(1 - k * 0.8, 0, 1);
      o.rot = f.side * t * 6;
      drawSprite('rival', 'default', 'down', t, sx(f.wx) + f.side * 20 * t, sy(f.wy) + 160 * t * t, o);
      ctx.globalAlpha = 1;
    }
  });
  r.projs.forEach(function (p) {
    if (p.type === 'rival') {
      // 층 바닥 위를 걸어 들어오고, 플레이어가 더 높이 있으면 계단을 따라 쫓아 오른다. 붙으면 플레이어 칸으로 덤벼 친다
      const rp = rivalPos(p), left = p.impactT - r.time;
      let x = sx(rp.x), y = sy(rp.y), anim = 'walk', at = p.phase === 'stand' ? 0 : r.time - p.enterT;
      if (p.locked && left < CONFIG.rivalLeap) {
        const k = 1 - left / CONFIG.rivalLeap;
        x = lerp(x, px + p.side * 12, k); y = lerp(y, PLAYER_Y + 1, k) - Math.sin(k * Math.PI) * 8; anim = 'attack';
      }
      const ro = { scale: MAN_SCALE, fw: 14 * MAN_SCALE, fh: 26 * MAN_SCALE, color: PAL.red, flip: x > px };
      if (!p.locked && (p.phase === 'stand' || p.waiting || (p.phase === 'climb' && p.ri >= r.steps - 1 - 1e-6))) { anim = 'idle'; at = r.time; }   // 서 있기: 바닥에 섰을 때, 기다릴 때, 바로 뒤 칸에서 덤비기 전
      if (p.downT !== undefined && r.time - p.downT < 0.3) { anim = 'down'; at = r.time - p.downT; }   // 밀려 내려가는 중
      if (anim === 'walk' && p.phase === 'climb' && !p.waiting && p.ri < r.steps - 1 - 1e-6) {   // 계단을 달려 오를 때: 앞으로 기울고 다리를 빨리, 칸마다 낮게 들썩
        const f = p.ri - Math.floor(p.ri);
        y -= Math.sin(f * Math.PI) * 2; ro.rot = dirAt(Math.floor(p.ri)) * 0.15; at *= 2; anim = 'climb';
      } else if (anim === 'walk' && p.phase === 'walk') {                       // 층 바닥을 달려올 때: 들썩이며 앞으로 기운다
        y -= Math.abs(Math.sin(at * 16)) * 2; ro.rot = (x > px ? -1 : 1) * 0.1; at *= 1.6;
      }
      if (QA_HOOK) QA_HOOK('rival', p, x, y);
      drawSprite('rival', 'default', anim, at, x, y, ro);
      if (r.time >= p.spawnT) edgeMark(x, y - 35, false);
      if (p.waiting && showMarks()) txt('…', x + 10, y - 36, { align: 'center', base: 'middle', size: 9, bold: true, color: '#E3B65C' });   // 계단 장애물 앞에서 기다리는 중
      if (r.time >= p.spawnT && showMarks()) {
        const wk = drawSprite('warning', 'default', 'blink', r.time - p.spawnT, x, y - 35, { anchor: 'c', fw: 8, fh: 12, nofb: true });
        if (!wk && Math.floor(time * 8) % 2 === 0) { rect(x - 5, y - 42, 10, 14, PAL.red); txt('!', x, y - 35, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false }); }
      }
      return;
    }
    const ax = px, ay = PLAYER_Y;   // 투척물은 플레이어를 향한다 (의자만 생길 때의 계단 줄을 따라 정해진 길로)
    if (p.type === 'airplane') { drawAirplanes(p, ax, ay); return; }
    if (p.type === 'envelope') { drawEnvelopes(p, ax, ay); return; }
    if (p.type === 'chair') { drawRollingChair(p, px); return; }
    if (r.time < p.spawnT) return;                           // 모니터: 아직 형광등이 깜박이는 중
    const prog = clamp((r.time - p.spawnT) / Math.max(0.01, p.impactT - p.spawnT), 0, 1), tt = r.time - p.spawnT;   // 날아오는 시간(돌아오는 스테이플러는 0.9초)
    const tx = ax + p.side * 8, ty = ay - 16;                // 맞는 자리 (정해진 자리)
    let x, y;
    if (p.bounce) {                                          // 포스트잇: 튕겨 나갔다가 같은 쪽으로 돌아온다
      x = tx + p.side * 64 * Math.sin(prog * Math.PI); y = ty - 26 * Math.sin(prog * Math.PI);
    } else if (p.type === 'suitcase') {                      // 아래에서 솟아 날아오다가 도중에 터진다
      const x0 = ax + p.side * 80, y0 = H + 14, bx = ax + p.side * 40, by = ay - 34;
      const u = Math.min(1, prog / (1 - CONFIG.suitcaseBurst / CONFIG.warnTime));
      x = lerp(x0, bx, u); y = lerp(y0, by, u) - Math.sin(Math.pow(u, 0.7) * Math.PI) * 56;
    } else if (p.type === 'phone') {                         // 화면 아래에서 솟아 꼭대기에서 잠깐 멈칫한 뒤 중력처럼 빨라지며 떨어진다
      const x0 = ax + p.side * 80, y0 = H + 14;
      x = lerp(x0, tx, prog); y = lerp(y0, ty, prog) - Math.sin(Math.pow(prog, 0.7) * Math.PI) * 84;
    } else if (p.type === 'monitor') {                       // 위층 창이 깨지며 70도 사선으로 떨어진다 (처음엔 느리고 중력처럼 빨라짐)
      const y0 = ty - 96, x0 = tx + p.side * (ty - y0) / Math.tan(CONFIG.monitorAngle * Math.PI / 180), e = prog * (0.25 + 0.75 * prog);
      x = lerp(x0, tx, e); y = lerp(y0, ty, e);
    } else if (p.type === 'paper') {                         // 던진 쪽에서 머리 위로 넘어가, 반대쪽에서 돌아와 맞는다
      const x0 = p.from < 0 ? -16 : W + 16, mx = ax + p.side * 36, my = ay - 36;
      if (prog < 0.65) { const u = prog / 0.65; x = lerp(x0, mx, u); y = lerp(ty, my, u) - Math.sin(u * Math.PI) * 14; }
      else { const v = (prog - 0.65) / 0.35; x = lerp(mx, tx, v); y = lerp(my, ty, v); }
    } else if (p.type === 'stapler' && p.returned) {         // 막힌 스테이플러: 막은 자리에서 뒤로 튕겨 나갔다가 머리 위로 휘어 반대쪽에서 맞는다
      const b = bezier3(prog, [ax - p.side * 8, ty], [ax - p.side * 96, ty - 40], [ax + p.side * 84, ty - 76], [tx, ty]);
      x = b[0]; y = b[1];
    } else {                                                 // 결재판: 옆에서 날아온다
      const x0 = p.side < 0 ? -16 : W + 16;
      x = lerp(x0, tx, prog); y = ty - Math.sin(prog * Math.PI) * 6;
    }
    if (QA_HOOK) QA_HOOK('proj', p, x, y);
    // 회전: 모니터·전화기는 불규칙하게 빙글빙글, 결재판은 납작한 판이 수평으로 도는 것처럼 폭이 줄었다 늘었다 한다
    const so = { anchor: 'c', fw: 12, fh: 9, color: PAL.text, flip: p.side > 0 };
    let at = r.time - p.spawnT;
    if (p.type === 'suitcase' && r.time >= p.impactT - CONFIG.suitcaseBurst) {   // 터졌다: 서류·결재판이 사방으로, 두 장은 플레이어에게
      const t0 = r.time - (p.impactT - CONFIG.suitcaseBurst);
      // 열린 가방은 덮개가 젖혀진 채 돌며 아래로 떨어진다
      drawSprite('projectiles', 'default', 'suitcase_open', 0, x + p.side * 30 * t0, y - 30 * t0 + 160 * t0 * t0, { anchor: 'c', scale: 1.35, rot: p.ph + t0 * 5, fw: 12, fh: 9, color: '#2E2A28' });
      for (let j = 0; j < 7; j++) {
        const ang = p.ph + j * 0.9, toMe = j < 2;
        const vx = toMe ? (tx - x) / CONFIG.suitcaseBurst : Math.cos(ang) * 120, vy = toMe ? (ty - y) / CONFIG.suitcaseBurst : Math.sin(ang) * 90 - 40;
        drawSprite('projectiles', 'default', p.debris, 0, x + vx * t0, y + vy * t0 + (toMe ? 0 : 120 * t0 * t0), { anchor: 'c', scale: 0.7, rot: ang + t0 * 9, fw: 8, fh: 6, color: PAL.text });
      }
      if (t0 < 0.08) rect(x - 10, y - 10, 20, 20, PAL.text, 0.8 - t0 * 10);   // 터지는 빛
      return;
    }
    if (p.type === 'monitor' || p.type === 'phone' || p.type === 'suitcase' || p.type === 'stapler') { so.rot = p.ph + p.spin * tt + 0.8 * Math.sin(p.wob * tt * 3); at = 0; }
    if (p.type === 'suitcase') so.scale = 1.35;             // 서류가방은 크게 (서류·결재판과 헷갈리지 않게)
    else if (p.type === 'clipboard' || p.type === 'coffee' || p.type === 'sticky') { const c = Math.cos(tt * 13 + p.ph); so.sx = (c < 0 ? -1 : 1) * Math.max(0.14, Math.abs(c)); so.sy = 0.82; so.rot = 0.12 * p.side; at = 0; }
    if (p.type === 'stapler') drawStapler(x, y, so.rot || 0, tt, p.side > 0);                                // 스테이플러 (그림 없이 그린다)
    else if (p.type === 'sticky') drawSprite('sticky', STICKY_COLORS[p.hp], 'fly', at, x, y, so);   // 색 = 남은 횟수
    else drawSprite('projectiles', 'default', p.type === 'paper' ? 'document' : p.type, at, x, y, so);
    edgeMark(x, y - 16, p.type === 'coffee');
    const wx = clamp(x, VIEW.x0 + 8, VIEW.x0 + VIEW.w - 8), wy = y - 16;
    if (p.type === 'coffee') { if (showMarks()) txtO('×', wx, wy, { align: 'center', base: 'middle', size: 13, bold: true, color: '#FF5A4E' }); return; }   // 막지 말라는 표시
    if (!showMarks()) return;                                // 10층 위: 위협 위 표시 없음
    const wk = drawSprite('warning', 'default', 'blink', r.time - p.spawnT, wx, wy, { anchor: 'c', fw: 8, fh: 12, nofb: true });
    if (!wk && Math.floor(time * 8) % 2 === 0) {
      rect(wx - 5, wy - 7, 10, 14, PAL.red);
      txt('!', wx, wy, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false });
    }
    if (p.type === 'stapler' && p.returned) txt('↺', wx + 9, wy, { align: 'center', base: 'middle', size: 8, bold: true, color: '#E3B65C' });   // 돌아오는 중
  });
  // 효과
  r.sparks.forEach(function (s) { rect(s.x, s.y, 2, 2, s.color, 1 - s.t / 0.4); });
  r.texts.forEach(function (t) {   // 떠오르는 글자: 0.3초 동안 또렷하게, 밝은 색 + 테두리
    ctx.globalAlpha = t.t < 0.3 ? 1 : clamp(1 - (t.t - 0.3) / 0.5, 0, 1);
    txtO(t.s, t.x, t.y, { align: 'center', size: 9, bold: true, color: t.color === PAL.green ? '#C8F06A' : t.color === PAL.red ? '#FF6A5E' : t.color });
    ctx.globalAlpha = 1;
  });
  // 모니터 예고: 형광등이 불규칙하게 깜박인다 (화면이 어두워졌다 밝아짐, 떨어질 쪽 위가 더 깜박임)
  r.projs.forEach(function (p) {
    if (p.type !== 'monitor' || p.done || r.time > p.spawnT + 0.12) return;
    const f = [0.5, 0.05, 0.38, 0, 0.55, 0.12, 0.3, 0][Math.floor((r.time - p.warnT) * 24) % 8];
    rect(0, 0, W, H, '#08090B', f);
    rect(px + p.side * 52 - 30, 0, 60, 3, PAL.text, Math.max(0, 0.22 - f * 0.35));
  });
  // 상사의 눈 (앞): 레이저가 플레이어 위로도 보이게 옅게 한 번 더, 예고 숫자
  if (gz && gz.sweep) { rect(0, gz.y - CONFIG.gazeWidth / 2, W, CONFIG.gazeWidth, '#C0302E', 0.14); txtO('멈추기!', 160, 40, { align: 'center', base: 'middle', size: 8, bold: true, color: '#FF8A7A' }); }
  if (r.flash > 0) rect(0, 0, W, H, PAL.red, clamp(r.flash / 0.35, 0, 1) * 0.35);
  // 카메라 플래시: 화면이 하얗게 번쩍이고, 터진 자리에 빛줄기가 남는다 (막을 수 없고 피해도 없다)
  if (r.camFlash) {
    const f = r.camFlash, k = f.t / CONFIG.flashTime;
    rect(0, 0, W, H, '#F5F5F0', 0.85 * k);
    rect(f.x - 14 * k - 1, f.y, 28 * k + 2, 1, '#FFFFFF', k); rect(f.x, f.y - 14 * k - 1, 1, 28 * k + 2, '#FFFFFF', k);
    rect(f.x - 3, f.y - 3, 6, 6, '#FFFFFF', k);
  }
}
// 새 장애물 그림 (스프라이트 없이 칸 단위로 그린다)
function decoyHash(a, b) { const v = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); }
function drawDecoyGlints() {   // 가짜 불꽃 5개: 저마다 다른 박자로 나타났다 사라지고, 사라질 때마다 자리를 옮긴다
  for (let i = 0; i < 5; i++) {
    const P = 1.9 + i * 0.43, e = time + i * 0.71, n = Math.floor(e / P), u = (e - n * P) / P, fade = Math.pow(Math.sin(u * Math.PI), 2);
    drawGlint(Math.round(16 + decoyHash(i, n) * 288), Math.round(14 + decoyHash(i + 7, n) * 80), 2 + fade * 1.5, fade * 0.9);
  }
}
// 레이저가 나오는 두 자리(왼쪽 · 오른쪽) 뒤의 반짝이는 배경 (사람이 정함 2026-12-03): 먼 도시 불빛처럼 작은 빛이 늘 반짝여
// 진짜 불꽃(상사의 눈)이 그 속에 섞여 눈에 띄지 않게 한다. 그림만 — 박자 · 위치 · 판정은 그대로
function drawGazeBackdrop() {
  [68, 252].forEach(function (cx, side) {
    rect(cx - 46, GAZE_SRC_Y - 22, 92, 44, '#1E1F22', 0.28);                  // 어두운 바탕 (빛이 잘 보이게)
    rect(cx - 38, GAZE_SRC_Y - 16, 76, 32, '#2A1E26', 0.22);
    for (let i = 0; i < 34; i++) {
      const hx = decoyHash(i + side * 50, 3), hy = decoyHash(i + side * 50 + 13, 5);
      const x = Math.round(cx - 44 + hx * 88), y = Math.round(GAZE_SRC_Y - 20 + hy * 40);
      const tw = 0.5 + 0.5 * Math.sin(time * (2.1 + (i % 7) * 0.55) + i * 1.7);
      const a = 0.25 + 0.65 * tw * tw;
      const col = i % 5 === 0 ? '#FFD0C8' : i % 3 === 0 ? '#FFB27A' : '#E8E6DF';
      rect(x, y, 1, 1, col, a);
      if (i % 6 === 0 && tw > 0.7) { rect(x - 1, y, 3, 1, col, a * 0.6); rect(x, y - 1, 1, 3, col, a * 0.6); }   // 가끔 작은 십자 빛
    }
  });
}
function drawGlint(x, y, s, a) {   // 반짝임 (네 갈래 빛줄기와 가운데 점)
  const S = Math.round(s);
  rect(x - S, y, S * 2 + 1, 1, '#FFD0C8', a); rect(x, y - S, 1, S * 2 + 1, '#FFD0C8', a);
  rect(x - 1, y - 1, 3, 3, '#FFFFFF', a); rect(x - 2, y - 2, 5, 5, '#FF5A4E', a * 0.35);
}
function bezier3(u, a, b, c, d) {   // 3차 베지어 곡선 위의 점
  const v = 1 - u, w0 = v * v * v, w1 = 3 * v * v * u, w2 = 3 * v * u * u, w3 = u * u * u;
  return [w0 * a[0] + w1 * b[0] + w2 * c[0] + w3 * d[0], w0 * a[1] + w1 * b[1] + w2 * c[1] + w3 * d[1]];
}
function drawStapler(x, y, rot, t, flip) {   // 스테이플러 (obstacles.png stapler: 입이 딱딱). 그림이 없으면 사각형으로
  if (drawSprite('obstacles', 'stapler', 'snap', t || 0, x, y, { anchor: 'c', fw: 12, fh: 12, nofb: true, rot: rot, flip: flip })) return;
  ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.rotate(rot);
  rect(-6, -1, 12, 3, '#3A3D43'); rect(-6, -3, 10, 2, '#9AA0A8'); rect(3, -3, 3, 1, '#A13D3D'); rect(-6, 2, 12, 1, '#2A2C31');
  ctx.restore();
}
function drawChair(x, y, rot, o) {   // 사무실 의자 (obstacles.png chair, 바퀴가 돈다). 그림이 없으면 사각형으로
  o = o || {};
  if (drawSprite('obstacles', 'chair', 'roll', o.t || 0, x, y - 0.5, { anchor: 'c', fw: 16, fh: 16, nofb: true, rot: rot, sx: o.sx, sy: o.sy, flip: o.flip })) return;
  ctx.save(); ctx.translate(Math.round(x), Math.round(y)); ctx.rotate(rot);
  rect(-5, -11, 3, 9, '#3A4A6A'); rect(-5, -3, 10, 3, '#3A4A6A'); rect(-4, -2, 8, 1, '#4E6290');
  rect(-1, 0, 2, 4, '#9AA0A8'); rect(-5, 4, 10, 1, '#2A2C31'); rect(-5, 5, 2, 2, '#1E1F22'); rect(3, 5, 2, 2, '#1E1F22');
  ctx.restore();
}
function drawRollingChair(p, px) {   // 튀어 내려오는 의자: 자리는 chairPos(규칙과 같다). 내려앉을 때 눌리고, 공중에서는 아치를 따라 기운다
  const r = run, s = p.side;
  const c = chairPos(p, r.time);                                           // 규칙과 같은 자리
  const x = 160 + (c.x - r.camX), y = PLAYER_Y + (c.y - r.camY);
  let rot = -s * 0.3, ground = false;
  if (c.phase === 'fall') rot = -s * (0.3 + c.e * 10);
  else if (c.phase === 'drop') rot = -s * (0.3 + c.u * 0.6);
  else if (c.phase === 'hop') { ground = c.u < 0.1 || c.u > 0.94; rot = -s * (0.3 + (c.u - 0.5) * 0.7); }
  if (QA_HOOK) QA_HOOK('chair', p, x, y, ground);
  drawChair(x, y, rot, { t: r.time - p.spawnT, flip: s > 0, sx: ground ? 1.16 : 0.95, sy: ground ? 0.82 : 1.06 });
  if (p.fallT === null && chairHitT(r, p)) edgeMark(x, y - 20, false);
  if (showMarks() && p.fallT === null && chairHitT(r, p)) {               // 나에게 닿을 의자에만 "!"
    const wx = clamp(x, VIEW.x0 + 8, VIEW.x0 + VIEW.w - 8), wy = y - 20;
    const wk = drawSprite('warning', 'default', 'blink', r.time - p.spawnT, wx, wy, { anchor: 'c', fw: 8, fh: 12, nofb: true });
    if (!wk && Math.floor(time * 8) % 2 === 0) { rect(wx - 5, wy - 7, 10, 14, PAL.red); txt('!', wx, wy, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false }); }
  }
}
function drawEnvelope(x, y) {   // 편지 봉투: 흰 봉투, 접힌 날개
  const X = Math.round(x), Y = Math.round(y);
  rect(X - 5, Y - 3, 10, 7, '#5A5F66'); rect(X - 4, Y - 2, 8, 5, '#E8E6DF');
  rect(X - 4, Y - 2, 2, 1, '#9AA0A8'); rect(X - 2, Y - 1, 2, 1, '#9AA0A8'); rect(X, Y - 1, 2, 1, '#9AA0A8'); rect(X + 2, Y - 2, 2, 1, '#9AA0A8'); rect(X - 1, Y, 2, 1, '#A13D3D');
}
function drawEnvelopes(p, px, py) {   // px, py: 정해진 자리   // 편지 3연발: 같은 쪽에서 envelopeGap 박자로 한 장씩
  const r = run, dur = Math.max(0.01, p.impactT - p.spawnT), tx = px + p.side * 8, ty = py - 16, x0 = p.side < 0 ? -16 : W + 16;
  for (let k = p.k; k < CONFIG.envelopeCount; k++) {
    const t0 = p.spawnT + k * CONFIG.envelopeGap;
    if (r.time < t0) continue;
    const u = clamp((r.time - t0) / dur, 0, 1);
    const ex = lerp(x0, tx, u), ey = ty - Math.sin(u * Math.PI) * 14 + (k % 2) * 3, et = r.time - t0;
    for (let j = 1; j <= 3; j++) rect(ex + p.side * (4 + j * 4) - 1, ey - 1 + (j % 2) * 2, 4, 1, '#E8E6DF', 0.42 - j * 0.12);   // 뒤에 남는 바람 줄
    if (QA_HOOK) QA_HOOK('envelope', p, ex, ey, k);
    if (!drawSprite('obstacles', 'envelope', 'fly', et + k * 0.13, ex, ey, { anchor: 'c', fw: 12, fh: 12, nofb: true, rot: Math.sin(et * 14 + k) * 0.22, flip: p.side > 0 }))
      drawEnvelope(ex, ey);                                                // 돌며 펄럭이고 흔들린다
  }
  if (r.time >= p.spawnT) edgeMark(lerp(x0, tx, clamp((r.time - p.spawnT) / dur, 0, 1)), ty - 28, false);
  if (r.time >= p.spawnT && showMarks()) {
    const u = clamp((r.time - p.spawnT) / dur, 0, 1), wx = clamp(lerp(x0, tx, u), VIEW.x0 + 8, VIEW.x0 + VIEW.w - 8), wy = ty - 28;
    const wk = drawSprite('warning', 'default', 'blink', r.time - p.spawnT, wx, wy, { anchor: 'c', fw: 8, fh: 12, nofb: true });
    if (!wk && Math.floor(time * 8) % 2 === 0) { rect(wx - 5, wy - 7, 10, 14, PAL.red); txt('!', wx, wy, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false }); }
    txt('×' + (CONFIG.envelopeCount - p.k), wx + 10, wy, { align: 'center', base: 'middle', size: 7, bold: true, color: '#E3B65C' });
  }
}
function drawPlane(x, y, side, t) {   // 종이비행기 (obstacles.png plane: 날개가 파닥, 코가 날아가는 쪽). 그림이 없으면 사각형으로
  if (drawSprite('obstacles', 'plane', 'flap', t || 0, x, y, { anchor: 'c', fw: 10, fh: 10, nofb: true, flip: side > 0 })) return;
  const f = -side, X = Math.round(x), Y = Math.round(y);
  rect(X - 4, Y, 9, 1, '#E8E6DF'); rect(f > 0 ? X - 3 : X - 2, Y - 1, 6, 1, '#E8E6DF'); rect(f > 0 ? X - 4 : X + 1, Y - 2, 4, 1, '#C9CCD1');
  rect(f > 0 ? X - 2 : X - 1, Y + 1, 4, 1, '#9AA0A8');
}
function drawAirplanes(p, px, py) {   // px, py: 정해진 자리   // 종이비행기 편대: 비행기마다 airplaneGap만큼 늦게 같은 쪽에서
  const r = run, dur = Math.max(0.01, p.impactT - p.spawnT), tx = px + p.side * 8, ty = py - 16, x0 = p.side < 0 ? -16 : W + 16;
  for (let k = p.k; k < CONFIG.airplaneCount; k++) {
    const t0 = p.spawnT + k * CONFIG.airplaneGap;
    if (r.time < t0) continue;
    const u = clamp((r.time - t0) / dur, 0, 1);
    const qx = lerp(x0, tx, u), qy = ty - 6 + (k % 2) * 3 - Math.sin(u * Math.PI) * 10;
    if (QA_HOOK) QA_HOOK('plane', p, qx, qy, k);
    drawPlane(qx, qy, p.side, r.time - t0 + k * 0.07);
  }
  if (r.time >= p.spawnT) edgeMark(lerp(x0, tx, clamp((r.time - p.spawnT) / dur, 0, 1)), ty - 26, false);
  if (r.time >= p.spawnT && showMarks()) {
    const u = clamp((r.time - p.spawnT) / dur, 0, 1), wx = clamp(lerp(x0, tx, u), VIEW.x0 + 8, VIEW.x0 + VIEW.w - 8), wy = ty - 26;
    const wk = drawSprite('warning', 'default', 'blink', r.time - p.spawnT, wx, wy, { anchor: 'c', fw: 8, fh: 12, nofb: true });
    if (!wk && Math.floor(time * 8) % 2 === 0) { rect(wx - 5, wy - 7, 10, 14, PAL.red); txt('!', wx, wy, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false }); }
    txt('꾹!', wx, wy - 12, { align: 'center', base: 'middle', size: 7, bold: true, color: '#E3B65C' });
  }
}
function edgeMark(x, y, coffee) {   // 세로 화면 · 10층 위: 아직 보이는 판 밖에 있는 위협은 들어올 쪽 끝에 "!" (커피는 "×")
  if (!cropOn || showMarks()) return;   // (10층까지는 원래 경고가 이미 판 끝에 붙어 따라온다)
  const L = VIEW.x0, R = VIEW.x0 + VIEW.w;
  if (x >= L + 2 && x <= R - 2) return;
  const wx = clamp(x, L + 7, R - 7), wy = clamp(y, 30, H - 12);
  if (Math.floor(time * 8) % 2 === 0) return;
  if (coffee) { txtO('×', wx, wy, { align: 'center', base: 'middle', size: 13, bold: true, color: '#FF5A4E' }); return; }
  rect(wx - 5, wy - 7, 10, 14, PAL.red); txt('!', wx, wy, { align: 'center', base: 'middle', size: 10, bold: true, shadow: false });
}
function plate(x, y, w, h) {   // 05-3 컨셉의 이중 테두리 명판
  rect(x, y, w, h, PAL.bg, 0.92); frameRect(x, y, w, h, '#9AA0A8'); frameRect(x + 2, y + 2, w - 4, h - 4, '#5A5F66');
}
function drawKeyCap(x, y, idx, iconName) {
  const action = ['stepL', 'stepR', 'parryL', 'parryR'][idx], code = KEYS[action], key = keyName(code), changed = code !== KEY_DEFAULTS[action];
  const lit = time < padUntil[idx] || (idx >= 2 && !demo && screen === 'play' && run && run.held[idx - 2]);   // 누르고 있는 막기 키도 켠다
  rect(x - 1, y - 1, 20, 20, '#121317', 0.92);                          // 컨셉 키 아이콘: 짙은 바깥 테두리
  rect(x, y, 18, 18, lit ? PAL.green : '#2B2E35');
  frameRect(x + 1, y + 1, 16, 16, lit ? PAL.text : '#C9CCD1');          // 밝은 안쪽 테두리
  if (idx >= 2) {   // 막기 키: 바깥쪽에 막는 방향 화살표 (왼쪽 막기 ◀, 오른쪽 막기 ▶)
    const L = idx === 2, tx = L ? x - 6 : x + 18, ac = lit ? PAL.green : '#E3B65C';
    rect(tx, y + 4, 6, 11, '#121317', 0.92);
    for (let k = 0; k < 4; k++) rect(L ? x - 5 + k : x + 22 - k, y + 9.5 - k, 1, 1 + 2 * k, ac);
  }
  if (changed) {   // 바꾼 키: 버튼 가운데에 새 키 이름을 크게, 아래 딱지에는 하는 일 (그림에는 처음 키가 그려져 있어 쓰지 않는다)
    const o = { align: 'center', base: 'middle', bold: true, color: lit ? PAL.bg : PAL.text, shadow: false, fit: 13 };
    const w = key.split(' ');
    if (w.length > 1) { txt(w[0], x + 9, y + 5, Object.assign(o, { size: 5 })); txt(w[1], x + 9, y + 10, o); }   // L Shift 등은 두 줄
    else txt(key, x + 9, y + 8, Object.assign(o, { size: key.length > 2 ? 6 : 9 }));
    rect(x, y + 13, 18, 7, '#121317'); rect(x + 1, y + 14, 16, 5, '#C24A64');
    if (idx < 2) for (let k = 0; k < 3; k++) rect(x + (idx ? 10 - k : 7 + k), y + 16 - k, 1, 1 + 2 * k, '#FFFFFF');   // 오르기: 화살촉
    else txt('막기', x + 9, y + 17, { align: 'center', base: 'middle', size: 5, bold: true, color: '#FFFFFF', shadow: false, fit: 15 });
    return;
  }
  const ok = drawSprite('hud_icons', 'default', iconName, time, x + 3, y + 3, { anchor: 'tl', dw: 12, dh: 12, nofb: true });
  if (!ok) txt(key, x + 9, y + 9, { align: 'center', base: 'middle', size: 9, bold: true, color: lit ? PAL.bg : PAL.text, shadow: false });
  rect(x + 12, y + 12, 9, 8, '#121317'); rect(x + 13, y + 13, 7, 6, '#C24A64');   // 오른쪽 아래 빨간 딱지: 키 이름
  txt(key, x + 16.5, y + 16, { align: 'center', base: 'middle', size: 5, bold: true, color: '#FFFFFF', shadow: false });
}
function drawIdleBubble(r) {   // "일 안 하세요?": 가만히 선 지 idleWarn초부터 머리 위 말풍선, 하트를 잃기까지 남은 시간 막대
  if (!r.idleT || r.idleT < CONFIG.idleWarn || r.ended || (r.mode !== 'normal' && r.mode !== 'endless')) return;
  const k = clamp((r.idleT - CONFIG.idleWarn) / (CONFIG.idleLimit - CONFIG.idleWarn), 0, 1);
  const s = T('일 안 하세요?');
  ctx.font = 'bold 7px ' + fontFamily();
  const w = Math.min(120, VIEW.w - 8, Math.ceil(ctx.measureText(s).width) + 10), x = clamp(playerScreenX() + 4, VIEW.x0 + 4, VIEW.x0 + VIEW.w - w - 4), y = PLAYER_Y - 49;
  const shake = k > 0.6 && Math.floor(time * 20) % 2 ? 1 : 0;
  rect(x + shake, y, w, 15, '#F4F1E8'); frameRect(x + shake, y, w, 15, '#1E1F22');
  rect(playerScreenX() + 2, y + 15, 3, 2, '#F4F1E8'); rect(playerScreenX() + 1, y + 17, 2, 2, '#F4F1E8'); rect(playerScreenX(), y + 19, 1, 1, '#F4F1E8');   // 말꼬리 (머리 쪽으로)
  txt(s, x + shake + w / 2, y + 7.5, { align: 'center', base: 'middle', size: 7, bold: true, color: '#A13D3D', shadow: false, maxW: w - 6 });
  rect(x + 2, y + 12, (w - 4) * (1 - k), 1.5, k > 0.6 ? '#FF6A5E' : '#E3B65C');   // 남은 시간
}
function drawHud() {
  const r = run;
  if (r.intern) { drawInternHud(); return; }
  if (cropOn) {   // 세로 화면: 명판은 보이는 판의 왼쪽 · 오른쪽 끝에 작게, 콤보는 그 아래 가운데. 조작 키 그림은 터치 버튼이 대신한다
    const s = Math.min(1, VIEW.w / 200), L = VIEW.x0, R = VIEW.x0 + VIEW.w;
    const pass = function (tx, ty, x0, x1) {
      ctx.save(); ctx.translate(tx, ty + VIEW.hudY); ctx.scale(s, s);
      ctx.beginPath(); ctx.rect(x0, 0, x1 - x0, 48); ctx.clip();
      drawHudBody(r, true); ctx.restore();
    };
    pass(L, 0, 0, 96); pass(R - W * s, 0, W - 96, W); pass((L + R) / 2 - 160 * s, 38 * s, 96, W - 96);
  } else drawHudBody(r, false);
  drawIdleBubble(r);
}
function drawHudBody(r, crop) {
  // 1 층수·직급 명판
  plate(6, 5, 86, 19);
  drawBadgeIcon(10, 9, 12);
  if (r.mode === 'practice') {                 // 연습: 층 대신 모드 이름, 일수·하트 대신 막은 수와 맞은 수
    txt('연습 모드', 56, 14.5, { align: 'center', base: 'middle', size: 9, bold: true });
    plate(W - 92, 5, 86, 19);
    txt(T('막음 ') + r.parries + T(' · 맞음 ') + r.hits, W - 49, 14.5, { align: 'center', base: 'middle', size: 8, bold: true });
    txt('ESC → 메인으로', W - 49, 31, { align: 'center', base: 'middle', size: 6, color: '#9AA0A8' });
  } else {
    txt((r.mode === 'endless' ? '∞ ' : '') + r.floor + 'F · ' + RN(r.rankIdx), 56, 14.5, { align: 'center', base: 'middle', size: r.mode === 'endless' ? 8 : 9, bold: true });
    // 2 남은 일수 명판 + 하트
    const dayInt = Math.ceil(r.days);
    const low = r.days <= 7;
    plate(W - 92, 5, 86, 19);
    const ok = drawSprite('hud_icons', 'default', 'calendar', 0, W - 88, 9, { anchor: 'tl', dw: 12, dh: 12, nofb: true });
    if (!ok) rect(W - 88, 9, 12, 12, PAL.gray);
    txt('D-' + dayInt, W - 44, 14.5, { align: 'center', base: 'middle', size: 10, bold: true, color: low ? PAL.red : PAL.text });
    rect(W - 89, 21, 80 * clamp(r.days / CONFIG.maxDays, 0, 1), 1, low ? PAL.red : PAL.green);   // 일수 게이지
    for (let i = 0; i < CONFIG.maxHearts; i++) drawHeart(W - 8 - (CONFIG.maxHearts - i) * 13, 27, i < r.hearts);
  }
  // 콤보 (가운데 위, 금색)
  if (r.combo > 0) {
    // COMBO = 연속으로 막은 횟수, 그 아래 점수 배수 (3연속마다 ×1, 최대 ×10)
    txt(r.combo + ' COMBO', 160, 8, { align: 'center', size: 10, bold: true, color: '#E3B65C' });
    txtO(T('점수 ×') + r.mult, 160, 21, { align: 'center', size: 6, bold: true, color: r.mult >= CONFIG.maxMult ? '#FF8A7A' : '#E8E6DF' });
  }
  if (crop) return;
  // 4 조작 키 (아래 가운데)
  drawKeyCap(114, 158, 0, 'arrow_left');
  drawKeyCap(136, 158, 1, 'arrow_right');
  drawKeyCap(166, 158, 2, 'shield_q');
  drawKeyCap(188, 158, 3, 'shield_e');
}
function drawPlay() {
  const r = run;
  if (r.intern && screen === 'play') { ctx.save(); drawPlayInner(); ctx.restore(); drawInternOverlay(); return; }
  drawPlayInner();
}
function drawPlayInner() {
  const r = run;
  let ox = 0, oy = 0;
  if (r.shake > 0) { ox = Math.round((Math.random() * 2 - 1) * 2); oy = Math.round((Math.random() * 2 - 1) * 2); }
  ctx.save(); ctx.translate(ox, oy);
  drawPlayWorld();
  ctx.restore();
  drawHud();
}

/* ---------------------------------------------------------------------
 * 05-4 일시정지 / 설정
 * ------------------------------------------------------------------- */
function drawPause() {
  drawPlay();
  rect(0, 0, W, H, PAL.bg, 0.65);                       // 5 반투명 오버레이
  const ph = run.intern ? 118 : 100;   // 인턴십은 '과제 건너뛰기'가 하나 더
  rect(80, 38, 160, ph, PAL.bg, 0.95); frameRect(80, 38, 160, ph, PAL.gray);
  txt('일시정지', 160, 48, { align: 'center', size: 12, bold: true });   // 1 제목
  drawButtons();
}
function drawSettings() {
  rect(0, 0, W, H, PAL.bg, 0.6);
  rect(50, 14, 220, 152, PAL.bg, 0.97); frameRect(50, 14, 220, 152, PAL.gray);
  txt('설정', 160, 19, { align: 'center', size: 10, bold: true });
  txt('사운드', 62, 37, { size: 8 });
  txt('볼륨', 62, 55, { size: 8 });
  txt(Math.round(Snd.vol * 100) + '%', 214, 55, { align: 'center', size: 8 });
  txt('화면', 62, 73, { size: 8 });
  txt(T('배율 ×') + scale + T(' (창 크기에 맞춰 자동)'), 62, 86, { size: 7, color: PAL.green, maxW: 204 });
  txt('조작법', 62, 99, { size: 8 });
  txt('장애물', 62, 117, { size: 8 });
  txt(TOUCH ? '◀ ▶ 이동 · 막기 버튼 패링(꾹 누르기 가능) · Ⅱ 일시정지' : KT('{L} {R} 이동 · {PL} {PR} 패링 · {P} 일시정지'), 62, 132, { size: 6, color: PAL.gray, maxW: 204 });
  drawButtons();
}

function drawKeys() {   // 키 변경 창
  rect(0, 0, W, H, PAL.bg, 0.6);
  rect(50, 14, 220, 152, PAL.bg, 0.97); frameRect(50, 14, 220, 152, PAL.gray);
  txt('키 변경', 160, 19, { align: 'center', size: 10, bold: true });
  KEY_ACTIONS.forEach(function (a, i) { txt(a[1], 62, 39 + i * 17, { size: 8, color: keyWait === a[0] ? PAL.green : PAL.text, maxW: 94 }); });
  txt(keyNote || (keyWait ? '새 키를 누르세요 · ESC 취소' : '바꿀 동작을 고르고 새 키를 누르세요'), 160, 124, { align: 'center', size: 6, color: keyNote ? '#FF8A7A' : PAL.green, maxW: 204 });
  txt('같은 키를 고르면 서로 바뀌어요 · ESC는 늘 일시정지', 160, 133, { align: 'center', size: 6, color: '#9AA0A8', maxW: 204 });
  drawButtons();
}
function drawHelp() {
  rect(0, 0, W, H, PAL.bg, 0.7);
  rect(50, 16, 220, 150, PAL.bg, 0.97); frameRect(50, 16, 220, 150, PAL.gray);
  txt('조작법', 160, 21, { align: 'center', size: 10, bold: true });
  const rows = TOUCH ? [
    ['◀ ▶', '다음 계단 방향으로 한 칸 오르기 (아래 바깥 버튼)'],
    ['막기', '왼쪽 패링 (왼쪽 위 버튼, 꾹 누르면 계속)'],
    ['막기', '오른쪽 패링 (오른쪽 위 버튼)'],
    ['Ⅱ', '일시정지 (왼쪽 위)'],
    ['탭', '메뉴 결정 · 컷신 건너뛰기'],
  ] : [
    [KT('{L} {R}'), '다음 계단 방향으로 한 칸 오르기'],
    [KT('{PL}'), '왼쪽 패링'],
    [KT('{PR}'), '오른쪽 패링'],
    [KT('{P}'), '게임 멈추기'],
    ['Enter', '메뉴 결정 (방향키 선택·클릭)'],
  ];
  rows.forEach(function (row, i) {
    const y = 34 + i * 13;
    rect(60, y, 36, 13, PAL.gray); frameRect(60, y, 36, 13, PAL.text);
    txt(row[0], 78, y + 7, { align: 'center', base: 'middle', size: 7, bold: true, fit: 33 });
    txt(row[1], 104, y + 7, { base: 'middle', size: 7, maxW: 162 });
  });
  txt('"!" 1초 뒤 도착 · 도착 직전 0.2초 안에 맞는 쪽 키 (소리의 박)', 160, 100, { align: 'center', size: 6, color: PAL.green, maxW: 214 });
  txt('11층~ 경쟁 사원 · 커피(× 표시: 막으면 하트 -1) · 15층~ 스테이플러(반대쪽)', 160, 106, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('20층~ 종이비행기(키 꾹) · 에스컬레이터 · 21층~ 모니터 · 금 간 계단', 160, 112, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('25층~ 편지 3장(박자) · 30층~ 젖은 계단 · 튀어 내려오는 의자(내 칸이면 막기)', 160, 118, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('31층~ 전화기 · 35층~ 거꾸로 칸(반대 키) · 41층~ 서류 · 사라지는 칸', 160, 124, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('61층~ 상사의 눈 · 포스트잇(색=횟수) · 카메라 플래시(무해)', 160, 130, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('71층~ 서류가방(터질 때 막기)', 160, 136, { align: 'center', size: 6, color: '#D9DCE0', maxW: 214 });
  txt('틀린 방향·놓친 공격은 하트 -1, 새 층마다 하트 +1', 160, 142, { align: 'center', size: 6, color: PAL.text, maxW: 214 });
  drawButtons();
}

/* ---------------------------------------------------------------------
 * 장애물 보기: 장애물마다 짧은 장면을 실제 규칙(updatePlay)으로 돌리고, 자동으로 맞는 키를 맞는 순간에 눌러 보여 준다.
 * 설정 화면의 "장애물 · 보기"와 조작법 화면의 "장애물 보기"에서 연다 (설정은 타이틀·로비·일시정지·결과에서). 기록·점수에는 남지 않는다.
 * 장면은 따로 만든 판(demo.run, demo.st)에서 돌고, 돌리거나 그릴 때만 run/st/screen을 잠깐 바꿔 끼운다.
 * 칸 번호: 계단 장애물은 칸 번호로 정해진다 (171 금 감, 189 젖음, 205 에스컬레이터, 262 사라짐. 156~161, 372, 402~407 근처는 안전)
 * ------------------------------------------------------------------- */
const DEMO_SEED = 7;
const DEMOS = [
  { id: 'climb', name: '계단 오르기', how: '다음 계단이 놓인 쪽 키 ({L} {R}). 틀리면 하트 -1, 오르고 막을수록 남은 일수가 늘어요', at: 0, climb: [0.5, 0.85, 1.2, 1.55, 1.9, 2.25, 2.6], dur: 3.4 },
  { id: 'clipboard', name: '결재판', how: '"딱… 딱!"의 두 번째 딱에 날아오는 쪽 키 ({PL} 왼쪽 · {PR} 오른쪽)', at: 156, threat: 'clipboard' },
  { id: 'rival', name: '경쟁 사원', how: '층 바닥을 걸어와 계단을 쫓아와요. 덤비는 순간 내가 올라온 쪽(뒤쪽) 키', at: 156, threat: 'rival', climb: [0.9, 1.25, 1.6, 1.95] },
  { id: 'coffee', name: '커피', how: '× 표시는 막지 마세요! 막으면 하트 -1, 그냥 두면 지나갑니다', at: 156, threat: 'coffee' },
  { id: 'monitor', name: '모니터', how: '형광등이 깜박이면 위에서 떨어져요. 유리 깨지는 소리 1초 뒤에 막기', at: 156, threat: 'monitor' },
  { id: 'phone', name: '전화기', how: '아래에서 솟아올라요. 두 번째 벨이 울리는 순간에 막기', at: 156, threat: 'phone' },
  { id: 'paper', name: '서류', how: '던진 쪽 반대편에서 맞아요. "!"가 뜬 쪽(맞는 쪽) 키로', at: 156, threat: 'paper' },
  { id: 'sticky', name: '포스트잇', how: '막아도 튕겨 돌아와요. 색 = 남은 횟수 (분홍5 파랑4 초록3 노랑2 흰색1)', at: 156, threat: 'sticky', hp: 3 },
  { id: 'suitcase', name: '서류가방', how: '"똑, 똑, 펑!" 터지는 순간에 막기', at: 156, threat: 'suitcase' },
  { id: 'stapler', name: '스테이플러', how: '막으면 뒤로 튕겼다가 머리 위로 휘어 반대쪽에서 돌아와요. 반대쪽 키로 한 번 더 (↺)', at: 156, threat: 'stapler' },
  { id: 'airplane', name: '종이비행기 편대', how: '날아오는 쪽 막기 키를 꾹 누르고 있기. 마지막 비행기까지 떼지 마세요', at: 156, threat: 'airplane' },
  { id: 'envelope', name: '편지 3연발', how: '같은 쪽에서 박자에 맞춰 세 장이 와요. 한 장씩 "착, 착, 착" 세 번 막기', at: 156, threat: 'envelope' },
  { id: 'chair', name: '튀어 내려오는 의자', how: '계단을 두 칸씩 튀며 내려와요. 내 칸에 내려앉을 때 맞으니 가만히 서서 오는 쪽 키로 막기', at: 186, threat: 'chair' },
  { id: 'chairdodge', name: '의자 피하기', how: '의자가 내려앉는 칸에 없으면 맞지 않아요. 한 칸 올라 피하기', at: 186, threat: 'chair', climb: [1.0] },
  { id: 'reverse', name: '거꾸로 칸', how: '보라색 칸에서는 반대쪽 화살표를 눌러야 올라가요 ("반대로!")', at: 236, climb: [0.5, 0.85, 1.2, 1.55], dur: 2.4 },
  { id: 'cracked', name: '금 간 계단', how: '서 있으면 흔들리다 1.5초면 무너져요. 멈추지 말고 다음 칸으로', at: 170, climb: [0.5, 1.5, 1.85, 2.2], dur: 3.2 },
  { id: 'escalator', name: '내려가는 에스컬레이터', how: '쇠빛 칸에 가만히 서 있으면 아래로 밀려요. 쉬지 말고 지나가기', at: 205, climb: [1.6, 1.95, 2.3, 2.65], dur: 3.4 },
  { id: 'shock', name: '젖은 계단', how: '불꽃이 튀면 멈추고, 전기가 흐르고 난 뒤에 건너기 (3초마다 감전)', at: 188, wait: 'wet' },
  { id: 'vanish', name: '사라지는 칸', how: '하늘색 선 칸은 5초 있다가 1초 없어져요. 깜박이면 기다렸다가 다시 생기면 건너기', at: 261, wait: 'vanish', vanishPhase: 3.8 },
  { id: 'rivalwait', name: '경쟁 사원과 사라지는 칸', how: '경쟁 사원도 사라지는 칸·전기가 흐르는 칸 앞에서는 멈춰 기다려요', at: 356, threat: 'rival', vanishPhase: 3.6 },
  { id: 'rivalcrack', name: '경쟁 사원과 금 간 칸', how: '경쟁 사원은 금 간 칸에 0.8초만 서 있어도 떨어지고, 젖은 칸에서 전기가 흐르면 감전돼요', at: 212, threat: 'rival' },
  { id: 'rivalgaze', name: '경쟁 사원과 상사의 눈', how: '레이저가 지나갈 때 움직인 경쟁 사원은 들켜서 실격! 나는 레이저가 지나갈 때까지 가만히', at: 402, threat: 'rival', wait: 'gaze', gazeT0: -4.15, dur: 3.4 },
  { id: 'gaze', name: '상사의 눈', how: '먼 곳에서 불꽃이 깜박이고 5초 뒤 거대한 레이저가 순식간에(0.6초) 화면을 쓸어내려요. 레이저가 내 위를 지날 때는 오르지 않기', at: 402, wait: 'gaze', gazeT0: -3.6 },
  { id: 'flash', name: '카메라 플래시', how: '막을 수 없지만 피해도 없어요. 눈이 부셔도 계속 오르세요', at: 372, flash: 0.8, climb: [1.5, 1.85, 2.2], dur: 3.2 },
];
const DEMO_KEY_X = [114, 136, 166, 188];

function openDemo(id) {
  const i = DEMOS.findIndex(function (d) { return d.id === id; });
  demo = { idx: 0, run: null, st: null };
  demoGo(i < 0 ? 0 : i);
  focus = 1;   // Enter = 다음
}
function closeDemo() { demo = null; focus = 0; }
// 장면 하나를 돌리는 동안만 run/st/screen을 장면 것으로 바꿔 끼운다 (진행 중인 판은 그대로 남는다)
function withDemo(fn) {
  const sr = run, sst = st, ss = screen;
  run = demo.run; st = demo.st; screen = 'play';
  try { fn(); } finally { demo.st = st; run = sr; st = sst; screen = ss; }
}
function demoGo(i) { withDemo(function () { demoStart(i); }); }
function demoStart(i) {
  const d = demo;
  d.idx = (i + DEMOS.length) % DEMOS.length;
  const sc = DEMOS[d.idx];
  const r = makeRun(DEMO_SEED, 'normal');
  r.fullTiles = true;   // 장면이 고른 칸(금 간 · 젖은 · 사라지는 · 거꾸로 …)이 그대로 있게
  run = d.run = r;
  r.steps = sc.at; r.floor = floorOfSteps(sc.at); r.facing = dirAt(r.steps);
  r.rankIdx = Math.min(CONFIG.rankNames.length - 1, CONFIG.promoteFloors.filter(function (f) { return r.floor >= f; }).length);
  r.pvx = r.camX = stairX(r.steps); r.pvy = r.camY = stairY(r.steps);
  r.nextAttack = sc.threat ? 0.6 : 1e9; r.forceType = sc.threat || null; r.noIdle = true;   // 장애물 보기는 "일 안 하세요?" 없음
  r.nextFlash = sc.flash || 1e9;
  r.vanishPhase = sc.vanishPhase || 0;
  if (sc.gazeT0 !== undefined) r.gazeT0 = sc.gazeT0;
  Object.assign(d, { ci: 0, doneAt: sc.dur || null, spawned: false, crossed: null, sawLive: false, waiting: false, nowKey: 0, nowUntil: 0, nowText: '지금!', holdUntil: 0 });
}
function demoPress(d, k, text) { d.nowKey = k; d.nowUntil = time + 0.35; d.nowText = text || '지금!'; }
function demoUpdate(dt) {
  withDemo(function () {
    const d = demo, sc = DEMOS[d.idx], r = run;
    if (r.ended) { demoStart(d.idx); return; }                       // 혹시 끝나면 처음부터
    // 정해진 때에 오르기
    while (sc.climb && d.ci < sc.climb.length && r.time >= sc.climb[d.ci]) { const rev = isReverse(r.steps), dir = needDir(r.steps); keyStep(dir); demoPress(d, dir < 0 ? 0 : 1, rev ? '반대로!' : undefined); d.ci++; }
    // 기다렸다 건너기: 젖은 계단(전기), 사라지는 칸(없어짐), 상사의 눈(훑기)이 지나가면 건넌다
    if (sc.wait) {
      const sh = shockState(r.time), vs = vanishState(r), gz = gazeState(r);
      const danger = sc.wait === 'wet' ? sh.live : sc.wait === 'vanish' ? vs.gone : !!(gz && gz.sweep);
      const soon = sc.wait === 'wet' ? sh.warn : sc.wait === 'vanish' ? vs.warn : !!(gz && gz.warn);
      if (d.crossed === null) {
        if (danger) d.sawLive = true;
        d.waiting = danger || soon;
        if (d.sawLive && !danger) { const rev = isReverse(r.steps), dir = needDir(r.steps); keyStep(dir); demoPress(d, dir < 0 ? 0 : 1, rev ? '반대로!' : undefined); d.crossed = r.time; d.waiting = false; }
      } else {
        const k = d.crossed;
        if (d.ci < 2 && r.time >= k + 0.35 * (d.ci + 1)) { const rev = isReverse(r.steps), dir = needDir(r.steps); keyStep(dir); demoPress(d, dir < 0 ? 0 : 1, rev ? '반대로!' : undefined); d.ci++; }
        if (d.doneAt === null) d.doneAt = k + 1.8;
      }
    }
    // 막기: 막을 쪽이 정해진 위협은 도착 botParryLead 전에 (커피는 누르지 않는다). 종이비행기는 꾹 누르고 있기
    r.held = [false, false];
    r.projs.forEach(function (p) {
      if (p.type !== 'airplane' || p.done || r.time < p.impactT - CONFIG.botParryLead) return;
      const s = p.side < 0 ? 0 : 1; r.held[s] = true; padUntil[s + 2] = time + 0.05; demoPress(d, s + 2, '꾹!');
    });
    r.projs.forEach(function (p) {
      if (p.done || p.type === 'airplane') return;
      const ch = p.type === 'chair' ? chairHitT(r, p) : null; if (p.type === 'chair' && !ch) return;
      const tti = (ch ? ch.t : p.type === 'envelope' ? p.impactT + p.k * CONFIG.envelopeGap : p.impactT) - r.time, s = p.side < 0 ? 0 : 1;
      if (p.type === 'coffee') { if (tti > 0 && tti <= 0.35) d.holdUntil = time + 0.45; return; }
      if (p.locked !== false && tti > 0 && tti <= CONFIG.botParryLead && r.time >= r.parryCd[s]) { keyParry(p.side); demoPress(d, s + 2); }
    });
    updatePlay(dt);
    if (r.forceType && r.projs.length) {                              // 한 번만 내보낸다
      r.forceType = null; r.nextAttack = 1e9; d.spawned = true;
      if (sc.hp) r.projs[0].hp = sc.hp;
    }
    if (sc.flash && r.camFlash) r.nextFlash = 1e9;
    d.rivalWait = r.projs.some(function (p) { return p.type === 'rival' && p.waiting; });   // 경쟁 사원이 계단 장애물 앞에서 기다리는 중
    if (sc.threat && d.spawned && !r.projs.length && d.doneAt === null) d.doneAt = r.time + 1.0;
    r.hearts = CONFIG.maxHearts; r.days = CONFIG.maxDays;            // 장면은 끝나지 않는다
    if (d.doneAt !== null && r.time >= d.doneAt) demoStart(d.idx + 1);
  });
}
/* ---------------------------------------------------------------------
 * 인턴십 (2026-12-15, 연습 모드 대신): 장애물 · 계단 장애물마다 짧은 과제를 실제 규칙으로 직접 해 본다.
 * 과제마다 상사 · 인사팀의 비꼬는 소개 → 직접 하기 → 맞거나 떨어지면 한마디와 팁을 듣고 그 과제를 다시. 하트 · 남은 일수 · 게임 오버는 없다.
 * 장면은 장애물 보기와 같은 판(DEMO_SEED, 장애물 칸 그대로)의 같은 칸에서 시작한다. 이어 할 과제는 localStorage(stairs_intern)에 남는다.
 * ------------------------------------------------------------------- */
const INTERN_AT = 10;   // 평평한 바닥의 시작 칸 (왼쪽에도 바닥이 보이게)
const INTERN = [
  { id: 'climb', goal: 6, name: '걷기', how: '{R} 키로 앞으로, {L} 키로 뒤로. 오늘은 바닥에서만 움직여요', intro: '여긴 복도라 계단이 없어요. 계단은 정규직 되면 실컷 오르세요. 오늘은 앞으로 걷기부터요' },
  { id: 'clipboard', threat: 'clipboard', intro: '결재판이 날아와요. 막으세요. 맞으면 결재 대신 병원비가 나와요' },
  { id: 'rival', threat: 'rival', how: '바닥을 걸어와 옆에서 덤벼요. 덤비는 쪽 키로 막기', intro: '옆 팀 인턴이에요. 당신 자리 노리는 중이고요. 등 뒤는 알아서 지키세요, 다들 그렇게 살아요' },
  { id: 'coffee', threat: 'coffee', intro: '부장님 커피예요. 막지 마세요. 그걸 쳐내는 인턴은 아마 당신이 처음일 거예요' },
  { id: 'monitor', threat: 'monitor', intro: '형광등이 깜박이면 위를 보세요. 모니터가 떨어지는 건 시설팀 탓이지만, 맞는 건 당신 탓이에요' },
  { id: 'phone', threat: 'phone', intro: '전화는 두 번째 벨에 받으세요. 첫 벨에 받으면 할 일 없는 사람처럼 보여요' },
  { id: 'paper', threat: 'paper', intro: '서류는 머리 위로 넘어가서 반대쪽을 쳐요. 던진 사람 말고 맞을 쪽을 보세요. 책임 소재처럼요' },
  { id: 'sticky', threat: 'sticky', hp: 3, intro: '포스트잇은 한 번 막아서는 안 끝나요. 우리 회사 업무처럼요. 색깔이 남은 횟수예요' },
  { id: 'suitcase', threat: 'suitcase', intro: '서류가방은 "펑" 할 때 막으세요. 일찍 막으면 오버, 늦게 막으면 무능이에요' },
  { id: 'stapler', threat: 'stapler', intro: '스테이플러는 돌아와요. 한 번 막고 끝났다고 웃지 마세요. 반려된 보고서처럼 꼭 돌아와요' },
  { id: 'airplane', threat: 'airplane', intro: '종이비행기는 꾹 누르고 계세요. 끝까지요. 야근처럼 중간에 손 떼면 다 날아가요' },
  { id: 'envelope', threat: 'envelope', intro: '편지는 세 통이에요. 한 통 막았다고 퇴근 준비하지 마세요' },
  { id: 'chair', threat: 'chair', how: '바닥을 두 칸씩 튀며 굴러와요. 내 칸에 내려앉을 때 막거나, 한 칸 비켜서 피하기', intro: '의자가 튀어 와요. 내 칸에 올 때 막거나 비켜서 피하세요. 의자 싸움은 원래 이래요' },
  { id: 'reverse', goal: 4, tiles: { reverse: [11, 12] }, how: '보라색 칸에서는 반대쪽 키를 눌러야 앞으로 가요 ("반대로!")', intro: '보라색 칸에선 반대로 누르세요. 회사에선 시킨 반대로 해야 할 때도 있어요. 오늘만요' },
  { id: 'cracked', goal: 5, tiles: { cracked: [11, 12, 13] }, intro: '금 간 바닥에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요' },
  { id: 'escalator', goal: 5, tiles: { escalator: [11, 12, 13] }, how: '쇠빛 칸에 가만히 서 있으면 뒤로 밀려요. 쉬지 말고 지나가기', intro: '에스컬레이터예요. 복도엔 계단이 없어서 바닥에 눕혀 놨어요. 가만히 있으면 밀려나요. 커리어도 똑같아요' },
  { id: 'shock', goal: 3, tiles: { wet: [11] }, t0: 1.9, intro: '젖은 계단엔 전기가 흘러요. 불꽃이 튀면 기다리세요. 인턴은 산재 처리도 안 돼요' },
  { id: 'vanish', goal: 3, tiles: { vanish: [11] }, vanishPhase: 5.3, intro: '하늘색 칸은 5초 있다가 1초 사라져요. 깜박이면 기다리세요. 당신 계약처럼요' },
  { id: 'gaze', goal: 2, gazeT0: -3.6, intro: '상사의 눈이에요. 레이저가 지나갈 땐 가만히 있으세요. 움직이면 찍혀요. 원래 그래요' },
  { id: 'flash', goal: 4, flash: 0.8, intro: '카메라 플래시는 아무 해도 없어요. 사내 홍보용이에요. 인턴은 사진에 안 나오니까 그냥 오르세요' },
];
const INTERN_NEED = 3;   // 막기 과제: 완벽 막기 3번 (커피는 막지 않고 3잔 보내기)
// 과제마다 고유한 한마디: 통과(pass), 실패(fail, 번갈아), 완벽이 아닌 막기(np)
const INTERN_LINES = {
 "climb": {
  "pass": "걸을 줄은 아시네요. 이력서에 적어도 되겠어요",
  "fail": [
   "앞으로 가랬지 춤추랬나요",
   "걷기에서 막히는 인턴은 처음 봐요"
  ]
 },
 "clipboard": {
  "pass": "결재 세 번 받아냈네요. 우리 팀장님보다 빠르네요",
  "fail": [
   "결재판이 얼굴로 결재했네요",
   "두 번째 \"딱\"이라니까요. 숫자 세는 건 면접에서 봤는데"
  ],
  "np": "막긴 했는데 결재는 반려예요"
 },
 "rival": {
  "pass": "옆 팀 인턴이 울면서 갔어요. 잘했어요, 아마도",
  "fail": [
   "벌써 자리 뺏겼네요. 빠르다",
   "등 뒤를 보라니까요. 눈치 빠른 사람이 살아남아요"
  ],
  "np": "막긴 했는데 그 인턴 아직 웃고 있어요"
 },
 "coffee": {
  "pass": "커피 세 잔이 무사히 부장님께 갔어요. 승진 확률 0.1% 올랐어요",
  "fail": [
   "부장님 커피를 쳤어요. 이력서 다시 쓰세요",
   "막지 말라는 말이 그렇게 어려워요?"
  ]
 },
 "monitor": {
  "pass": "모니터 살렸네요. 당신보다 비싼 건데",
  "fail": [
   "모니터가 당신보다 튼튼하네요",
   "형광등 깜박일 때 뭐 하셨어요? 멍때리기?"
  ],
  "np": "막긴 했는데 액정은 이미 금 갔어요"
 },
 "phone": {
  "pass": "두 번째 벨, 완벽해요. 전화 공포증은 없나 봐요",
  "fail": [
   "전화를 얼굴로 받으셨어요",
   "벨 소리 두 번이요. 셀 수 있잖아요"
  ],
  "np": "받긴 했는데 상대가 이미 끊었어요"
 },
 "paper": {
  "pass": "반대쪽에서 온다는 걸 아셨네요. 책임 회피 재능 있어요",
  "fail": [
   "던진 사람만 보다가 맞았네요. 순진해라",
   "반대쪽이라니까요. 회사 생활 첫 교훈이에요"
  ],
  "np": "막긴 했는데 서류에 커피 자국 남았어요"
 },
 "sticky": {
  "pass": "포스트잇 다 처리했네요. 내일 또 붙어 있을 거예요",
  "fail": [
   "포스트잇한테 졌어요. 종이한테요",
   "색이 남은 횟수라니까요. 색맹 검사는 통과했잖아요"
  ],
  "np": "떼긴 했는데 끈끈이가 남았어요"
 },
 "suitcase": {
  "pass": "\"펑\"에 딱 맞췄네요. 폭탄 처리반 지원해 보세요",
  "fail": [
   "가방이 먼저 터졌네요. 당신 멘탈처럼",
   "\"똑, 똑\" 다음이 \"펑\"이에요. 리듬감 어디 갔어요"
  ],
  "np": "막긴 했는데 서류가 다 흩어졌어요"
 },
 "stapler": {
  "pass": "두 번 다 막았네요. 반려 대응력 합격",
  "fail": [
   "돌아온다고 했잖아요. 보고서처럼",
   "한 번 막고 안심했죠? 회사 일은 늘 두 번 와요"
  ],
  "np": "막긴 했는데 철심이 소매에 박혔어요"
 },
 "airplane": {
  "pass": "끝까지 누르고 있었네요. 야근 체질이에요",
  "fail": [
   "중간에 손 뗐죠? 칼퇴 마인드 보이네요",
   "꾹 누르고 있으라는 게 그렇게 힘들어요?"
  ]
 },
 "envelope": {
  "pass": "세 통 다 받았네요. 해고 통지서는 아니었어요, 이번엔",
  "fail": [
   "세 통이라니까요. 두 통에서 퇴근하셨네요",
   "박자 맞춰서요. 노래방은 잘 가시잖아요"
  ],
  "np": "막긴 했는데 박자가 엇나갔어요"
 },
 "chair": {
  "pass": "의자를 지켰네요. 이 회사에서 가장 중요한 능력이에요",
  "fail": [
   "의자에 깔렸네요. 의자 싸움에서 졌어요",
   "내 칸에 올 때라니까요. 미리 막으면 허공이에요"
  ],
  "np": "막긴 했는데 의자 바퀴가 하나 빠졌어요"
 },
 "reverse": {
  "pass": "반대로 잘 가네요. 시킨 반대로 하는 건 원래 잘하셨죠",
  "fail": [
   "보라색이라니까요. 색까지 칠해 드렸는데",
   "반대로요, 반대로. 평소처럼 하면 안 돼요"
  ]
 },
 "cracked": {
  "pass": "무너지기 전에 지나갔네요. 회사 생활 요약이에요",
  "fail": [
   "바닥이 무너졌어요. 쉬지 말랬잖아요",
   "1.5초요. 커피 한 모금도 안 되는 시간이에요"
  ]
 },
 "escalator": {
  "pass": "밀려나지 않았네요. 커리어도 이렇게만 하세요",
  "fail": [
   "가만히 있다 밀렸네요. 승진도 이렇게 밀려요",
   "쉬지 말고 지나가라니까요. 걷는 건 1번 과제였어요"
  ]
 },
 "shock": {
  "pass": "감전 안 됐네요. 산재 서류 안 써서 인사팀이 기뻐해요",
  "fail": [
   "지지직. 불꽃 튀면 기다리라니까요",
   "전기 흐를 때 들어가셨어요. 용기는 인정해요"
  ]
 },
 "vanish": {
  "pass": "기다렸다 건넜네요. 인내심 가산점이에요",
  "fail": [
   "칸이 없는데 밟으셨어요. 자신감은 좋네요",
   "깜박이면 기다리라니까요. 계약 갱신처럼요"
  ]
 },
 "gaze": {
  "pass": "상사 눈에 안 띄었네요. 직장인 최고의 덕목이에요",
  "fail": [
   "찍혔어요. 다음 인사 평가 기대하세요",
   "레이저 지나갈 땐 가만히요. 숨도 참으면 더 좋고요"
  ]
 },
 "flash": {
  "pass": "사진엔 안 나왔지만 잘 걸었어요. 원래 인턴은 안 나와요",
  "fail": [
   "플래시는 해가 없다니까요. 그걸로 넘어지는 것도 재능이에요",
   "눈부셔도 걸으라니까요. 회사는 원래 눈부셔요"
  ]
 }
};
const INTERN_SLOW = 0.25;   // 막기 과제: 완벽 순간이 다가오면 시간을 ¼로 (소리도 같이 느리게)
let slowMo = 1;
function internDemo(L) { const d = DEMOS.find(function (x) { return x.id === L.id; }); return { name: L.name || d.name, how: L.how || d.how }; }   // 이름 · 대처법은 장애물 보기와 같다 (평평한 바닥에 맞게 바꾼 것만 따로)
function startIntern() {
  let i = 0;
  try { i = clamp(parseInt(localStorage.getItem('stairs_intern'), 10) || 0, 0, INTERN.length - 1); } catch (e) {}
  settingsOpen = false; closeKeys(); runCount++;
  internLesson(i, true, 0);
}
function internLesson(i, card, tries) {   // card: 소개 카드부터 (다시 할 때는 바로)
  const L = INTERN[i], r = makeRun(DEMO_SEED, 'intern');
  r.flat = true; r.tiles = L.tiles || {};   // 계단 없는 평평한 바닥. 계단 장애물 칸은 그 과제에 필요한 것만
  run = r;
  r.steps = r.flatMin = INTERN_AT; r.floor = 1; r.rankIdx = 0; r.facing = 1;
  r.pvx = r.camX = stairX(r.steps); r.pvy = r.camY = stairY(r.steps);
  r.nextAttack = 1e9; r.nextFlash = 1e9; r.vanishPhase = L.vanishPhase || 0;
  r.time = L.t0 || 0;   // 젖은 계단: 시작하자마자 불꽃이 튀게 (기다리는 법을 꼭 겪도록)
  if (L.gazeT0 !== undefined) r.gazeT0 = L.gazeT0;
  r.intern = { i: i, card: card ? 'intro' : null, spawned: 0, perfect: 0, dodged: 0, failAt: null, failText: null, doneAt: null, sawSweep: false, sawFlash: false, tries: tries || 0, passText: '' };
  screen = 'play'; focus = 0;
  if (!card) internGo();
  try { localStorage.setItem('stairs_intern', String(i)); } catch (e) {}
  log('intern ' + L.id + (card ? '' : ' retry'));
}
function internGo() {   // 소개 카드를 닫고 과제를 시작한다
  const I = run.intern, L = INTERN[I.i];
  I.card = null; focus = 0;
  if (L.threat) { run.forceType = L.threat; run.nextAttack = run.time + 1.0; }
  if (L.flash) run.nextFlash = L.flash;
}
function internFail(kind) {
  const r = run, I = r && r.intern;
  if (!I || I.card || I.failAt !== null || I.doneAt !== null) return;
  I.failAt = r.time; I.tries++;
  const Ln = INTERN_LINES[INTERN[I.i].id];
  I.failText = [Ln.fail[(I.tries - 1) % Ln.fail.length], TIPS[kind] || TIPS[INTERN[I.i].id] || TIPS.wrong];   // 그 과제의 한마디 + 장애물 팁
  log('intern fail ' + kind);
}
function internSkip() { const I = run.intern; screen = 'play'; focus = 0; if (I.i + 1 < INTERN.length) internLesson(I.i + 1, true, 0); else internDone(); }
function internDone() {
  run.intern.card = 'done'; focus = 0;
  try { localStorage.setItem('stairs_intern', '0'); localStorage.setItem('stairs_intern_done', '1'); } catch (e) {}
  sfx('sfx_promote'); log('intern done');
}
function internCardBtn() {
  const I = run.intern;
  if (I.card === 'intro') return btn('icard', '시작', 110, 134, 100, 16, internGo, 8);
  if (I.card === 'pass') return btn('icard', '다음 과제', 110, 134, 100, 16, function () { if (I.i + 1 < INTERN.length) internLesson(I.i + 1, true, 0); else internDone(); }, 8);
  return btn('icard', '로비로', 110, 134, 100, 16, function () { run = null; screen = 'lobby'; focus = 0; }, 8);
}
function internTick() {
  const r = run, I = r.intern, L = INTERN[I.i];
  if (r.forceType && r.projs.length) { r.forceType = null; r.nextAttack = 1e9; I.spawned++; if (L.hp) r.projs[r.projs.length - 1].hp = L.hp; }   // 한 번에 하나씩 내보낸다
  if (I.failAt !== null) { if (r.time - I.failAt >= 2.2) internLesson(I.i, false, I.tries); return; }
  if (I.doneAt !== null) {
    if (r.time - I.doneAt >= 0.6 && !I.card) { I.card = 'pass'; focus = 0; I.passText = INTERN_LINES[L.id].pass; sfx('sfx_parry_perfect'); }
    return;
  }
  const gz = gazeState(r);
  if (gz && gz.sweep) I.sawSweep = true;
  if (r.camFlash) I.sawFlash = true;
  let ok;
  if (L.threat) {
    ok = (L.threat === 'coffee' ? I.dodged : I.perfect) >= INTERN_NEED && !r.projs.length;
    if (!ok && !r.projs.length && !r.forceType) { r.forceType = L.threat; r.nextAttack = r.time + 0.9; }   // 될 때까지 하나씩
  } else {
    ok = r.steps >= INTERN_AT + L.goal && !isWet(r.steps) && (!L.gazeT0 && L.gazeT0 !== 0 || (I.sawSweep && !(gz && gz.sweep))) && (!L.flash || I.sawFlash);
  }
  if (ok) { I.doneAt = r.time; log('intern pass ' + L.id); }
}
function internSlowCue(r) {   // 가장 가까운 '완벽' 순간까지 남은 게임 시간 u (막을 쪽이 정해진 위협만). 없으면 null
  let best = null;
  r.projs.forEach(function (p) {
    if (p.done || p.locked === false) return;
    let t;
    if (p.type === 'chair') { const ch = chairHitT(r, p); if (!ch) return; t = ch.t; }
    else t = p.type === 'envelope' ? p.impactT + p.k * CONFIG.envelopeGap : p.impactT;
    const u = t - CONFIG.parryWindow / 2 - r.time;   // 이때 누르면 판정 창 한가운데 = 완벽
    if (u < -0.12 || u > 0.6) return;
    if (!best || u < best.u) best = { u: u, side: p.side, type: p.type };
  });
  return best;
}
function drawInternSlow() {   // 느린 시간: 푸른 빛, 오른쪽 위 표시, 막을 쪽으로 좁혀 드는 고리, 완벽 순간에 "지금!"
  const r = run, c = internSlowCue(r);
  if (!c) return;
  rect(0, 37, W, H - 37, '#7FB0FF', 0.08);
  txtO('느리게 ×¼', 314, 40, { align: 'right', size: 7, bold: true, color: '#7FB0FF' });
  const cx = playerScreenX(), cy = PLAYER_Y - 14, now = Math.abs(c.u) <= CONFIG.parryPerfect;   // 고리는 플레이어 몸 한가운데에 (맞는 자리가 아니라)
  if (c.type === 'coffee') { txtO('보내세요!', cx, cy - 22, { align: 'center', base: 'middle', size: 8, bold: true, color: '#FF6A5E' }); return; }
  const rad = 3 + Math.max(0, c.u) * 45, col = now ? '#C8F06A' : '#E3B65C';
  for (let k = 0; k < 28; k++) { const a = k / 28 * Math.PI * 2; rect(cx + Math.cos(a) * rad - 0.5, cy + Math.sin(a) * rad - 0.5, 1, 1, col); }
  for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; rect(cx + Math.cos(a) * 3 - 0.5, cy + Math.sin(a) * 3 - 0.5, 1, 1, '#E8E6DF', 0.8); }
  if (now) txtO(T('지금! ') + KT(c.side < 0 ? '{PL}' : '{PR}'), cx, cy - 22, { align: 'center', base: 'middle', size: 9, bold: true, color: '#C8F06A' });
}
function internGoalText() {   // 위 띠 오른쪽: 남은 것
  const r = run, I = r.intern, L = INTERN[I.i];
  if (L.threat) return L.threat === 'coffee' ? T('보낸 커피 ') + I.dodged + '/' + INTERN_NEED : T('완벽 막기 ') + I.perfect + '/' + INTERN_NEED;
  if (L.gazeT0 !== undefined && !I.sawSweep) return T('레이저가 지나갈 때까지 버티기');
  const left = Math.max(0, INTERN_AT + L.goal - r.steps);
  return L.flash && !I.sawFlash ? T('플래시를 맞으며 ') + left + T('칸 더') : T('앞으로 ') + left + T('칸 더');
}
function wrapTo(s, maxW, o) {   // 여러 줄로 (낱말 사이에서, 중국어는 글자 사이에서)
  s = T(s);
  ctx.font = (o.bold ? 'bold ' : '') + (o.size || 8) + 'px ' + fontFamily();
  const cjk = LANG === 'zh', parts = cjk ? Array.from(s) : s.split(' '), out = [];
  let line = '';
  parts.forEach(function (w) {
    const t = line ? line + (cjk ? '' : ' ') + w : w;
    if (line && ctx.measureText(t).width > maxW) { out.push(line); line = w; } else line = t;
  });
  if (line) out.push(line);
  return out;
}
function drawInternHud() {   // 장애물 보기처럼 위 띠: 과제 번호, 이름, 대처법, 남은 것
  const r = run, I = r.intern, L = INTERN[I.i], d = internDemo(L);
  rect(0, 0, W, 36, PAL.bg, 0.88); rect(0, 36, W, 1, '#9AA0A8', 0.6);
  txt(T('인턴십 ') + (I.i + 1) + '/' + INTERN.length, 6, 4, { size: 6, color: '#9AA0A8' });
  txt(d.name, 160, 4, { align: 'center', size: 11, bold: true, color: '#E3B65C', maxW: 180 });
  txt(internGoalText(), 314, 4, { align: 'right', size: 6, color: '#C8F06A', maxW: 64 });
  const howL = wrapLines(KT(d.how), 308, { size: 6 });
  howL.forEach(function (l, i) { txt(l, 160, howL.length > 1 ? 18 + i * 8 : 22, { align: 'center', size: 6, maxW: 312 }); });
  txt('ESC · 메뉴', 6, 168, { size: 6, color: '#6E737A', shadow: false });
  drawKeyCap(114, 158, 0, 'arrow_left');
  drawKeyCap(136, 158, 1, 'arrow_right');
  drawKeyCap(166, 158, 2, 'shield_q');
  drawKeyCap(188, 158, 3, 'shield_e');
}
function drawInternOverlay() {
  const r = run, I = r.intern, L = INTERN[I.i], d = internDemo(L);
  if (slowMo < 1 && !I.card) drawInternSlow();
  if (I.failAt !== null && !I.card) {   // 맞았다: 한마디 + 팁
    rect(24, 52, 272, 34, PAL.bg, 0.92); frameRect(24, 52, 272, 34, PAL.red);
    txt(I.failText[0], 160, 62, { align: 'center', base: 'middle', size: 8, bold: true, color: '#FF8A7A', maxW: 262 });
    txt(I.failText[1], 160, 76, { align: 'center', base: 'middle', size: 6, maxW: 262 });
  }
  if (!I.card) return;
  rect(0, 0, W, H, PAL.bg, 0.55);
  rect(30, 40, 260, 116, PAL.bg, 0.97); frameRect(30, 40, 260, 116, I.card === 'intro' ? '#E3B65C' : PAL.green);
  if (I.card === 'intro') {
    txt(T('인턴 과제 ') + (I.i + 1) + '/' + INTERN.length, 160, 45, { align: 'center', size: 6, color: '#9AA0A8' });
    txt(d.name, 160, 54, { align: 'center', size: 11, bold: true, color: '#E3B65C', maxW: 240 });
    const lines = wrapTo(L.intro, 236, { size: 7 }).slice(0, 4);
    lines.forEach(function (l, i) { txt(l, 160, 72 + i * 10, { align: 'center', size: 7, maxW: 244 }); });
    const how = wrapTo(KT(d.how), 236, { size: 6 }).slice(0, 2);
    how.forEach(function (l, i) { txt(l, 160, 72 + lines.length * 10 + 3 + i * 8, { align: 'center', size: 6, color: PAL.green, maxW: 244 }); });
  } else if (I.card === 'pass') {
    txt('합격', 160, 58, { align: 'center', base: 'middle', size: 16, bold: true, color: '#C8F06A', maxW: 240 });
    txt(d.name, 160, 76, { align: 'center', base: 'middle', size: 7, color: '#9AA0A8', maxW: 240 });
    wrapTo(I.passText, 236, { size: 8 }).slice(0, 2).forEach(function (l, i) { txt(l, 160, 94 + i * 11, { align: 'center', base: 'middle', size: 8, maxW: 244 }); });
  } else {
    txt('인턴 수료', 160, 60, { align: 'center', base: 'middle', size: 16, bold: true, color: '#E3B65C', maxW: 240 });
    wrapTo('축하해요. 수료증은 없어요. 정규직 전환은 업무 시작에서 직접 증명하세요', 236, { size: 8 }).slice(0, 3).forEach(function (l, i) { txt(l, 160, 84 + i * 11, { align: 'center', base: 'middle', size: 8, maxW: 244 }); });
  }
  drawButtons();
}
function drawDemo() {
  const d = demo, sc = DEMOS[d.idx];
  withDemo(function () { drawPlayWorld(); });
  rect(0, 0, W, 36, PAL.bg, 0.88); rect(0, 36, W, 1, '#9AA0A8', 0.6);
  txt(T('장애물 보기 ') + (d.idx + 1) + '/' + DEMOS.length, 6, 4, { size: 6, color: '#9AA0A8' });
  txt(sc.name, 160, 4, { align: 'center', size: 11, bold: true, color: '#E3B65C' });
  const howL = wrapLines(KT(sc.how), 308, { size: 6 });
  howL.forEach(function (l, i) { txt(l, 160, howL.length > 1 ? 18 + i * 8 : 22, { align: 'center', size: 6, maxW: 312 }); });
  for (let i = 0; i < 4; i++) drawKeyCap(DEMO_KEY_X[i], 158, i, ['arrow_left', 'arrow_right', 'shield_q', 'shield_e'][i]);
  if (time < d.nowUntil) {                                          // 지금 누른 키
    const kx = DEMO_KEY_X[d.nowKey] + 9;
    txtO(d.nowText, kx, 134, { align: 'center', base: 'middle', size: 7, bold: true, color: '#F2C46A' });   // 층 표시와 겹치지 않게 위로
    rect(kx - 1, 140, 2, 16, '#E3B65C');
  }
  if (time < d.holdUntil) txtO('누르지 마세요!', 160, 146, { align: 'center', base: 'middle', size: 7, bold: true, color: PAL.red });
  if (d.waiting) txt('기다리기…', 160, 146, { align: 'center', base: 'middle', size: 7, bold: true, color: '#E3B65C' });
  else if (d.rivalWait && time >= d.nowUntil) txt('경쟁 사원도 기다려요', 160, 146, { align: 'center', base: 'middle', size: 7, bold: true, color: '#E3B65C' });
  drawButtons();
}

/* ---------------------------------------------------------------------
 * 05-5 결과
 * ------------------------------------------------------------------- */
function drawVerdict(x, y, w, h, promo, subtext) {
  ctx.save();
  ctx.translate(x + w / 2, y + h / 2); ctx.rotate(-0.04);
  rect(-w / 2, -h / 2, w, h, promo ? PAL.green : PAL.red);
  frameRect(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4, promo ? PAL.bg : PAL.text);
  txt(promo ? '승급' : '구조조정 대상', 0, -6, { align: 'center', base: 'middle', size: 18, bold: true, color: promo ? PAL.bg : PAL.text, shadow: false, maxW: w - 10 });
  txt(subtext, 0, 12, { align: 'center', base: 'middle', size: 7, color: promo ? PAL.bg : PAL.text, shadow: false, maxW: w - 10 });
  ctx.restore();
}
function resultRows() {
  const r = result;
  return [
    ['도달 층수', r.floor + 'F'],
    ['직급', r.kind === 'promote' ? RN(r.rankIdx - 1) + ' → ' + RN(r.rankIdx) : RN(r.rankIdx)],
    ['점수', String(r.score)],
    ['최고 콤보', r.maxCombo + T('회 (점수 ×') + r.maxMult + ')'],
    ['전체 랭킹', '#-- (오프라인)'],
  ];
}
function drawResult() {
  // 컨셉 05-5: 어둡게 가라앉은 사무실(bg_result), 위 가운데 판정 판, 왼쪽 큰 캐릭터, 가운데 어두운 인사 평가 표
  const r = result, promo = r.kind === 'promote';
  if (!drawImg('bg_result', 0, 0, W, H, null)) { drawImg('bg_zone1', 0, 0, W, H, PAL.bg); rect(0, 0, W, H, PAL.bg, 0.75); }
  // 1 상자를 들고 걸어 나가는 큰 모습 (구조조정은 회색 실루엣, 승급은 제 색으로 뿌듯한 자세)
  const rk = CONFIG.rankNames[r.rankIdx];
  drawSprite('player', rk, promo ? 'proud' : 'box_exit', time, 62, 176,
             { scale: 4, fw: 16, fh: 28, color: RANK_COLORS[r.rankIdx], flip: !promo, filter: promo ? undefined : 'grayscale(1) brightness(0.85) contrast(0.85)' });
  // 3 위 가운데 판정 판. 구조조정은 도장처럼 크게 떨어져 쾅 찍힌다 (화면 흔들림, 잉크 튐)
  // 승급도 구조조정도 판정 판이 도장처럼 찍힌다
  const rt = time - (r.t0 || 0), k = clamp((rt - 0.15) / 0.22, 0, 1);
  if (k >= 1 && !r.stamped) { r.stamped = true; sfx('sfx_hit'); }
  const shake = rt > 0.37 && rt < 0.62 ? Math.sin(rt * 90) * (0.62 - rt) * 10 : 0;
  if (k > 0) {
    ctx.save(); ctx.translate(160 + shake, 11); const s = 1 + (1 - k) * (1 - k) * 1.8; ctx.scale(s, s); ctx.rotate((1 - k) * -0.12); ctx.translate(-160, -11);
    ctx.globalAlpha = k;
    rect(64, 0, 192, 22, promo ? PAL.green : PAL.red); frameRect(64, 0, 192, 22, PAL.text); frameRect(66, 2, 188, 18, promo ? '#4E5733' : '#6E2626');
    txt(promo ? '승급' : '구조조정 대상', 160, 11, { align: 'center', base: 'middle', size: 13, bold: true, maxW: 180 });
    ctx.restore(); ctx.globalAlpha = 1;
  }
  if (rt > 0.37 && rt < 1.1) {   // 잉크 튐 (승급은 올리브)
    const f = 1 - (rt - 0.37) / 0.73;
    [[58, 6], [262, 14], [70, 24], [250, 2], [150, 26], [184, 25]].forEach(function (d, i) { rect(d[0] + (i % 2 ? 1 : -1) * (1 - f) * 6, d[1], 2, 2, promo ? PAL.green : PAL.red, 0.8 * f); });
  }
  txt(promo ? RN(r.rankIdx - 1) + ' → ' + RN(r.rankIdx) + ' · ' + r.floor + T('층 도달 (PoC 종료)') : ((r.mode === 'endless' ? T('무한 모드 · ') + r.floor + T('F 도달 (최고 ') + save.endless + 'F) · ' : '') + T(r.cause === 'days' ? '남은 일수 소진' : r.cause === 'cracked' ? '금 간 계단이 무너짐' : r.cause === 'shock' ? '젖은 계단에서 감전' : '하트 소진')),
      160, 28, { align: 'center', base: 'middle', size: 6, color: '#9AA0A8' });
  // 4 인사 평가 결과 표 (칸마다 테두리, 값은 올리브 글자, 최고 콤보는 흰 테두리)
  rect(112, 34, 140, 100, '#18191C', 0.95); frameRect(112, 34, 140, 100, '#9AA0A8'); frameRect(114, 36, 136, 96, PAL.gray);
  rect(120, 41, 124, 12, '#141518'); frameRect(120, 41, 124, 12, '#9AA0A8');
  txt('인사 평가 결과', 182, 47.5, { align: 'center', base: 'middle', size: 7, bold: true });
  const rows = [['도달 층수', r.floor + 'F'], ['직급', promo ? RN(r.rankIdx - 1) + '→' + RN(r.rankIdx) : RN(r.rankIdx)], ['점수', String(r.score)],
                ['최고 콤보', r.maxCombo + T('회 ×') + r.maxMult, true], ['전체 랭킹', '#--']];
  rows.forEach(function (row, i) {
    const y = 57 + i * 15;
    rect(120, y, 76, 12, '#141518'); frameRect(120, y, 76, 12, '#6E737A');
    txt(row[0], 124, y + 6.5, { base: 'middle', size: 6, color: '#C9CCD1', shadow: false, maxW: 70 });
    rect(200, y, 44, 12, '#141518'); frameRect(200, y, 44, 12, row[2] ? PAL.text : PAL.green);
    txt(row[1], 222, y + 6.5, { align: 'center', base: 'middle', size: 6, bold: true, color: row[2] ? PAL.text : '#A9B57C', shadow: false, maxW: 41 });
  });
  if (r.newBest) txtO('NEW', 262, 49, { size: 6, bold: true, color: '#FF6A5E', align: 'right' });
  // 구조조정 팁: 도장이 찍힌 뒤 떠오른다
  if (!promo) {
    const a = clamp((rt - 0.5) / 0.3, 0, 1);
    const ty = r.taunt ? 131 : 137, th = r.taunt ? 22 : 14;   // 비꼬는 한마디가 붙으면 두 줄
    rect(40, ty, 240, th, '#141518', 0.94 * a);   // rect는 알파를 받으면 끝에 1로 되돌리므로 먼저 그린다
    ctx.globalAlpha = a; frameRect(40, ty, 240, th, '#E3B65C');
    txt('TIP', 50, ty + 7, { align: 'center', base: 'middle', size: 6, bold: true, color: '#E3B65C' });
    txt(TIPS[r.tip] || TIPS.clipboard, 166, ty + 7, { align: 'center', base: 'middle', size: 6, color: PAL.text, maxW: 224 });
    if (r.taunt) txt(r.taunt, 166, ty + 16, { align: 'center', base: 'middle', size: 5, color: '#FF8A7A', maxW: 224 });
    ctx.globalAlpha = 1;
  }
  // 2, 5 버튼
  drawButtons();
  if (time < toastUntil) txt(toastText, 160, 174, { size: 6, align: 'center', color: PAL.green });
}
function shareResult() {
  if (!result) return;
  const prev = ctx;
  const c = document.createElement('canvas');
  c.width = W * 2; c.height = H * 2;
  const g = c.getContext('2d');
  g.scale(2, 2); g.imageSmoothingEnabled = false;
  ctx = g;
  try {
    const promo = result.kind === 'promote';
    rect(0, 0, W, H, PAL.bg);
    txt('승급의 계단', 160, 12, { align: 'center', size: 16, bold: true });
    drawVerdict(60, 38, 200, 42, promo, promo ? RN(result.rankIdx - 1) + ' → ' + RN(result.rankIdx) + ' · ' + result.floor + T('층 승급') : (result.cause === 'days' ? '남은 일수 소진' : '하트 소진'));
    rect(60, 92, 200, 72, PAL.bg); frameRect(60, 92, 200, 72, PAL.gray);
    txt('인사 평가표', 68, 95, { size: 8, bold: true, color: PAL.green });
    resultRows().forEach(function (row, i) {
      txt(row[0], 68, 108 + i * 10, { size: 8 });
      txt(row[1], 252, 108 + i * 10, { size: 8, align: 'right', maxW: 110 });
    });
    txt('v0.1 PoC', 160, 168, { align: 'center', size: 7, color: PAL.gray });
  } finally { ctx = prev; }
  try {
    const url = c.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url; a.download = 'stairs_result.png';
    document.body.appendChild(a); a.click(); a.remove();
    toast('결과 이미지를 저장했습니다');
  } catch (e) { toast('이미지 저장에 실패했습니다'); }
}

/* ---------------------------------------------------------------------
 * 컷신 (인트로 · 새 판 시작 · 100층 엔딩)
 *  대본은 데이터: 장면(shot)마다 길이, 배경(+앞 배경), 카메라 키, 배우(스프라이트) 키, 자막, 효과(흔들림·번쩍·소리·집중선·파편), 제목 카드.
 *  키 = [t, 프레임(숫자 또는 [프레임들]), x, y, 가로 배율, 세로 배율, 회전, 이징]. 다음 키까지 이징으로 옮겨 가고 프레임은 그 키의 것.
 *  움직임은 피자 타워식: 예비 동작(움츠림) → 'b'(넘쳤다 돌아오는) 팝 → 충격(번쩍·흔들림) → 눌림. 그림은 2배 밀도라 배율 2로 그린다.
 * ------------------------------------------------------------------- */
const CS_EASE = {
  l: function (u) { return u; }, o: function (u) { return 1 - Math.pow(1 - u, 3); }, i: function (u) { return u * u * u; },
  io: function (u) { return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; },
  b: function (u) { const c = 1.9; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); },
};
const CUTSCENES = {
  intro: { shots: [
    { d: 4.6, bg: ['cs_office_night', 320, 180], fg: 'cs_office_fg', fin: 0.6,
      cam: [[0, 160, 90, 1.0], [4.6, 170, 94, 1.12, 'io']],
      act: [{ s: 'cs_hero', z: 1.7, fps: 3, k: [[0, [0, 1], 240, 214, 1, 1, 0], [3.5, 2, 240, 215, 1.04, 0.96, 0, 'o'], [3.9, 2, 240, 215, 1, 1, 0, 'o']] }],
      cap: [[0.5, 2.4, '명문대, 자격증, 인턴 세 번. 겨우 들어온 대기업.', 'n'], [2.5, 4.5, '오늘도 야근이다.', 'n']],
      fx: [[0.3, 'sfx', 'sfx_cs_type'], [1.7, 'sfx', 'sfx_cs_type'], [3.0, 'sfx', 'sfx_cs_type']] },
    { d: 3.8, bg: ['cs_desk_close', 320, 180],
      cam: [[0, 160, 90, 1.0], [3.8, 160, 96, 1.06, 'o']],
      act: [{ s: 'cs_paper', k: [[0, 0, 160, -40, 1.5, 1.5, -0.3], [0.45, 0, 160, 166, 1, 1, -0.04, 'i'], [0.52, 0, 160, 166, 1.12, 0.82, -0.04, 'l'], [0.68, 0, 160, 166, 0.96, 1.05, -0.04, 'o'],
                                    [0.82, 0, 160, 166, 1, 1, -0.04, 'o'], [1.6, 1, 160, 166, 1.05, 0.95, -0.04, 'l'], [1.78, 1, 160, 166, 1, 1, -0.04, 'b']] }],
      cap: [[0.9, 3.7, '그런데 책상 위에 떨어진 통보 한 장.', 'n']],
      fx: [[0.0, 'sfx', 'sfx_cs_whoosh'], [0.45, 'sfx', 'sfx_cs_slam'], [0.45, 'shake', 3, 0.35], [0.45, 'flash', 0.08, '#FFFFFF'], [1.6, 'sfx', 'sfx_cs_stamp'], [1.6, 'shake', 2, 0.2]] },
    { d: 3.6, bg: ['cs_rage_bg', 320, 180],
      cam: [[0, 160, 90, 1.0], [3.6, 160, 90, 1.08, 'l']],
      act: [{ s: 'cs_hero', z: 1.45, fps: 12, k: [[0, 7, 160, 214, 1.04, 0.94, 0], [0.5, 7, 160, 214, 1.1, 0.86, 0, 'o'], [0.62, 8, 160, 214, 0.9, 1.14, 0, 'l'], [0.82, 8, 160, 214, 1, 1, 0, 'b'], [0.9, [8, 9], 160, 214, 1, 1, 0, 'l']] },
            { s: 'cs_fx', fps: 4, k: [[0.7, [0, 1], 174, 133, 1, 1, 0], [0.8, [0, 1], 174, 133, 1.2, 1.2, 0, 'b']] },
            { s: 'cs_fx', fps: 6, k: [[0.9, [2, 3, 4], 146, 104, 1, 1, 0], [3.6, [2, 3, 4], 134, 56, 1.5, 1.5, 0, 'o']] },
            { s: 'cs_fx', fps: 6, k: [[1.2, [2, 3, 4], 176, 102, 1, 1, 0], [3.6, [2, 3, 4], 188, 54, 1.5, 1.5, 0, 'o']] }],
      cap: [[0.7, 3.5, '"30일 안에 승급 못 하면… 잘린다고?!"', 's']],
      fx: [[0.6, 'sfx', 'sfx_cs_rage'], [0.62, 'shake', 2.5, 2.9], [0.62, 'lines', 2.9], [0.62, 'flash', 0.06, '#FFFFFF']] },
    { d: 5.6, bg: ['cs_window_tall', 320, 360],
      cam: [[0, 150, 70, 1.15], [2.4, 160, 250, 1.0, 'io'], [3.0, 174, 262, 1.1, 'o'], [5.6, 184, 266, 1.18, 'l']],   // 오른쪽 끝(320) 넘지 않게
      act: [{ s: 'cs_hero', z: 1.6, fps: 10, k: [[0, 3, 232, 372, 1, 1, 0], [3.0, 3, 232, 372, 1.04, 0.95, 0, 'l'], [3.08, 5, 232, 372, 0.94, 1.08, 0, 'l'], [3.25, 5, 232, 372, 1, 1, 0, 'b'], [3.3, [5, 20], 232, 372, 1, 1, 0, 'l']] }],
      cap: [[0.3, 2.3, '"좋아. 꼭대기까지 올라가 주지."', 's'], [3.1, 5.5, '"그리고 이 회사를… 통째로 날려 버리겠어."', 's']],
      fx: [[3.05, 'sfx', 'sfx_cs_whoosh'], [3.08, 'shake', 2, 0.3], [4.7, 'flash', 0.12, '#FFFFFF'], [4.7, 'shake', 3, 0.4], [4.7, 'sfx', 'sfx_cs_stamp']] },
    { d: 3.0, card: 'title', fout: 0.5, fx: [[0.25, 'sfx', 'sfx_cs_title'], [0.25, 'shake', 3, 0.3]] },
  ] },
  runstart: { shots: [
    { d: 2.6, bg: ['cs_desk_close', 320, 180], fin: 0.3,
      cam: [[0, 160, 94, 1.12], [2.6, 160, 96, 1.0, 'o']],
      act: [{ s: 'cs_paper', k: [[0, 1, 160, 166, 1, 1, -0.04]] }],
      cap: [[0.2, 2.5, '구조조정까지 30일.', 'n']], fx: [[0.1, 'sfx', 'sfx_cs_whoosh']] },
    { d: 2.6, bg: ['cs_window_tall', 320, 360],
      cam: [[0, 174, 262, 1.1], [2.6, 184, 266, 1.18, 'l']],
      act: [{ s: 'cs_hero', z: 1.6, fps: 10, k: [[0, 3, 232, 372, 1, 1, 0], [0.7, 3, 232, 372, 1.04, 0.95, 0, 'l'], [0.78, 5, 232, 372, 0.94, 1.08, 0, 'l'], [0.95, 5, 232, 372, 1, 1, 0, 'b'], [1.0, [5, 20], 232, 372, 1, 1, 0, 'l']] }],
      cap: [[0.3, 2.5, '"오늘도 오른다. 꼭대기까지."', 's']], fx: [[0.75, 'sfx', 'sfx_cs_whoosh'], [0.78, 'shake', 2, 0.3]] },
    { d: 1.3, card: 'go', fout: 0.25, fx: [[0.05, 'sfx', 'sfx_cs_title'], [0.05, 'shake', 3, 0.3], [0.05, 'lines', 1.2], [0.05, 'flash', 0.08, '#FFFFFF']] },
  ] },
  ending: { shots: [
    { d: 3.4, bg: ['cs_ceo_room', 320, 180], fg: 'cs_ceo_fg', fin: 0.6,
      cam: [[0, 160, 90, 1.0], [3.4, 158, 96, 1.1, 'io']],
      act: [{ s: 'cs_hero', z: 1.4, fps: 7, k: [[0, [13, 14, 15, 16], 30, 184, 1, 1, 0], [2.9, [13, 14, 15, 16], 146, 184, 1, 1, 0, 'l'], [2.95, 17, 146, 184, 1, 1, 0, 'l']] }],
      cap: [[0.4, 3.3, '100층. 아무도 와 본 적 없는 꼭대기.', 'n']] },
    { d: 2.4, bg: ['cs_ceo_room', 320, 180], fg: 'cs_ceo_fg',
      cam: [[0, 156, 102, 1.3], [2.4, 158, 110, 1.6, 'l']],
      act: [{ s: 'cs_hero', z: 1.4, k: [[0, 17, 146, 184, 1, 1, 0], [1.1, 17, 146, 184, 1.04, 0.95, 0, 'l'], [1.2, 18, 146, 184, 0.95, 1.07, 0, 'l'], [1.45, 18, 146, 184, 1, 1, 0, 'b']] }],
      cap: [[0.2, 2.3, '"이걸로… 끝이다."', 's']] },
    { d: 2.6, bg: ['cs_button_close', 320, 180],
      cam: [[0, 160, 94, 1.0], [1.4, 160, 104, 1.16, 'i'], [2.6, 160, 104, 1.2, 'l']],
      act: [{ s: 'cs_button', k: [[0, 0, 160, 150, 1, 1, 0], [1.47, 1, 160, 150, 1.15, 0.8, 0, 'l'], [1.7, 1, 160, 150, 1, 1, 0, 'b']] },
            { s: 'cs_hand', k: [[0, 0, 160, 124, 1, 1, 0], [0.5, 0, 161, 127, 1, 1, 0, 'io'], [0.95, 1, 160, 100, 1, 1, 0, 'o'], [1.34, 1, 160, 96, 0.96, 1.04, 0, 'l'],
                                [1.41, 2, 160, 132, 1, 1, 0, 'i'], [1.47, 3, 160, 146, 1.06, 0.92, 0, 'l'], [1.7, 4, 160, 146, 1, 1, 0, 'b']] },
            { s: 'cs_fx', k: [[1.47, 8, 160, 128, 0.4, 0.4, 0], [1.6, 8, 160, 128, 1.7, 1.7, 0.3, 'o'], [1.8, -1, 160, 128, 1, 1, 0, 'l']] }],
      fx: [[1.36, 'sfx', 'sfx_cs_whoosh'], [1.36, 'lines', 0.12], [1.47, 'sfx', 'sfx_cs_button'], [1.47, 'flash', 0.06, '#FFFFFF'], [1.53, 'flash', 0.05, '#000000'], [1.47, 'shake', 4, 0.55]] },
    { d: 3.2, bg: ['cs_tower_night', 320, 180], fout: 0.6, foutc: '#FFFFFF',
      cam: [[0, 160, 90, 1.0], [3.2, 160, 84, 1.1, 'o']],
      act: [{ s: 'cs_boom', fps: 10, once: true, k: [[0.2, [0, 1, 2, 3, 4, 5, 6, 7], 160, 70, 0.6, 0.6, 0], [1.0, [0, 1, 2, 3, 4, 5, 6, 7], 160, 70, 1.8, 1.8, 0, 'o']] },
            { s: 'cs_boom', fps: 10, once: true, k: [[0.7, [0, 1, 2, 3, 4, 5, 6, 7], 150, 130, 0.5, 0.5, 0], [1.5, [0, 1, 2, 3, 4, 5, 6, 7], 150, 130, 1.4, 1.4, 0, 'o']] },
            { s: 'cs_boom', fps: 10, once: true, k: [[1.1, [0, 1, 2, 3, 4, 5, 6, 7], 176, 178, 0.6, 0.6, 0], [1.9, [0, 1, 2, 3, 4, 5, 6, 7], 176, 178, 1.6, 1.6, 0, 'o']] }],
      fx: [[0.2, 'sfx', 'sfx_cs_boom'], [0.2, 'flash', 0.3, '#FFF3C0'], [0.2, 'shake', 6, 2.4], [0.3, 'debris', 2.9]] },
    { d: 3.8, bg: ['cs_office_morning', 320, 180], fg: 'cs_office_morning_fg', fin: 0.6, finc: '#FFFFFF',
      cam: [[0, 160, 90, 1.06], [3.8, 172, 94, 1.14, 'l']],
      act: [{ s: 'cs_hero', z: 1.5, k: [[0, 10, 236, 176, 1, 1, 0], [0.5, 10, 236, 176, 1.01, 1.03, 0, 'io'], [1.0, 10, 236, 176, 1, 1, 0, 'io'], [1.3, 10, 236, 176, 1.01, 1.02, 0, 'io'],
                                         [1.35, 11, 236, 176, 0.9, 1.2, 0, 'l'], [1.55, 11, 236, 176, 1, 1, 0, 'b'], [2.3, 12, 236, 178, 1, 1, 0, 'l']] },
            { s: 'cs_fx', k: [[1.35, 6, 264, 74, 0.5, 0.5, 0], [1.5, 6, 264, 70, 1.1, 1.1, 0, 'b'], [2.4, -1, 264, 70, 1, 1, 0, 'l']] },
            { s: 'cs_fx', k: [[2.3, 7, 216, 84, 1, 1, 0], [3.8, 7, 216, 92, 1, 1, 0, 'l']] }],
      cap: [[2.3, 3.7, '"…어? 꿈…이었나?"', 's']],
      fx: [[1.3, 'sfx', 'sfx_cs_alarm'], [1.3, 'shake', 2, 0.7]] },
    { d: 3.2, bg: ['cs_desk_morning', 320, 180], fout: 0.8,
      cam: [[0, 160, 96, 1.0], [3.2, 160, 100, 1.12, 'io']],
      act: [{ s: 'cs_paper', k: [[0, 1, 160, 166, 1, 1, -0.04]] }],
      cap: [[0.3, 3.0, '구조조정까지 D-30. …오늘도 출근이다.', 'n']] },
  ] },
};
function csTotal(id) { return CUTSCENES[id].shots.reduce(function (a, sh) { return a + sh.d; }, 0); }
function playCutscene(id, onEnd) { cs = { id: id, t: 0, onEnd: onEnd, fired: {} }; screen = 'cutscene'; focus = 0; log('cutscene ' + id); }
function endCutscene() { const f = cs && cs.onEnd; cs = null; if (f) f(); }
function skipCutscene() { if (!cs) return; log('cutscene skip ' + cs.id); sfx('sfx_click'); endCutscene(); }
function startNormal() { playCutscene('runstart', function () { startRun('normal'); }); }   // 보통 모드 새 판: 짧은 시작 컷신 (건너뛸 수 있다)
function csShot(t) {   // 지금 장면과 그 장면 안의 시각
  const shots = CUTSCENES[cs.id].shots; let t0 = 0;
  for (let i = 0; i < shots.length; i++) { if (t < t0 + shots[i].d || i === shots.length - 1) return { sh: shots[i], i: i, t: t - t0 }; t0 += shots[i].d; }
}
function updateCutscene(dt) {
  if (!cs) { screen = 'title'; return; }
  if (!assetsReady || cs.freeze || cs.gate) return;              // 그림이 다 오기 전에는 시작하지 않는다 (freeze: QA용 멈춤, gate: 소리를 켤 첫 입력을 기다림)
  const prev = cs.t; cs.t += dt;
  const shots = CUTSCENES[cs.id].shots; let t0 = 0;
  shots.forEach(function (sh, i) {
    (sh.fx || []).forEach(function (f, j) {
      const at = t0 + f[0], key = i + ':' + j;
      if (f[1] === 'sfx' && !cs.fired[key] && prev <= at && cs.t > at) { cs.fired[key] = true; sfx(f[2]); }
    });
    t0 += sh.d;
  });
  if (cs.t >= csTotal(cs.id)) endCutscene();
}
function csKeys(k, t) {   // 키 사이를 이징으로: {f, x, y, sx, sy, r, i}. 첫 키 전이면 null
  if (t < k[0][0]) return null;
  let i = 0; while (i + 1 < k.length && t >= k[i + 1][0]) i++;
  const a = k[i];
  if (i + 1 >= k.length) return { f: a[1], x: a[2], y: a[3], sx: a[4], sy: a[5], r: a[6], t0: a[0] };
  const b = k[i + 1], u = CS_EASE[b[7] || 'l'](clamp((t - a[0]) / Math.max(1e-6, b[0] - a[0]), 0, 1));
  return { f: a[1], x: lerp(a[2], b[2], u), y: lerp(a[3], b[3], u), sx: lerp(a[4], b[4], u), sy: lerp(a[5], b[5], u), r: lerp(a[6], b[6], u), t0: a[0] };
}
function csCam(cam, t) {
  let i = 0; while (i + 1 < cam.length && t >= cam[i + 1][0]) i++;
  const a = cam[i]; if (i + 1 >= cam.length) return { x: a[1], y: a[2], z: a[3] };
  const b = cam[i + 1], u = CS_EASE[b[4] || 'l'](clamp((t - a[0]) / Math.max(1e-6, b[0] - a[0]), 0, 1));
  return { x: lerp(a[1], b[1], u), y: lerp(a[2], b[2], u), z: lerp(a[3], b[3], u) };
}
function drawCsActor(a, t) {
  const k = csKeys(a.k, t); if (!k) return;
  let f = k.f;
  if (Array.isArray(f)) { const n = Math.floor((t - (a.once ? a.k[0][0] : 0)) * (a.fps || 6)); f = a.once ? f[Math.min(f.length - 1, n)] : f[n % f.length]; }
  if (f < 0) return;
  const z = a.z || 1, rec = A.sprites[a.s], fh = rec && rec.fh ? rec.fh / 2 * z : 0;   // 2배 밀도: 논리 높이 = 프레임/2 (z: 배우 크기)
  // 발(아래 가운데)을 기준으로 눌리고 늘어나게: 가운데 기준 배율이 옮긴 만큼 되돌린다
  drawSprite(a.s, 'default', 'f' + f, 0, k.x, k.y - fh * (k.sy - 1) / 2, { scale: 2 * z, sx: k.sx, sy: k.sy, rot: k.r, flip: !!a.flip, nofb: true });
}
function csHash(i) { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
function drawCutscene() {
  if (!cs) return;
  const p = csShot(cs.t), sh = p.sh, t = p.t;
  rect(0, 0, W, H, '#0B0C0E');
  let shx = 0, shy = 0;
  (sh.fx || []).forEach(function (f) {
    if (f[1] === 'shake' && t >= f[0] && t < f[0] + f[3]) { const k = 1 - (t - f[0]) / f[3]; shx += Math.sin(t * 73) * f[2] * k; shy += Math.cos(t * 61) * f[2] * k * 0.7; }
  });
  ctx.save(); ctx.translate(Math.round(shx), Math.round(shy));
  if (sh.bg) {
    const c = csCam(sh.cam, t);
    ctx.save(); ctx.translate(160, 90); ctx.scale(c.z, c.z); ctx.translate(-c.x, -c.y);
    drawImg(sh.bg[0], 0, 0, sh.bg[1], sh.bg[2], '#1A2224');
    (sh.act || []).forEach(function (a) { drawCsActor(a, t); });
    if (sh.fg) drawImg(sh.fg, 0, 0, sh.bg[1], sh.bg[2], null);
    (sh.fx || []).forEach(function (f) {
      if (f[1] !== 'debris' || t < f[0] || t > f[0] + f[2]) return;
      const e = t - f[0];
      for (let i = 0; i < 26; i++) {
        const vx = (csHash(i) - 0.5) * 140, vy = -40 - csHash(i + 50) * 90, x = 160 + vx * e, y = 40 + vy * e + 110 * e * e;
        if (y > 200) continue;
        rect(x, y, 2 + (i % 3), 2 + (i % 2), i % 4 ? '#3A3536' : '#E8A050');
      }
    });
    ctx.restore();
  }
  if (sh.card === 'title' || sh.card === 'go') drawCsCard(sh.card, t);
  ctx.restore();
  // 집중선 (화면 가장자리에서 가운데로)
  (sh.fx || []).forEach(function (f) {
    if (f[1] !== 'lines' || t < f[0] || t > f[0] + f[2]) return;
    for (let i = 0; i < 22; i++) {
      const a = i / 22 * Math.PI * 2 + csHash(i) * 0.2, len = 30 + csHash(i + 9) * 50, r0 = 150 - ((t * 400 + csHash(i + 3) * 200) % 60);
      ctx.save(); ctx.translate(160 + Math.cos(a) * r0, 90 + Math.sin(a) * r0 * 0.6); ctx.rotate(a);
      rect(0, -0.5, len, 1, '#FFFFFF', 0.55); ctx.restore();
    }
  });
  // 번쩍
  (sh.fx || []).forEach(function (f) { if (f[1] === 'flash' && t >= f[0] && t < f[0] + f[2]) rect(0, 0, W, H, f[3], 0.9 * (1 - (t - f[0]) / f[2])); });
  // 장면 들고 나기 (검정, 엔딩은 흰색으로도)
  if (sh.fin && t < sh.fin) rect(0, 0, W, H, sh.finc || '#000000', 1 - t / sh.fin);
  if (sh.fout && t > sh.d - sh.fout) rect(0, 0, W, H, sh.foutc || '#000000', clamp((t - (sh.d - sh.fout)) / sh.fout, 0, 1));
  // 위아래 검은 띠와 자막 (타자기처럼 한 글자씩)
  rect(0, 0, W, 14, '#000000'); rect(0, 154, W, 26, '#000000');
  (sh.cap || []).forEach(function (c) {
    if (t < c[0] || t > c[1]) return;   // 자막은 말과 설명만 (소리 효과는 글자로 쓰지 않는다)
    const capO = { align: 'center', base: 'middle', size: 8, bold: c[3] === 's', color: c[3] === 's' ? '#F2C46A' : '#E8E6DF', maxW: 312 };
    const lines = wrapLines(c[2], 304, capO), total = lines.join('').length;
    const rate = LANG === 'ko' ? 26 : Math.max(26, total / ((c[1] - c[0]) * 0.6));
    let n = Math.min(total, Math.floor((t - c[0]) * rate) + 1);
    lines.forEach(function (l, i) {
      const part = l.slice(0, Math.max(0, n)); n -= l.length;
      if (part) txt(part, 160, lines.length > 1 ? 162 + i * 10 : 167, capO);
    });
  });
  txt(TOUCH ? '탭 · 건너뛰기' : 'Enter · 건너뛰기', 314, 4, { align: 'right', size: 6, color: '#6E737A', shadow: false });
  if (cs.gate) {   // 소리를 켤 첫 입력을 기다림
    rect(0, 0, W, H, '#0B0C0E', 0.85);
    txt('승급의 계단', 160, 78, { align: 'center', base: 'middle', size: 14, bold: true });
    txt(TOUCH ? '화면을 탭하면 시작 (소리 켜짐)' : '아무 키나 누르거나 클릭하면 시작 (소리 켜짐)', 160, 102, { align: 'center', base: 'middle', size: 7, color: '#9AA0A8' });
  }
}
function drawCsCard(kind, t) {
  rect(0, 0, W, H, '#141518');
  const k = clamp((t - 0.25) / 0.3, 0, 1), sc = kind === 'go' ? 1 + (1 - CS_EASE.b(clamp(t / 0.25, 0, 1))) * 1.2 : 1 + (1 - CS_EASE.b(k)) * 1.0;
  if (kind === 'title' && t < 0.25) return;
  ctx.save(); ctx.translate(160, kind === 'go' ? 88 : 80); ctx.scale(sc, sc);
  txtO(kind === 'go' ? '업무 시작!' : '승급의 계단', 0, 0, { align: 'center', base: 'middle', size: kind === 'go' ? 22 : 24, bold: true, color: kind === 'go' ? '#F2C46A' : PAL.text, maxW: 296 });
  ctx.restore();
  if (kind === 'title') {
    const u = clamp((t - 0.7) / 0.4, 0, 1);
    rect(160 - 60 * u, 96, 120 * u, 2, '#C0302E');
    if (t > 0.9) txt('대기업 생존 액션', 160, 106, { align: 'center', base: 'middle', size: 8, bold: true, color: '#C0302E' });
  }
}

/* ---------------------------------------------------------------------
 * 메인 루프
 * ------------------------------------------------------------------- */
function update(dt) {
  time += dt;
  slowMo = 1;
  if (resultLock > 0) resultLock -= dt;
  if (demo) demoUpdate(dt);
  else if (screen === 'cutscene') updateCutscene(dt);
  else if (screen === 'play' && run && !settingsOpen && !(run.intern && run.intern.card)) {
    // 인턴십 막기 과제: 그 판의 첫 막기만 완벽 순간 근처를 ¼ 속도로 (커피는 막지 않으니 느리게 하지 않는다)
    const I = run.intern, cue = I && !I.slowDone && INTERN[I.i].threat && INTERN[I.i].threat !== 'coffee' && I.failAt === null ? internSlowCue(run) : null;
    slowMo = cue ? INTERN_SLOW : 1;
    if (I && I.slowing && !cue) I.slowDone = true;   // 첫 막기의 느린 시간이 끝났다
    if (I) I.slowing = !!cue;
    updatePlay(dt * slowMo); if (run.intern) internTick();
  }
  syncAudio(false);
}
function draw() {
  if (TOUCH && wantCrop() !== cropOn) resize();   // 판 ↔ 메뉴: 세로 화면의 확대를 켜고 끈다
  ctx.setTransform(scale, 0, 0, scale, -VIEW.x0 * scale, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.globalAlpha = 1;
  rect(0, 0, W, H, PAL.bg);
  switch (screen) {
    case 'title': drawTitle(); break;
    case 'lobby': drawLobby(); break;
    case 'play': if (run) drawPlay(); break;
    case 'pause': if (run) drawPause(); break;
    case 'result': if (result) drawResult(); break;
    case 'cutscene': drawCutscene(); break;
  }
  if (settingsOpen) {
    if (screen === 'pause' || screen === 'play') { /* 뒤 화면은 이미 그려짐 */ }
    drawSettings();
  }
  if (keysOpen) drawKeys();
  if (helpOpen) drawHelp();
  if (demo) drawDemo();
}
function publish() {
  S.ready = assetsReady;
  S.screen = screen;
  S.cutscene = cs ? cs.id : null; S.cutsceneT = cs ? Math.round(cs.t * 100) / 100 : 0; S.cutsceneLen = cs ? csTotal(cs.id) : 0;   // 컷신 (QA·자동 시험용)
  S.audioFormat = Snd.format;
  if (run) {
    S.floor = run.floor;
    S.rank = CONFIG.rankNames[run.rankIdx];
    S.hearts = run.hearts;
    S.days = Math.round(run.days * 100) / 100;
    S.score = run.score;
    S.maxMult = run.maxMult;
    S.steps = run.steps;
    const sh = shockState(run.time);
    S.hazard = { nextWet: isWet(run.steps + 1), onWet: isWet(run.steps), live: sh.live, shockIn: sh.shockIn };
  }
}
let last = performance.now(), acc = 0;
function frame(now) {
  let dt = (now - last) / 1000; last = now;
  if (dt > 0.1) dt = 0.1;
  acc += dt;
  while (acc >= STEP) { update(STEP); acc -= STEP; }
  draw();
  updateTouchUI();
  publish();
  requestAnimationFrame(frame);
}
if (params.has('cs')) {                                          // QA: ?cs=intro&cst=3.2&csfreeze=1 — 컷신의 한 순간을 멈춰 본다
  playCutscene(params.get('cs'), toTitle); cs.t = parseFloat(params.get('cst') || '0'); cs.freeze = params.get('csfreeze') === '1';
} else if (params.get('nointro') !== '1') {
  playCutscene('intro', toTitle);   // 게임을 켜면 인트로 (건너뛰면 타이틀)
  if (!Snd.muted && !BOT) cs.gate = true;   // 브라우저는 처음 누르기 전엔 소리를 막는다: 키·클릭 한 번으로 소리를 켜고 인트로를 시작 (2026-12-03)
}
if (params.has('demo')) { cs = null; toTitle(); openDemo(params.get('demo')); }   // QA: ?demo=wet — 장애물 보기 장면을 바로 연다
publish();
requestAnimationFrame(frame);
})();