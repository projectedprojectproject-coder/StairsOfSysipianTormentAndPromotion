// 인턴십 (웹 INTERN/startIntern/internLesson/internTick/drawInternHud/drawInternOverlay를 옮긴 것, 2026-12-15, 연습 모드 대신).
// 장애물 · 계단 장애물마다 짧은 과제를 실제 규칙(Core, GameMode.Intern)으로 직접 해 본다. 과제마다 상사의 비꼬는 소개 → 직접 하기 →
// 맞거나 떨어지면 한마디와 팁을 듣고 그 과제를 다시. 하트 · 남은 일수 · 게임 오버는 없다. 장면은 장애물 보기와 같은 판(DemoSeed)의 같은 칸.
// 이어 할 과제는 PlayerPrefs(stairs_intern)에 남는다.
using System;
using System.Collections.Generic;
using Stairs.Core;
using UnityEngine;

namespace Stairs.Game
{
    public partial class GameController
    {
        sealed class InternLesson
        {
            public string id, intro, name, how; public int goal, hp; public ThreatType? threat; public double? vanishPhase, gazeT0, flash; public double t0;
            public Dictionary<string, int[]> tiles;
        }
        sealed class InternState
        {
            public int i, spawned, tries; public string card;   // "intro", "pass", "done" 또는 null(하는 중)
            public double? failAt, doneAt; public string[] failText; public string passText = ""; public bool sawSweep, sawFlash, slowing, slowDone;
        }
        const int InternAt = 10;     // 평평한 바닥의 시작 칸 (왼쪽에도 바닥이 보이게)
        const int InternNeed = 3;    // 막기 과제: 완벽 막기 3번 (커피는 막지 않고 3잔 보내기)
        static Dictionary<string, int[]> Tiles(string kind, params int[] at) => new Dictionary<string, int[]> { { kind, at } };
        static readonly InternLesson[] Intern =
        {
            new InternLesson { id = "climb", goal = 6, name = "걷기", how = "{R} 키로 앞으로, {L} 키로 뒤로. 오늘은 바닥에서만 움직여요", intro = "여긴 복도라 계단이 없어요. 계단은 정규직 되면 실컷 오르세요. 오늘은 앞으로 걷기부터요" },
            new InternLesson { id = "clipboard", threat = ThreatType.Clipboard, intro = "결재판이 날아와요. 막으세요. 맞으면 결재 대신 병원비가 나와요" },
            new InternLesson { id = "rival", threat = ThreatType.Rival, how = "바닥을 걸어와 옆에서 덤벼요. 덤비는 쪽 키로 막기", intro = "옆 팀 인턴이에요. 당신 자리 노리는 중이고요. 등 뒤는 알아서 지키세요, 다들 그렇게 살아요" },
            new InternLesson { id = "coffee", threat = ThreatType.Coffee, intro = "부장님 커피예요. 막지 마세요. 그걸 쳐내는 인턴은 아마 당신이 처음일 거예요" },
            new InternLesson { id = "monitor", threat = ThreatType.Monitor, intro = "형광등이 깜박이면 위를 보세요. 모니터가 떨어지는 건 시설팀 탓이지만, 맞는 건 당신 탓이에요" },
            new InternLesson { id = "phone", threat = ThreatType.Phone, intro = "전화는 두 번째 벨에 받으세요. 첫 벨에 받으면 할 일 없는 사람처럼 보여요" },
            new InternLesson { id = "paper", threat = ThreatType.Paper, intro = "서류는 머리 위로 넘어가서 반대쪽을 쳐요. 던진 사람 말고 맞을 쪽을 보세요. 책임 소재처럼요" },
            new InternLesson { id = "sticky", threat = ThreatType.Sticky, hp = 3, intro = "포스트잇은 한 번 막아서는 안 끝나요. 우리 회사 업무처럼요. 색깔이 남은 횟수예요" },
            new InternLesson { id = "suitcase", threat = ThreatType.Suitcase, intro = "서류가방은 \"펑\" 할 때 막으세요. 일찍 막으면 오버, 늦게 막으면 무능이에요" },
            new InternLesson { id = "stapler", threat = ThreatType.Stapler, intro = "스테이플러는 돌아와요. 한 번 막고 끝났다고 웃지 마세요. 반려된 보고서처럼 꼭 돌아와요" },
            new InternLesson { id = "airplane", threat = ThreatType.Airplane, intro = "종이비행기는 꾹 누르고 계세요. 끝까지요. 야근처럼 중간에 손 떼면 다 날아가요" },
            new InternLesson { id = "envelope", threat = ThreatType.Envelope, intro = "편지는 세 통이에요. 한 통 막았다고 퇴근 준비하지 마세요" },
            new InternLesson { id = "chair", threat = ThreatType.Chair, how = "바닥을 두 칸씩 튀며 굴러와요. 내 칸에 내려앉을 때 막거나, 한 칸 비켜서 피하기", intro = "의자가 튀어 와요. 내 칸에 올 때 막거나 비켜서 피하세요. 의자 싸움은 원래 이래요" },
            new InternLesson { id = "reverse", goal = 4, tiles = Tiles("reverse", 11, 12), how = "보라색 칸에서는 반대쪽 키를 눌러야 앞으로 가요 (\"반대로!\")", intro = "보라색 칸에선 반대로 누르세요. 회사에선 시킨 반대로 해야 할 때도 있어요. 오늘만요" },
            new InternLesson { id = "cracked", goal = 5, tiles = Tiles("cracked", 11, 12, 13), intro = "금 간 바닥에선 쉬지 마세요. 1.5초면 무너져요. 원래 쉬면 안 되지만요" },
            new InternLesson { id = "escalator", goal = 5, tiles = Tiles("escalator", 11, 12, 13), how = "쇠빛 칸에 가만히 서 있으면 뒤로 밀려요. 쉬지 말고 지나가기", intro = "에스컬레이터예요. 복도엔 계단이 없어서 바닥에 눕혀 놨어요. 가만히 있으면 밀려나요. 커리어도 똑같아요" },
            new InternLesson { id = "shock", goal = 3, tiles = Tiles("wet", 11), t0 = 1.9, intro = "젖은 계단엔 전기가 흘러요. 불꽃이 튀면 기다리세요. 인턴은 산재 처리도 안 돼요" },
            new InternLesson { id = "vanish", goal = 3, tiles = Tiles("vanish", 11), vanishPhase = 5.3, intro = "하늘색 칸은 5초 있다가 1초 사라져요. 깜박이면 기다리세요. 당신 계약처럼요" },
            new InternLesson { id = "gaze", goal = 2, gazeT0 = -3.6, intro = "상사의 눈이에요. 레이저가 지나갈 땐 가만히 있으세요. 움직이면 찍혀요. 원래 그래요" },
            new InternLesson { id = "flash", goal = 4, flash = 0.8, intro = "카메라 플래시는 아무 해도 없어요. 사내 홍보용이에요. 인턴은 사진에 안 나오니까 그냥 오르세요" },
        };
        sealed class InternLine { public string pass, np; public string[] fail; }
        // 과제마다 고유한 한마디: 통과(pass), 실패(fail, 번갈아), 완벽이 아닌 막기(np). 웹 INTERN_LINES와 같다
        static readonly Dictionary<string, InternLine> InternLines = new Dictionary<string, InternLine>
        {
            { "climb", new InternLine { pass = "걸을 줄은 아시네요. 이력서에 적어도 되겠어요", fail = new[] { "앞으로 가랬지 춤추랬나요", "걷기에서 막히는 인턴은 처음 봐요" } } },
            { "clipboard", new InternLine { pass = "결재 세 번 받아냈네요. 우리 팀장님보다 빠르네요", fail = new[] { "결재판이 얼굴로 결재했네요", "두 번째 \"딱\"이라니까요. 숫자 세는 건 면접에서 봤는데" }, np = "막긴 했는데 결재는 반려예요" } },
            { "rival", new InternLine { pass = "옆 팀 인턴이 울면서 갔어요. 잘했어요, 아마도", fail = new[] { "벌써 자리 뺏겼네요. 빠르다", "등 뒤를 보라니까요. 눈치 빠른 사람이 살아남아요" }, np = "막긴 했는데 그 인턴 아직 웃고 있어요" } },
            { "coffee", new InternLine { pass = "커피 세 잔이 무사히 부장님께 갔어요. 승진 확률 0.1% 올랐어요", fail = new[] { "부장님 커피를 쳤어요. 이력서 다시 쓰세요", "막지 말라는 말이 그렇게 어려워요?" } } },
            { "monitor", new InternLine { pass = "모니터 살렸네요. 당신보다 비싼 건데", fail = new[] { "모니터가 당신보다 튼튼하네요", "형광등 깜박일 때 뭐 하셨어요? 멍때리기?" }, np = "막긴 했는데 액정은 이미 금 갔어요" } },
            { "phone", new InternLine { pass = "두 번째 벨, 완벽해요. 전화 공포증은 없나 봐요", fail = new[] { "전화를 얼굴로 받으셨어요", "벨 소리 두 번이요. 셀 수 있잖아요" }, np = "받긴 했는데 상대가 이미 끊었어요" } },
            { "paper", new InternLine { pass = "반대쪽에서 온다는 걸 아셨네요. 책임 회피 재능 있어요", fail = new[] { "던진 사람만 보다가 맞았네요. 순진해라", "반대쪽이라니까요. 회사 생활 첫 교훈이에요" }, np = "막긴 했는데 서류에 커피 자국 남았어요" } },
            { "sticky", new InternLine { pass = "포스트잇 다 처리했네요. 내일 또 붙어 있을 거예요", fail = new[] { "포스트잇한테 졌어요. 종이한테요", "색이 남은 횟수라니까요. 색맹 검사는 통과했잖아요" }, np = "떼긴 했는데 끈끈이가 남았어요" } },
            { "suitcase", new InternLine { pass = "\"펑\"에 딱 맞췄네요. 폭탄 처리반 지원해 보세요", fail = new[] { "가방이 먼저 터졌네요. 당신 멘탈처럼", "\"똑, 똑\" 다음이 \"펑\"이에요. 리듬감 어디 갔어요" }, np = "막긴 했는데 서류가 다 흩어졌어요" } },
            { "stapler", new InternLine { pass = "두 번 다 막았네요. 반려 대응력 합격", fail = new[] { "돌아온다고 했잖아요. 보고서처럼", "한 번 막고 안심했죠? 회사 일은 늘 두 번 와요" }, np = "막긴 했는데 철심이 소매에 박혔어요" } },
            { "airplane", new InternLine { pass = "끝까지 누르고 있었네요. 야근 체질이에요", fail = new[] { "중간에 손 뗐죠? 칼퇴 마인드 보이네요", "꾹 누르고 있으라는 게 그렇게 힘들어요?" } } },
            { "envelope", new InternLine { pass = "세 통 다 받았네요. 해고 통지서는 아니었어요, 이번엔", fail = new[] { "세 통이라니까요. 두 통에서 퇴근하셨네요", "박자 맞춰서요. 노래방은 잘 가시잖아요" }, np = "막긴 했는데 박자가 엇나갔어요" } },
            { "chair", new InternLine { pass = "의자를 지켰네요. 이 회사에서 가장 중요한 능력이에요", fail = new[] { "의자에 깔렸네요. 의자 싸움에서 졌어요", "내 칸에 올 때라니까요. 미리 막으면 허공이에요" }, np = "막긴 했는데 의자 바퀴가 하나 빠졌어요" } },
            { "reverse", new InternLine { pass = "반대로 잘 가네요. 시킨 반대로 하는 건 원래 잘하셨죠", fail = new[] { "보라색이라니까요. 색까지 칠해 드렸는데", "반대로요, 반대로. 평소처럼 하면 안 돼요" } } },
            { "cracked", new InternLine { pass = "무너지기 전에 지나갔네요. 회사 생활 요약이에요", fail = new[] { "바닥이 무너졌어요. 쉬지 말랬잖아요", "1.5초요. 커피 한 모금도 안 되는 시간이에요" } } },
            { "escalator", new InternLine { pass = "밀려나지 않았네요. 커리어도 이렇게만 하세요", fail = new[] { "가만히 있다 밀렸네요. 승진도 이렇게 밀려요", "쉬지 말고 지나가라니까요. 걷는 건 1번 과제였어요" } } },
            { "shock", new InternLine { pass = "감전 안 됐네요. 산재 서류 안 써서 인사팀이 기뻐해요", fail = new[] { "지지직. 불꽃 튀면 기다리라니까요", "전기 흐를 때 들어가셨어요. 용기는 인정해요" } } },
            { "vanish", new InternLine { pass = "기다렸다 건넜네요. 인내심 가산점이에요", fail = new[] { "칸이 없는데 밟으셨어요. 자신감은 좋네요", "깜박이면 기다리라니까요. 계약 갱신처럼요" } } },
            { "gaze", new InternLine { pass = "상사 눈에 안 띄었네요. 직장인 최고의 덕목이에요", fail = new[] { "찍혔어요. 다음 인사 평가 기대하세요", "레이저 지나갈 땐 가만히요. 숨도 참으면 더 좋고요" } } },
            { "flash", new InternLine { pass = "사진엔 안 나왔지만 잘 걸었어요. 원래 인턴은 안 나와요", fail = new[] { "플래시는 해가 없다니까요. 그걸로 넘어지는 것도 재능이에요", "눈부셔도 걸으라니까요. 회사는 원래 눈부셔요" } } },
        };
        const double InternSlow = 0.25;   // 막기 과제: 완벽 순간이 다가오면 시간을 ¼로 (효과음도 같이 느리게)
        double slowMo = 1;
        const string InternPref = "stairs_intern";

