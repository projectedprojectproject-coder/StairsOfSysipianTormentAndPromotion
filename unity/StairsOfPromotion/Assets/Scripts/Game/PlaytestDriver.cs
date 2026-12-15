// 자동 플레이테스트. 플레이어(또는 에디터)를 -stairsPlaytest <폴더> 로 실행했을 때만 켜진다 (-seed 1 과 같이 쓴다).
// 웹 판을 같은 순서로 찍는 Tools~/web_shots.py와 짝을 이룬다: 같은 seed, 같은 계단 수에서 찍어 화면을 맞대어 본다.
//   타이틀 → 설정 → 조작법 → 로비 → 보통 모드 봇(seed+0, 계단 20·70·180칸, 200칸에서 일시정지, 390·450칸) → 결과(승급) → 기록 공유
//   → 가만히 있는 판(seed+1) → 결과(구조조정) → 연습(seed+2) → 무한(seed+3, 25층)
// 로그의 오류·예외와 판 결과를 <폴더>/playtest_log.txt 에 남긴 뒤 끝낸다.
// 빌드: Stairs.EditorTools.StairsAssetImporter.BuildPlaytestPlayer (docs/UNITY_PORT.md 참고)
using System.Collections;
using System.IO;
using System.Text;
using Stairs.Core;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Stairs.Game
{
    public class PlaytestDriver : MonoBehaviour
    {
        string dir;
        readonly StringBuilder log = new StringBuilder();
        int errors, shots;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var a = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < a.Length - 1; i++)
                if (a[i] == "-stairsPlaytest") { new GameObject("PlaytestDriver").AddComponent<PlaytestDriver>().dir = a[i + 1]; return; }
        }

        void Awake()
        {
            Application.logMessageReceived += (msg, stack, type) =>
            {
                if (type == LogType.Error || type == LogType.Exception || type == LogType.Assert)
                {
                    errors++;
                    log.AppendLine("[" + type + "] " + msg + "\n" + stack);
                }
                else if (type == LogType.Warning) log.AppendLine("[Warning] " + msg);
            };
        }

        IEnumerator Start()
        {
            Directory.CreateDirectory(dir);
            var gc = FindFirstObjectByType<GameController>();
            if (!gc) { log.AppendLine("GameController 없음"); Finish(); yield break; }
            gc.ignoreInput = true;   // 플레이테스트 창에 눌린 키·마우스는 무시한다 (가만히 있는 판이 사람 입력으로 오르던 일)
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-stairsAudioCheck") >= 0)
            {   // 소리만 확인: 타이틀에서 0.5초마다 출력 크기와 소리별 재생 위치
                for (int i = 0; i < 8; i++) { yield return new WaitForSecondsRealtime(0.5f); Line(AudioReport(gc, "타이틀 " + (i + 1) * 0.5f + "s")); }
                gc.bot = true; gc.StartRun(GameMode.Normal);
                for (int i = 0; i < 4; i++) { yield return new WaitForSecondsRealtime(0.5f); Line(AudioReport(gc, "플레이 " + (i + 1) * 0.5f + "s")); }
                Finish(); yield break;
            }
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-stairsKeyCheck") >= 0) { yield return KeyCheck(gc); Finish(); yield break; }
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-stairsInternCheck") >= 0) { yield return InternCheck(gc); Finish(); yield break; }
            if (System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-stairsLangCheck") >= 0) { yield return LangCheck(gc); Finish(); yield break; }
            Line("screen " + Screen.width + "x" + Screen.height + ", catalog " + (gc.catalog ? "ok" : "없음") + ", font " + gc.FontName);
            // 컷신: 켤 때 인트로가 도는지 보고, 세 컷신의 정해진 순간을 멈춰 찍는다 (web_shots.py: ?cs=..&cst=..&csfreeze=1)
            yield return new WaitForSecondsRealtime(0.5f);
            Line("켤 때 컷신: " + (gc.CutsceneId ?? "없음") + " " + gc.CutsceneTime.ToString("0.0") + "s");
            foreach (var (id, t) in CsMoments)
            {
                gc.FreezeCutscene(id, t); yield return new WaitForSecondsRealtime(0.25f);
                yield return Shot("00_cs_" + id + "_" + t.ToString("00.0", System.Globalization.CultureInfo.InvariantCulture));
            }
            gc.SkipCutscene();   // → 타이틀
            yield return new WaitForSecondsRealtime(1.5f); yield return Shot("01_title");
            Line(AudioReport(gc, "타이틀"));
            gc.OpenSettings(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot("02_settings");
            gc.OpenHelp(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot("03_help");
            // 장애물 보기: 장면마다 보기 좋은 순간에 찍는다 (web_shots.py와 같은 순간)
            gc.OpenDemo("climb");
            for (int i = 0; i < DemoMoments.Length; i++)
            {
                yield return new WaitForSecondsRealtime(DemoMoments[i]); yield return Shot("03_demo_" + (i + 1).ToString("00"));
                gc.DemoNext(); yield return null;
            }
            gc.CloseDemo();
            gc.CloseHelp(); gc.CloseSettings();
            gc.GoLobby(); yield return new WaitForSecondsRealtime(0.5f); yield return Shot("04_lobby");
            gc.OpenSettings(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot("04_lobby_settings"); gc.CloseSettings();

            // 보통 모드: 봇이 100층까지 (seed+0)
            gc.bot = true; gc.StartRun(GameMode.Normal);
            yield return Steps(gc, 20); yield return Shot("05_play_steps20");
            Line(AudioReport(gc, "플레이"));
            yield return Steps(gc, 70); yield return Shot("06_play_steps70");
            yield return Steps(gc, 180); yield return Shot("07_play_steps180");
            yield return Steps(gc, 200); gc.PauseGame(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot("08_pause");
            gc.Resume();
            yield return Steps(gc, 390); yield return Shot("09_play_steps390");
            yield return Steps(gc, 450); yield return Shot("10_play_steps450");
            yield return Until(() => gc.screen == GameController.Screen.Result, 150);
            Line("보통 봇 판: " + Describe(gc.result));
            yield return new WaitForSecondsRealtime(0.25f); yield return Shot("11_result_promoted_stamp");
            yield return new WaitForSecondsRealtime(1.5f); yield return Shot("12_result_promoted");
            Line("기록 공유: " + (gc.ShareResult() ?? "실패"));
            yield return new WaitForSecondsRealtime(0.3f); yield return Shot("13_result_share_toast");

            // 지는 판: 아무것도 하지 않으면 하트가 다 떨어진다 (seed+1)
            gc.bot = false; gc.StartRun(GameMode.Normal);
            yield return Until(() => gc.screen == GameController.Screen.Result, 40);
            Line("가만히 있는 판: " + Describe(gc.result));
            yield return new WaitForSecondsRealtime(1.5f); yield return Shot("14_result_fired");
            gc.OpenSettings(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot("14_result_settings");
            gc.OpenDemo("climb"); yield return new WaitForSecondsRealtime(1.3f); yield return Shot("14_result_settings_demo"); gc.CloseDemo(); gc.CloseSettings();

            // 연습 모드(seed+2), 무한 모드(seed+3), 봇
            gc.bot = true; gc.StartRun(GameMode.Practice);
            yield return new WaitForSecondsRealtime(3f); yield return Shot("15_practice");
            Line("연습: 막음 " + gc.run.parries + " 맞음 " + gc.run.hits);
            gc.StartRun(GameMode.Endless);
            yield return Until(() => gc.run == null || gc.run.floor >= 25, 60);
            yield return Shot("16_endless_25F");
            Line("무한: " + gc.run.floor + "F 점수 " + gc.run.score + " 하트 " + gc.run.hearts);
            gc.QuitToLobby();
            yield return new WaitForSecondsRealtime(0.5f); yield return Shot("17_lobby_after_records");
            Line("기록: 최고 " + SaveData.BestFloor + "F, 점수 " + SaveData.BestScore + ", 무한 " + SaveData.BestEndless + "F");
            var sb = new StringBuilder("튼 효과음: ");
            foreach (var kv in gc.audioDirector.played) sb.Append(kv.Key).Append(' ').Append(kv.Value).Append(", ");
            Line(sb.ToString().TrimEnd(',', ' ') + " (" + gc.audioDirector.played.Count + "종)");
            Finish();
        }

        // 키 변경 확인: Input System에 눌린 키를 넣어 실제 입력 길(HandleKeys)로 바꾸고 오르고 막아 본다. 끝나면 원래 키로 되돌린다
        IEnumerator Press(Key k, float hold = 0.05f)
        {
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState(k)); yield return new WaitForSecondsRealtime(hold);
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState()); yield return new WaitForSecondsRealtime(0.05f);
        }
        void Check(string what, bool ok) { if (!ok) errors++; Line((ok ? "OK   " : "FAIL ") + what); }
        IEnumerator KeyCheck(GameController gc)
        {
            if (Keyboard.current == null) InputSystem.AddDevice<Keyboard>();
            string before = gc.KeysText;
            gc.SkipCutscene(); yield return null; gc.ignoreInput = false; gc.SetKeys("");
            Check("볼륨 50%로 시작", Mathf.Approximately(gc.audioDirector.vol, 0.5f));
            gc.OpenSettings(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot("k1_settings");
            gc.OpenKeys(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot("k2_keys");
            var want = new[] { Key.A, Key.D, Key.LeftShift, Key.Space, Key.P };
            for (int i = 0; i < want.Length; i++)
            {
                yield return Press(Key.Enter);                      // 고른 동작의 버튼 → 키를 기다린다
                if (i == 0) { yield return Press(Key.Tab); yield return Shot("k3_refused"); Check("Tab은 고를 수 없음", gc.KeysText.StartsWith("ArrowLeft")); }
                yield return Press(want[i]);
                yield return Press(Key.DownArrow);
            }
            Check("다섯 키 바꿈: " + gc.KeysText, gc.KeysText == "KeyA,KeyD,ShiftLeft,Space,KeyP");
            Check("저장됨", PlayerPrefs.GetString("stairs_keys") == gc.KeysText);
            yield return Shot("k4_changed");
            yield return Press(Key.Escape); yield return Press(Key.Escape);
            gc.OpenHelp(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot("k5_help"); gc.CloseHelp();
            gc.OpenDemo("clipboard"); yield return new WaitForSecondsRealtime(0.8f); yield return Shot("k6_demo"); gc.CloseDemo();
            gc.StartRun(GameMode.Endless); yield return new WaitForSecondsRealtime(0.2f);
            yield return Press(Key.LeftArrow); yield return Press(Key.RightArrow);
            Check("예전 화살표는 듣지 않음", gc.run.steps == 0 && gc.run.hearts == 3);
            yield return Press(gc.run.Stairs.DirAt(0) < 0 ? Key.A : Key.D); Check("새 키로 오름", gc.run.steps == 1 && gc.run.hearts == 3);
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState(Key.LeftShift)); yield return new WaitForSecondsRealtime(0.1f);
            Check("L Shift 누르는 동안 왼쪽 막기", gc.run.held[0] && !gc.run.held[1]); yield return Shot("k7_play");
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState(Key.Space)); yield return new WaitForSecondsRealtime(0.1f);
            Check("Space 누르는 동안 오른쪽 막기", !gc.run.held[0] && gc.run.held[1]);
            InputSystem.QueueStateEvent(Keyboard.current, new KeyboardState()); yield return new WaitForSecondsRealtime(0.1f);
            Check("떼면 꺼짐", !gc.run.held[0] && !gc.run.held[1]);
            yield return Press(Key.P); Check("P로 일시정지", gc.screen == GameController.Screen.Pause);
            yield return Press(Key.P); Check("P로 계속", gc.screen == GameController.Screen.Play);
            yield return Press(Key.Escape); Check("ESC도 일시정지", gc.screen == GameController.Screen.Pause);
            gc.ignoreInput = true; gc.SetKeys(before);
            PlayerPrefs.SetString("stairs_keys", gc.KeysText); PlayerPrefs.Save();
        }

        // 인턴십 확인: 봇이 과제 20개를 처음부터 끝까지 (카드는 누른다), 그다음 일부러 맞아서 다시 하기, 건너뛰기, 이어 하기를 세 언어로 찍는다.
        // 끝나면 저장된 과제 번호를 되돌린다
        IEnumerator InternCheck(GameController gc)
        {
            int saved = PlayerPrefs.GetInt("stairs_intern", 0);
            gc.SkipCutscene(); gc.SetLang("ko");
            PlayerPrefs.SetInt("stairs_intern", 0); gc.bot = true; gc.StartInternship();
            var passed = new System.Collections.Generic.List<int>(); int fails = 0, lastFailing = -1, slowFrames = 0, slowPeriods = 0; double slowGame = 0, slowReal = 0; bool wasSlow = false;
            float t0 = Time.realtimeSinceStartup;
            while (gc.InInternship && Time.realtimeSinceStartup - t0 < 240)
            {
                if (gc.SlowMo < 1) { slowFrames++; slowReal += Time.unscaledDeltaTime; if (!wasSlow) slowPeriods++; }
                wasSlow = gc.SlowMo < 1;
                if (gc.InternFailing && lastFailing != gc.InternIndex) { fails++; lastFailing = gc.InternIndex; Line("봇이 맞음: 과제 " + (gc.InternIndex + 1)); }
                if (gc.InternCard == "pass") { passed.Add(gc.InternIndex); lastFailing = -1; gc.PressInternCard(); }
                else if (gc.InternCard == "intro") gc.PressInternCard();
                else if (gc.InternCard == "done") { gc.PressInternCard(); break; }
                yield return null;
            }
            Check("막기 과제에서 느린 시간이 켜짐 (" + slowFrames + "프레임, " + slowReal.ToString("0.0") + "초)", slowFrames > 30);
            Check("느린 구간은 막기 과제마다 한 번, 커피는 없음 (" + slowPeriods + "번)", slowPeriods == 11);
            Check("봇이 과제 " + passed.Count + "/" + gc.InternCount + " 통과, 맞은 적 " + fails + "번, 끝나고 " + gc.screen, passed.Count == gc.InternCount && gc.screen == GameController.Screen.Lobby);
            gc.bot = false;
            foreach (var l in new[] { "ko", "en", "zh" })
            {
                gc.SetLang(l);
                gc.GoLobby(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot(l + "_i0_lobby");
                gc.InternLessonStart(1, true, 0); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_i1_card");
                gc.PressInternCard(); yield return Until(() => gc.InternFailing, 15);   // 가만히 있으면 결재판에 맞는다
                yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_i2_fail");
                Check(l + ": 가만히 있으면 맞고 그 과제의 한마디 (" + gc.InternFailLine + ")", gc.InternFailing && gc.InternTries == 1 && gc.InternFailLine == "결재판이 얼굴로 결재했네요");
                yield return Until(() => !gc.InternFailing, 5);
                Check(l + ": 같은 과제를 다시 (카드 없이)", gc.InternIndex == 1 && gc.InternCard == null && gc.InternTries == 1);
                yield return new WaitForSecondsRealtime(0.4f); yield return Shot(l + "_i3_hud");
                gc.PauseGame(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_i4_pause");
                gc.InternSkip(); Check(l + ": 건너뛰기 → 과제 3 카드", gc.InternIndex == 2 && gc.InternCard == "intro");
                foreach (int i in new[] { 12, 16, 18 }) { gc.InternLessonStart(i, true, 0); yield return new WaitForSecondsRealtime(0.15f); yield return Shot(l + "_i5_card_" + (i + 1)); }
                gc.InternLessonStart(16, true, 0); gc.PressInternCard(); yield return new WaitForSecondsRealtime(0.7f); yield return Shot(l + "_i6_wet");
                gc.InternLessonStart(19, true, 0); gc.InternSkip(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_i7_done");
                Check(l + ": 마지막 과제 뒤 수료 카드", gc.InternCard == "done");
                gc.PressInternCard(); Check(l + ": 수료 → 로비", gc.screen == GameController.Screen.Lobby && !gc.InInternship);
            }
            PlayerPrefs.SetInt("stairs_intern", 5); gc.StartInternship(); Check("이어 하기: 저장된 과제 6부터", gc.InternIndex == 5);
            gc.QuitToLobby(); gc.SetLang("ko");
            PlayerPrefs.SetInt("stairs_intern", saved); PlayerPrefs.Save();
        }

        // 언어 확인: 세 언어로 화면마다 찍고, 언어 버튼이 설정 옆 어디서나 듣는지 눌러 본다. 끝나면 저장된 언어를 되돌린다
        IEnumerator LangCheck(GameController gc)
        {
            string saved = PlayerPrefs.GetString("stairs_lang", "");
            gc.SkipCutscene();
            foreach (var l in new[] { "ko", "en", "zh" })
            {
                gc.SetLang(l);
                foreach (var (id, t) in CsMoments) { gc.FreezeCutscene(id, t); yield return new WaitForSecondsRealtime(0.15f); yield return Shot(l + "_cs_" + id + "_" + t.ToString("00.0", System.Globalization.CultureInfo.InvariantCulture)); }
                gc.SkipCutscene(); gc.SkipCutscene(); gc.GoTitle(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot(l + "_01_title");
                gc.OpenSettings(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_02_settings");
                gc.OpenKeys(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_03_keys"); gc.CloseKeys();
                gc.OpenHelp(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_04_help"); gc.CloseHelp(); gc.CloseSettings();
                gc.OpenDemo("climb"); for (int i = 0; i < DemoMoments.Length; i++) { yield return new WaitForSecondsRealtime(0.6f); yield return Shot(l + "_05_demo_" + (i + 1).ToString("00")); gc.DemoNext(); yield return null; }
                gc.CloseDemo(); gc.GoLobby(); yield return new WaitForSecondsRealtime(0.3f); yield return Shot(l + "_06_lobby");
                gc.StartRun(GameMode.Practice); yield return new WaitForSecondsRealtime(1.5f); yield return Shot(l + "_07_practice");
                gc.bot = true; gc.StartRun(GameMode.Endless); yield return Until(() => gc.run == null || gc.run.Ended || gc.run.floor >= 2, 20); yield return Shot(l + "_08_float"); gc.PauseGame(); yield return new WaitForSecondsRealtime(0.2f); yield return Shot(l + "_09_pause"); gc.bot = false;
                foreach (bool promo in new[] { false, true }) { gc.ShowSampleResult(promo); yield return new WaitForSecondsRealtime(1.6f); yield return Shot(l + (promo ? "_11_promoted" : "_10_fired")); }
                gc.QuitToLobby();
            }
            gc.SetLang("ko"); gc.GoTitle();
            foreach (var where in new[] { "title", "settings", "lobby", "pause", "result" })
            {
                if (where == "settings") gc.OpenSettings(); else if (where == "lobby") { gc.CloseSettings(); gc.GoLobby(); }
                else if (where == "pause") { gc.StartRun(GameMode.Practice); gc.PauseGame(); } else if (where == "result") gc.ShowSampleResult(false);
                string a = gc.Lang, b, c, d; gc.PressButton("lang"); b = gc.Lang; gc.PressButton("lang"); c = gc.Lang; gc.PressButton("lang"); d = gc.Lang;
                Check("언어 버튼 (" + where + "): " + a + " → " + b + " → " + c + " → " + d + ", 저장 " + PlayerPrefs.GetString("stairs_lang"), a == "ko" && b == "en" && c == "zh" && d == "ko" && PlayerPrefs.GetString("stairs_lang") == d);
            }
            if (saved == "") PlayerPrefs.DeleteKey("stairs_lang"); else PlayerPrefs.SetString("stairs_lang", saved);
            PlayerPrefs.Save();
        }

        // 소리 확인: 출력 장치, 울리는 반복 소리, Unity가 실제로 내보내는 소리의 크기(RMS, 0이면 무음)
        static string AudioReport(GameController gc, string where)
        {
            var cfg = AudioSettings.GetConfiguration();
            float[] buf = new float[1024]; AudioListener.GetOutputData(buf, 0);
            double sum = 0; foreach (var v in buf) sum += v * v;
            var listener = FindFirstObjectByType<AudioListener>();
            return "소리(" + where + "): 출력 " + AudioSettings.outputSampleRate + "Hz " + cfg.speakerMode + ", 리스너 " + (listener ? "있음" : "없음")
                + ", 음소거 " + (gc.audioDirector && gc.audioDirector.muted) + ", 반복 " + (gc.audioDirector ? gc.audioDirector.Describe() : "-")
                + ", 출력 RMS " + System.Math.Sqrt(sum / buf.Length).ToString("0.0000");
        }

        // 장면마다 보기 좋은 순간 (초). 순서는 GameController.Demos, web_shots.py와 같다
        static readonly (string, double)[] CsMoments =
        {
            ("intro", 1.5), ("intro", 5.5), ("intro", 8.0), ("intro", 10.0), ("intro", 16.0), ("intro", 19.0),
            ("runstart", 1.0), ("runstart", 3.8), ("runstart", 5.7),
            ("ending", 1.5), ("ending", 4.6), ("ending", 7.0), ("ending", 7.6), ("ending", 9.6), ("ending", 12.5), ("ending", 14.6), ("ending", 16.5),
        };
        static readonly float[] DemoMoments = { 1.3f, 1.45f, 1.9f, 1.5f, 1.55f, 1.5f, 1.5f, 1.9f, 1.5f, 2.1f, 1.85f, 1.9f, 1.4f, 1.55f, 1.3f, 1.2f, 1.3f, 2.2f, 1.6f, 1.6f, 2.1f, 1.0f, 1.65f, 0.85f };

        IEnumerator Steps(GameController gc, int n) => Until(() => gc.run == null || gc.run.Ended || gc.run.steps >= n, 90);

        static string Describe(RunResult r) => r == null ? "결과 없음" : (r.promoted ? "승급" : "구조조정") + " " + r.cause + " " + r.floor + "F 점수 " + r.score + " 콤보 " + r.maxCombo + " ×" + r.maxMult + " tip " + r.tip + (r.newBest ? " NEW" : "");

        IEnumerator Until(System.Func<bool> cond, float timeoutRealSeconds)
        {
            float t0 = Time.realtimeSinceStartup;
            while (!cond())
            {
                if (Time.realtimeSinceStartup - t0 > timeoutRealSeconds) { Line("시간 초과: 조건을 " + timeoutRealSeconds + "초 동안 못 만남"); yield break; }
                yield return null;
            }
        }

        IEnumerator Shot(string name)
        {
            yield return new WaitForEndOfFrame();
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(dir, name + ".png"), tex.EncodeToPNG());
            Destroy(tex);
            shots++;
        }

        void Line(string s) { log.AppendLine(s); Debug.Log("[playtest] " + s); }

        void Finish()
        {
            log.Insert(0, "스크린샷 " + shots + "장, 오류 " + errors + "개\n");
            File.WriteAllText(Path.Combine(dir, "playtest_log.txt"), log.ToString(), Encoding.UTF8);
            Application.Quit(errors > 0 ? 2 : 0);
        }
    }
}
