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
            public double? failAt, doneAt; public string[] failText; public string passText = ""; public bool sawSweep, sawFlash;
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
        static readonly string[] InternPass = { "오, 해냈네요. 기대를 안 해서 더 놀랍네요", "합격이에요. 축하는 따로 안 해 드려요", "잘했어요. 정규직 전환이랑은 상관없지만요",
            "이 정도는 다들 해요. 그래도 해냈으니 다음 거요", "통과. 커피는 셀프예요", "좋아요. 이걸 칭찬으로 듣진 마세요" };
        static readonly string[] InternFail = { "다시요. 다들 한 번에 하던데", "괜찮아요, 인턴이잖아요. 아직은요", "그걸 맞네요. 신기하다", "방금 건 못 본 걸로 할게요. 한 번만요",
            "다시 해 보세요. 어차피 무급이라 시간은 많잖아요", "설명 읽으셨죠? 읽기만 하셨구나", "인사팀엔 말 안 할게요. 아마도요" };
        const string InternPref = "stairs_intern";

        InternState intern;
        public bool InInternship => intern != null;
        public int InternIndex => intern != null ? intern.i : -1;
        public string InternCard => intern?.card;
        public int InternTries => intern != null ? intern.tries : 0;
        public bool InternFailing => intern != null && intern.failAt.HasValue;
        public int InternCount => Intern.Length;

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
            I.failText = new[] { InternFail[(I.i * 3 + I.tries) % InternFail.Length], tip };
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
                if (r.time - I.doneAt.Value >= 0.6 && I.card == null) { I.card = "pass"; focus = 0; I.passText = InternPass[(I.i + I.tries) % InternPass.Length]; Sfx("sfx_parry_perfect"); }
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