        InternState intern;
        public bool InInternship => intern != null;
        public int InternIndex => intern != null ? intern.i : -1;
        public string InternCard => intern?.card;
        public int InternTries => intern != null ? intern.tries : 0;
        public bool InternFailing => intern != null && intern.failAt.HasValue;
        public int InternCount => Intern.Length;
        public double SlowMo => slowMo;
        public string InternFailLine => intern?.failText?[0];
        public double RunTime => run != null ? run.time : 0;

        static (string name, string how) InternDemo(InternLesson L) { var d = Array.Find(Demos, x => x.id == L.id); return (L.name ?? d.name, L.how ?? d.how); }   // 이름 · 대처법은 장애물 보기와 같다 (평평한 바닥에 맞게 바꾼 것만 따로)

        public void StartInternship()
        {
            int i = Mathf.Clamp(PlayerPrefs.GetInt(InternPref, 0), 0, Intern.Length - 1);
            settingsOpen = false; CloseKeys(); runCount++;
            InternLessonStart(i, true, 0);
        }
        /// <summary>과제 i를 시작한다. card면 소개 카드부터 (다시 할 때는 바로).</summary>
        public void InternLessonStart(int i, bool card, int tries)
        {
            var L = Intern[i];
            var r = new RunSimulation(C, DemoSeed, GameMode.Intern);
            r.Stairs.Flat = true; if (L.tiles != null) r.Stairs.Tiles = L.tiles;   // 계단 없는 평평한 바닥. 계단 장애물 칸은 그 과제에 필요한 것만
            r.Sfx += Sfx; r.Log += m => { if (bot) Debug.Log("[stairs] " + m); };
            r.InternFail += InternFailed;
            r.internNpText = InternLines[L.id].np;
            run = r;
            r.steps = r.flatMin = InternAt; r.floor = 1; r.rankIdx = 0; r.facing = 1;
            r.SnapCamera();
            r.nextAttack = 1e9; r.nextFlash = 1e9; r.vanishPhase = L.vanishPhase ?? 0;
            r.time = L.t0;   // 젖은 계단: 시작하자마자 불꽃이 튀게 (기다리는 법을 꼭 겪도록)
            if (L.gazeT0.HasValue) r.gazeT0 = L.gazeT0;
            intern = new InternState { i = i, card = card ? "intro" : null, tries = tries };
            animState = ""; animStart = 0;
            screen = Screen.Play; focus = 0;
            if (!card) InternGo();
            PlayerPrefs.SetInt(InternPref, i); PlayerPrefs.Save();
            Debug.Log("[stairs] intern " + L.id + (card ? "" : " retry"));
        }
        void InternGo()
        {   // 소개 카드를 닫고 과제를 시작한다
            var L = Intern[intern.i];
            intern.card = null; focus = 0;
            if (L.threat.HasValue) { run.forceType = L.threat; run.nextAttack = run.time + 1.0; }
            if (L.flash.HasValue) run.nextFlash = L.flash.Value;
        }
        void InternFailed(string kind)
        {
            var I = intern;
            if (I == null || I.card != null || I.failAt.HasValue || I.doneAt.HasValue) return;
            I.failAt = run.time; I.tries++;
            string tip = Tips.TryGetValue(kind ?? "", out var a) ? a : Tips.TryGetValue(Intern[I.i].id, out var b) ? b : Tips["wrong"];
            var ln = InternLines[Intern[I.i].id];
            I.failText = new[] { ln.fail[(I.tries - 1) % ln.fail.Length], tip };   // 그 과제의 한마디 + 장애물 팁
            Debug.Log("[stairs] intern fail " + kind);
        }
        public void InternSkip()
        {
            screen = Screen.Play; focus = 0;
            if (intern.i + 1 < Intern.Length) InternLessonStart(intern.i + 1, true, 0); else InternDone();
        }
        void InternDone()
        {
            intern.card = "done"; focus = 0;
            PlayerPrefs.SetInt(InternPref, 0); PlayerPrefs.SetInt("stairs_intern_done", 1); PlayerPrefs.Save();
            Sfx("sfx_promote"); Debug.Log("[stairs] intern done");
        }
        Btn InternCardBtn()
        {
            var I = intern;
            if (I.card == "intro") return B("icard", "시작", 110, 134, 100, 16, InternGo, 8);
            if (I.card == "pass") return B("icard", "다음 과제", 110, 134, 100, 16, () => { if (I.i + 1 < Intern.Length) InternLessonStart(I.i + 1, true, 0); else InternDone(); }, 8);
            return B("icard", "로비로", 110, 134, 100, 16, () => { intern = null; run = null; screen = Screen.Lobby; focus = 0; }, 8);
        }
        public void PressInternCard() { if (intern?.card != null) InternCardBtn().fn(); }

