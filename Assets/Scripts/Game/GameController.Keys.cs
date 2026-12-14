// 조작 키 바꾸기 (웹 KEYS/bindKey/drawKeys를 옮긴 것). 설정 › 키 변경에서 바꾸고 PlayerPrefs(stairs_keys)에 남는다.
// 키 이름은 웹과 같은 code 문자열(ArrowLeft, KeyQ, Space…)로 다룬다. ESC는 늘 일시정지·뒤로이고 다른 동작에 줄 수 없다.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Stairs.Game
{
    public partial class GameController
    {
        static readonly string[] KeyActions = { "stepL", "stepR", "parryL", "parryR", "pause" };
        static readonly string[] KeyActionNames = { "왼쪽 오르기", "오른쪽 오르기", "왼쪽 패링", "오른쪽 패링", "게임 멈추기" };
        static readonly string[] KeyDefaults = { "ArrowLeft", "ArrowRight", "KeyQ", "KeyE", "Escape" };
        const int StepL = 0, StepR = 1, ParryL = 2, ParryR = 3, PauseKey = 4;
        const string KeysPref = "stairs_keys";

        // code → (Input System 키, 화면에 보이는 이름). 여기 없는 키(Ctrl·Alt·F1~F12·Tab 등)는 고를 수 없다 (웹과 같다)
        static readonly Dictionary<string, (Key key, string name)> KeyTable = MakeKeyTable();
        static readonly Dictionary<Key, string> CodeOf = KeyTable.ToDictionary(k => k.Value.key, k => k.Key);
        static Dictionary<string, (Key, string)> MakeKeyTable()
        {
            var t = new Dictionary<string, (Key, string)>
            {
                { "ArrowLeft", (Key.LeftArrow, "←") }, { "ArrowRight", (Key.RightArrow, "→") }, { "ArrowUp", (Key.UpArrow, "↑") }, { "ArrowDown", (Key.DownArrow, "↓") },
                { "Escape", (Key.Escape, "ESC") }, { "Space", (Key.Space, "Space") }, { "Enter", (Key.Enter, "Enter") }, { "NumpadEnter", (Key.NumpadEnter, "N Enter") },
                { "Backspace", (Key.Backspace, "Back") }, { "ShiftLeft", (Key.LeftShift, "L Shift") }, { "ShiftRight", (Key.RightShift, "R Shift") },
                { "Comma", (Key.Comma, ",") }, { "Period", (Key.Period, ".") }, { "Slash", (Key.Slash, "/") }, { "Semicolon", (Key.Semicolon, ";") }, { "Quote", (Key.Quote, "'") },
                { "BracketLeft", (Key.LeftBracket, "[") }, { "BracketRight", (Key.RightBracket, "]") }, { "Backslash", (Key.Backslash, "\\") },
                { "Minus", (Key.Minus, "-") }, { "Equal", (Key.Equals, "=") }, { "Backquote", (Key.Backquote, "`") },
                { "NumpadAdd", (Key.NumpadPlus, "N+") }, { "NumpadSubtract", (Key.NumpadMinus, "N-") }, { "NumpadMultiply", (Key.NumpadMultiply, "N*") },
                { "NumpadDivide", (Key.NumpadDivide, "N/") }, { "NumpadDecimal", (Key.NumpadPeriod, "N.") },
                { "Insert", (Key.Insert, "Ins") }, { "Delete", (Key.Delete, "Del") }, { "Home", (Key.Home, "Home") }, { "End", (Key.End, "End") },
                { "PageUp", (Key.PageUp, "PgUp") }, { "PageDown", (Key.PageDown, "PgDn") },
            };
            for (char c = 'A'; c <= 'Z'; c++) t["Key" + c] = ((Key)Enum.Parse(typeof(Key), c.ToString()), c.ToString());
            for (int i = 0; i <= 9; i++)
            {
                t["Digit" + i] = ((Key)Enum.Parse(typeof(Key), "Digit" + i), i.ToString());
                t["Numpad" + i] = ((Key)Enum.Parse(typeof(Key), "Numpad" + i), "N" + i);
            }
            return t;
        }
        static string KeyName(string code) => KeyTable[code].name;

        string[] keys = (string[])KeyDefaults.Clone();
        bool keysOpen; int keyWait = -1; string keyNote = "";   // 키 변경 창, 새 키를 기다리는 동작(-1 없음), 안내 한 줄

        /// <summary>지금 키 (자동 점검과 저장용): "ArrowLeft,ArrowRight,KeyQ,KeyE,Escape" 꼴.</summary>
        public string KeysText => string.Join(",", keys);
        public void SetKeys(string s)
        {
            var v = (s ?? "").Split(',');
            bool ok = v.Length == keys.Length && v.Distinct().Count() == v.Length && v.All(KeyTable.ContainsKey) && Array.IndexOf(v, "Escape", 0, PauseKey) < 0;
            keys = ok ? v : (string[])KeyDefaults.Clone();
        }
        void LoadKeys() => SetKeys(PlayerPrefs.GetString(KeysPref, ""));
        void SaveKeys()
        {
            if (run != null) run.held[0] = run.held[1] = false;
            PlayerPrefs.SetString(KeysPref, KeysText); PlayerPrefs.Save();
        }
        public void OpenKeys() { keysOpen = true; keyWait = -1; keyNote = ""; focus = 0; }
        public void CloseKeys() { keysOpen = false; keyWait = -1; focus = 0; }

        void BindKey(string c)
        {   // 이미 쓰는 키를 고르면 두 동작의 키를 서로 바꾼다
            int a = keyWait; keyNote = "";
            if (c == "Escape") { keyWait = -1; if (a == PauseKey) { keys[a] = c; SaveKeys(); } return; }
            if (!KeyTable.ContainsKey(c)) { keyNote = "쓸 수 없는 키예요. 다른 키를 눌러 주세요"; return; }
            int other = Array.IndexOf(keys, c);
            if (other == a) other = -1;
            if (other >= 0 && keys[a] == "Escape") { keyNote = "이미 쓰고 있는 키예요. 다른 키를 눌러 주세요"; return; }
            if (other >= 0) keys[other] = keys[a];
            keys[a] = c; keyWait = -1; SaveKeys(); Sfx("sfx_click");
        }

        List<Btn> KeyButtons()
        {
            var bs = new List<Btn>();
            for (int i = 0; i < KeyActions.Length; i++)
            {
                int a = i;
                bs.Add(B("key_" + KeyActions[a], keyWait == a ? "키를 누르세요…" : KeyName(keys[a]), 160, 36 + a * 17, 98, 14, () => { keyWait = a; keyNote = ""; }));
            }
            bs.Add(B("kreset", "기본 키로", 62, 144, 94, 16, () => { keys = (string[])KeyDefaults.Clone(); keyWait = -1; keyNote = ""; SaveKeys(); }));
            bs.Add(B("kclose", "닫기", 164, 144, 94, 16, CloseKeys));
            return bs;
        }

        bool KeyHeld(Keyboard kb, int action) => kb[KeyTable[keys[action]].key].isPressed;

        /// <summary>글 속의 {L} {R} {PL} {PR} {P}를 지금 키 이름으로 (웹 KT).</summary>
        string KT(string s) => s.Replace("{L}", KeyName(keys[StepL])).Replace("{R}", KeyName(keys[StepR])).Replace("{PL}", KeyName(keys[ParryL]))
                                .Replace("{PR}", KeyName(keys[ParryR])).Replace("{P}", KeyName(keys[PauseKey]));

        /// <summary>너비 fit 안에 들어가게 가로로 줄여 쓴다 (웹 txt의 fit = fillText maxWidth).</summary>
        void TxtFit(string s, double x, double y, TO o, float fit)
        {
            float w = cv.Measure(s, o.size > 0 ? o.size : 8, o.bold);
            if (w <= fit) { Txt(s, x, y, o); return; }
            cv.Save(); cv.Translate(JsRound(x), 0); cv.Scale(fit / w, 1);
            Txt(s, 0, y, o);
            cv.Restore();
        }

        void DrawKeys()
        {   // 키 변경 창 (웹 drawKeys)
            Rect(0, 0, W, H, PalBg, 0.6);
            Rect(50, 14, 220, 152, PalBg, 0.97); FrameRect(50, 14, 220, 152, PalGray);
            Txt("키 변경", 160, 19, T(10, "center", bold: true));
            for (int i = 0; i < KeyActions.Length; i++) Txt(KeyActionNames[i], 62, 39 + i * 17, T(8, color: keyWait == i ? PalGreen : PalText));
            Txt(keyNote != "" ? keyNote : keyWait >= 0 ? "새 키를 누르세요 · ESC 취소" : "바꿀 동작을 고르고 새 키를 누르세요", 160, 124, T(6, "center", color: keyNote != "" ? Hex("#FF8A7A") : PalGreen));
            Txt("같은 키를 고르면 서로 바뀌어요 · ESC는 늘 일시정지", 160, 133, T(6, "center", color: Hex("#9AA0A8")));
            DrawButtons();
        }

        void DrawKeyCap(double x, double y, int idx, string iconName)
        {
            string key = KeyName(keys[idx]);
            bool changed = keys[idx] != KeyDefaults[idx];
            bool lit = time < padUntil[idx] || (idx >= 2 && demo == null && screen == Screen.Play && run != null && run.held[idx - 2]);   // 누르고 있는 막기 키도 켠다
            Rect(x - 1, y - 1, 20, 20, "#121317", 0.92);                       // 컨셉 키 아이콘: 짙은 바깥 테두리
            Rect(x, y, 18, 18, lit ? PalGreen : Hex("#2B2E35"));
            FrameRect(x + 1, y + 1, 16, 16, lit ? PalText : Hex("#C9CCD1"));    // 밝은 안쪽 테두리
            if (changed)
            {   // 바꾼 키: 버튼 가운데에 새 키 이름을 크게, 아래 딱지에는 하는 일 (그림에는 처음 키가 그려져 있어 쓰지 않는다)
                var ink = lit ? PalBg : PalText; var w = key.Split(' ');
                if (w.Length > 1) { TxtFit(w[0], x + 9, y + 5, T(5, "center", "middle", true, ink, false), 13); TxtFit(w[1], x + 9, y + 10, T(5, "center", "middle", true, ink, false), 13); }   // L Shift 등은 두 줄
                else TxtFit(key, x + 9, y + 8, T(key.Length > 2 ? 6 : 9, "center", "middle", true, ink, false), 13);
                Rect(x, y + 13, 18, 7, "#121317"); Rect(x + 1, y + 14, 16, 5, "#C24A64");
                if (idx < 2) for (int k = 0; k < 3; k++) Rect(x + (idx == 1 ? 10 - k : 7 + k), y + 16 - k, 1, 1 + 2 * k, "#FFFFFF");   // 오르기: 화살촉
                else TxtFit("막기", x + 9, y + 17, T(5, "center", "middle", true, Hex("#FFFFFF"), false), 15);
                return;
            }
            bool ok = DrawSprite("hud_icons", "default", iconName, time, x + 3, y + 3, new SO { anchor = "tl", dw = 12, dh = 12, nofb = true });
            if (!ok) Txt(key, x + 9, y + 9, T(9, "center", "middle", true, lit ? PalBg : PalText, false));
            Rect(x + 12, y + 12, 9, 8, "#121317"); Rect(x + 13, y + 13, 7, 6, "#C24A64");   // 오른쪽 아래 빨간 딱지: 키 이름
            Txt(key, x + 16.5, y + 16, T(5, "center", "middle", true, Hex("#FFFFFF"), false));
        }
    }
}
