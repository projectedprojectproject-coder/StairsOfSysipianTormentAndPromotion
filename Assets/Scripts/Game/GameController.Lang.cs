// 언어 (한국어 · English · 中文). 웹의 LANG/T/RN/cycleLang/wrapLines를 옮겼다. 글자는 한국어 원문을 열쇠로 Translations에서 찾아 바꾼다.
// 게임 규칙·상태 값(직급 이름 등)은 그대로 한국어다. 고른 언어는 PlayerPrefs(stairs_lang)에 남는다.
// 명령줄: -lang ko|en|zh (저장된 언어보다 먼저). 처음에는 컴퓨터 언어를 따르고, 봇·자동 플레이테스트는 한국어.
using System;
using System.Linq;
using UnityEngine;

namespace Stairs.Game
{
    public partial class GameController
    {
        static readonly string[] Langs = { "ko", "en", "zh" };
        const string LangPref = "stairs_lang";
        string lang = "ko";
        Font fontRegular, fontBoldFile, fontZh;   // 중국어는 함께 넣은 Noto Sans KR에 없는 글자가 많아 컴퓨터의 중국어 글꼴을 쓴다

        public string Lang => lang;
        static string LangLabel(string l) => l == "en" ? "EN" : l == "zh" ? "中" : "한";

        void InitLang()
        {
            var a = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(a, "-lang");
            string arg = i >= 0 && i + 1 < a.Length ? a[i + 1] : "", saved = PlayerPrefs.GetString(LangPref, "");
            var sys = Application.systemLanguage;
            SetLang(Langs.Contains(arg) ? arg
                  : bot || a.Contains("-stairsPlaytest") ? "ko"
                  : Langs.Contains(saved) ? saved
                  : sys == SystemLanguage.Korean ? "ko"
                  : sys == SystemLanguage.Chinese || sys == SystemLanguage.ChineseSimplified || sys == SystemLanguage.ChineseTraditional ? "zh" : "en");
        }
        /// <summary>언어를 바꾼다 (저장하지 않는다).</summary>
        public void SetLang(string l)
        {
            lang = l;
            if (l == "zh" && !fontZh) fontZh = Font.CreateDynamicFontFromOSFont(new[] { "Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC", "PingFang SC", "SimHei" }, 16);
            if (l == "zh" && fontZh) cv.SetFonts(fontZh, null); else cv.SetFonts(fontRegular, fontBoldFile);
        }
        void CycleLang()
        {
            SetLang(Langs[(Array.IndexOf(Langs, lang) + 1) % Langs.Length]);
            PlayerPrefs.SetString(LangPref, lang); PlayerPrefs.Save();
            Debug.Log("[stairs] lang " + lang);
        }
        /// <summary>언어 버튼: 언제나 설정 버튼 옆. 글자는 지금 언어.</summary>
        Btn LangBtn(float x, float y, float w, float h) { var b = B("lang", LangLabel(lang), x, y, w, h, CycleLang, 7); b.lang = true; return b; }

        string Tr(string s)
        {
            if (lang == "ko" || string.IsNullOrEmpty(s)) return s;
            return (lang == "zh" ? Translations.Zh : Translations.En).TryGetValue(s, out var v) ? v : s;
        }
        string RN(int i) => Tr(C.rankNames[i]);   // 화면에 보이는 직급 이름
        /// <summary>규칙(Core)이 한국어로 만든 떠오르는 글자: "5F · 하트 +1", "승급! 사원 → 대리" 는 조각마다 바꾼다.</summary>
        string TrFloat(string s)
        {
            const string up = "승급! ", heart = "F · 하트 +1";
            if (lang == "ko") return s;
            if (s.StartsWith(up)) return Tr(up) + string.Join(" → ", s.Substring(up.Length).Split(new[] { " → " }, StringSplitOptions.None).Select(Tr));
            if (s.EndsWith(heart)) return s.Substring(0, s.Length - heart.Length) + Tr(heart);
            return Tr(s);
        }

        static bool HasHan(string s) { foreach (char c in s) if (c >= '\u3400' && c <= '\u9fff') return true; return false; }
        int TextSize(string s, TO o) { int z = o.size > 0 ? o.size : 8; return lang == "zh" && HasHan(s) ? Math.Max(6, z) : z; }   // 중국어는 6px 아래로는 읽히지 않는다

        /// <summary>영어·중국어 긴 줄을 두 줄로 (한국어는 한 줄 그대로). s는 이미 번역된 글.</summary>
        string[] WrapLines(string s, float maxW, TO o)
        {
            if (lang == "ko" || cv.Measure(s, TextSize(s, o), o.bold) <= maxW) return new[] { s };
            int best = -1; double mid = s.Length / 2.0;
            for (int i = 1; i < s.Length - 1; i++)
            {
                bool ok = lang == "zh" ? "，。、；：！？） ·".IndexOf(s[i - 1]) >= 0 || s[i] == '·' || s[i] == ' ' : s[i] == ' ';
                if (ok && (best < 0 || Math.Abs(i - mid) < Math.Abs(best - mid))) best = i;
            }
            if (best < 0) best = (int)Math.Round(mid);
            return new[] { s.Substring(0, best).Trim(), s.Substring(best).Trim() };
        }
    }
}