        void InternTick()
        {
            var r = run; var I = intern; var L = Intern[I.i];
            if (r.forceType.HasValue && r.threats.Count > 0) { r.forceType = null; r.nextAttack = 1e9; I.spawned++; if (L.hp > 0) r.threats[r.threats.Count - 1].hp = L.hp; }   // 한 번에 하나씩
            if (I.failAt.HasValue) { if (r.time - I.failAt.Value >= 2.2) InternLessonStart(I.i, false, I.tries); return; }
            if (I.doneAt.HasValue)
            {
                if (r.time - I.doneAt.Value >= 0.6 && I.card == null) { I.card = "pass"; focus = 0; I.passText = InternLines[L.id].pass; Sfx("sfx_parry_perfect"); }
                return;
            }
            var gz = r.Gaze();
            if (gz.sweep) I.sawSweep = true;
            if (r.flashing) I.sawFlash = true;
            bool ok;
            if (L.threat.HasValue)
            {
                ok = (L.threat == ThreatType.Coffee ? r.internDodged : r.internPerfect) >= InternNeed && r.threats.Count == 0;
                if (!ok && r.threats.Count == 0 && !r.forceType.HasValue) { r.forceType = L.threat; r.nextAttack = r.time + 0.9; }   // 될 때까지 하나씩
            }
            else ok = r.steps >= InternAt + L.goal && !r.Stairs.IsWet(r.steps) && (!L.gazeT0.HasValue || (I.sawSweep && !gz.sweep)) && (!L.flash.HasValue || I.sawFlash);
            if (ok) { I.doneAt = r.time; Debug.Log("[stairs] intern pass " + L.id); }
        }

        /// <summary>가장 가까운 '완벽' 순간까지 남은 게임 시간 u (막을 쪽이 정해진 위협만, 웹 internSlowCue). 없으면 null.</summary>
        (double u, int side, ThreatType type)? InternSlowCue()
        {
            var r = run; (double u, int side, ThreatType type)? best = null;
            foreach (var p in r.threats)
            {
                if (p.done || !p.SideKnown) continue;
                double t;
                if (p.type == ThreatType.Chair) { var ch = r.ChairHitT(p); if (!ch.HasValue) continue; t = ch.Value.t; }
                else t = p.type == ThreatType.Envelope ? p.impactT + p.k * D(C.envelopeGap) : p.impactT;
                double u = t - D(C.parryWindow) / 2 - r.time;   // 이때 누르면 판정 창 한가운데 = 완벽
                if (u < -0.12 || u > 0.6) continue;
                if (!best.HasValue || u < best.Value.u) best = (u, p.side, p.type);
            }
            return best;
        }
        void DrawInternSlow()
        {   // 느린 시간: 푸른 빛, 오른쪽 위 표시, 막을 쪽으로 좁혀 드는 고리, 완벽 순간에 "지금!" (웹 drawInternSlow)
            var cue = InternSlowCue(); if (!cue.HasValue) return; var c = cue.Value;
            Rect(0, 37, W, H - 37, "#7FB0FF", 0.08);
            TxtO("느리게 ×¼", 314, 40, T(7, "right", bold: true, color: Hex("#7FB0FF")));
            double cx = PlayerScreenX(), cy = PLAYER_Y - 14; bool now = Math.Abs(c.u) <= D(C.parryPerfect);   // 고리는 플레이어 몸 한가운데에 (맞는 자리가 아니라)
            if (c.type == ThreatType.Coffee) { TxtO("보내세요!", cx, cy - 22, T(8, "center", "middle", true, Hex("#FF6A5E"))); return; }
            double rad = 3 + Math.Max(0, c.u) * 45; string col = now ? "#C8F06A" : "#E3B65C";
            for (int k = 0; k < 28; k++) { double a = k / 28.0 * Math.PI * 2; Rect(cx + Math.Cos(a) * rad - 0.5, cy + Math.Sin(a) * rad - 0.5, 1, 1, col); }
            for (int k = 0; k < 12; k++) { double a = k / 12.0 * Math.PI * 2; Rect(cx + Math.Cos(a) * 3 - 0.5, cy + Math.Sin(a) * 3 - 0.5, 1, 1, "#E8E6DF", 0.8); }
            if (now) TxtO(Tr("지금! ") + KT(c.side < 0 ? "{PL}" : "{PR}"), cx, cy - 22, T(9, "center", "middle", true, Hex("#C8F06A")));
        }
        string InternGoalText()
        {
            var r = run; var I = intern; var L = Intern[I.i];
            if (L.threat.HasValue) return L.threat == ThreatType.Coffee ? Tr("보낸 커피 ") + r.internDodged + "/" + InternNeed : Tr("완벽 막기 ") + r.internPerfect + "/" + InternNeed;
            if (L.gazeT0.HasValue && !I.sawSweep) return Tr("레이저가 지나갈 때까지 버티기");
            int left = Math.Max(0, InternAt + L.goal - r.steps);
            return L.flash.HasValue && !I.sawFlash ? Tr("플래시를 맞으며 ") + left + Tr("칸 더") : Tr("앞으로 ") + left + Tr("칸 더");
        }
        /// <summary>여러 줄로 (낱말 사이에서, 중국어는 글자 사이에서). s는 번역 전 원문.</summary>
        List<string> WrapTo(string s, float maxW, int size)
        {
            s = Tr(s);
            bool cjk = lang == "zh"; var parts = new List<string>();
            if (cjk) foreach (char c in s) parts.Add(c.ToString()); else parts.AddRange(s.Split(' '));
            var output = new List<string>(); string line = "";
            foreach (var w in parts)
            {
                string t = line.Length > 0 ? line + (cjk ? "" : " ") + w : w;
                if (line.Length > 0 && cv.Measure(t, TextSize(t, T(size)), false) > maxW) { output.Add(line); line = w; } else line = t;
            }
            if (line.Length > 0) output.Add(line);
            return output;
        }

        void DrawInternHud()
        {   // 장애물 보기처럼 위 띠: 과제 번호, 이름, 대처법, 남은 것
            var I = intern; var L = Intern[I.i]; var d = InternDemo(L);
            Rect(0, 0, W, 36, PalBg, 0.88); Rect(0, 36, W, 1, "#9AA0A8", 0.6);
            Txt(Tr("인턴십 ") + (I.i + 1) + "/" + Intern.Length, 6, 4, T(6, color: Hex("#9AA0A8")));
            Txt(d.name, 160, 4, MaxW(180, T(11, "center", bold: true, color: Hex("#E3B65C"))));
            Txt(InternGoalText(), 314, 4, MaxW(64, T(6, "right", color: Hex("#C8F06A"))));
            var how = WrapLines(KT(d.how), 308, T(6));
            for (int i = 0; i < how.Length; i++) Txt(how[i], 160, how.Length > 1 ? 18 + i * 8 : 22, MaxW(312, T(6, "center")));
            Txt("ESC · 메뉴", 6, 168, T(6, color: Hex("#6E737A"), shadow: false));
            DrawKeyCap(114, 158, 0, "arrow_left");
            DrawKeyCap(136, 158, 1, "arrow_right");
            DrawKeyCap(166, 158, 2, "shield_q");
            DrawKeyCap(188, 158, 3, "shield_e");
        }
        void DrawInternOverlay()
        {
            var I = intern; var L = Intern[I.i]; var d = InternDemo(L);
            if (slowMo < 1 && I.card == null) DrawInternSlow();
            if (I.failAt.HasValue && I.card == null)
            {   // 맞았다: 한마디 + 팁
                Rect(24, 52, 272, 34, PalBg, 0.92); FrameRect(24, 52, 272, 34, PalRed);
                Txt(I.failText[0], 160, 62, MaxW(262, T(8, "center", "middle", true, Hex("#FF8A7A"))));
                Txt(I.failText[1], 160, 76, MaxW(262, T(6, "center", "middle")));
            }
            if (I.card == null) return;
            Rect(0, 0, W, H, PalBg, 0.55);
            Rect(30, 40, 260, 116, PalBg, 0.97); FrameRect(30, 40, 260, 116, I.card == "intro" ? Hex("#E3B65C") : PalGreen);
            if (I.card == "intro")
            {
                Txt(Tr("인턴 과제 ") + (I.i + 1) + "/" + Intern.Length, 160, 45, T(6, "center", color: Hex("#9AA0A8")));
                Txt(d.name, 160, 54, MaxW(240, T(11, "center", bold: true, color: Hex("#E3B65C"))));
                var lines = WrapTo(L.intro, 236, 7); if (lines.Count > 4) lines.RemoveRange(4, lines.Count - 4);
                for (int i = 0; i < lines.Count; i++) Txt(lines[i], 160, 72 + i * 10, MaxW(244, T(7, "center")));
                var how = WrapTo(KT(d.how), 236, 6); if (how.Count > 2) how.RemoveRange(2, how.Count - 2);
                for (int i = 0; i < how.Count; i++) Txt(how[i], 160, 72 + lines.Count * 10 + 3 + i * 8, MaxW(244, T(6, "center", color: PalGreen)));
            }
            else if (I.card == "pass")
            {
                Txt("합격", 160, 58, MaxW(240, T(16, "center", "middle", true, Hex("#C8F06A"))));
                Txt(d.name, 160, 76, MaxW(240, T(7, "center", "middle", color: Hex("#9AA0A8"))));
                var p = WrapTo(I.passText, 236, 8);
                for (int i = 0; i < Math.Min(2, p.Count); i++) Txt(p[i], 160, 94 + i * 11, MaxW(244, T(8, "center", "middle")));
            }
            else
            {
                Txt("인턴 수료", 160, 60, MaxW(240, T(16, "center", "middle", true, Hex("#E3B65C"))));
                var p = WrapTo("축하해요. 수료증은 없어요. 정규직 전환은 업무 시작에서 직접 증명하세요", 236, 8);
                for (int i = 0; i < Math.Min(3, p.Count); i++) Txt(p[i], 160, 84 + i * 11, MaxW(244, T(8, "center", "middle")));
            }
            DrawButtons();
        }
    }
}
