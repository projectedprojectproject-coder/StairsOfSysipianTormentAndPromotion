"""사람 검토 화면 (디자인 루프의 Human in the loop).

page_html  에이전트 서버의 GET /review — 시트마다 동작을 실제 빠르기로 움직여 보여 주고(캔버스), 배경, 소리(재생 단추),
           QA 문제(Sprite QA · Animation QA · Sounds QA · Designer QA 규칙)를 [스프라이트]·[애니메이션]·[사운드]로 나눠 보여 준다.
form_html  n8n 사람 검토 양식(Wait 노드)의 html 칸에 넣는 요약 — 판정, 문제 수, 시트 미리보기, 검토 화면 링크.
           (n8n 양식은 스크립트를 막으므로 움직이는 미리보기와 소리는 검토 화면에서 본다)
"""
from __future__ import annotations

import html
import json

TAGS = [("[스프라이트]", "스프라이트"), ("[애니메이션]", "애니메이션"), ("[사운드]", "사운드")]


def _manifest(paths) -> dict:
    p = paths.design_out / "design_manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _group(issues: list) -> dict:
    g = {name: [] for _, name in TAGS}; g["공통 규칙"] = []
    for i in issues:
        name = next((n for t, n in TAGS if t in i.get("asset", "")), "공통 규칙")
        g[name].append(i)
    return g


def thumb_png(paths, aid: str) -> bytes | None:
    """시트의 첫 변형에서 동작마다 첫 프레임을 이어 붙인 미리보기(2배) PNG — 서버의 GET /thumb/<시트>.png"""
    m = _manifest(paths).get("sprites", {}).get(aid)
    if not m:
        return None
    import base64
    return base64.b64decode(_thumb(paths, m).split(",", 1)[1])


def _thumb(paths, m: dict) -> str:
    """시트 미리보기를 data: 주소로 (검토 화면·시험용)"""
    import base64
    import io
    from PIL import Image
    try:
        sheet = Image.open(paths.design_out / m["file"]).convert("RGBA")
    except OSError:
        return ""
    fw, fh = m["frame_w"], m["frame_h"]
    cols = [a["frames"][0] for a in m.get("animations", {}).values() if a.get("frames")][:10]
    strip = Image.new("RGBA", (fw * len(cols) or fw, fh), (42, 44, 49, 255))
    for i, c in enumerate(cols):
        fr = sheet.crop((c * fw, 0, (c + 1) * fw, fh)); strip.paste(fr, (i * fw, 0), fr)
    strip = strip.resize((strip.width * 2, strip.height * 2), Image.NEAREST)
    buf = io.BytesIO(); strip.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def form_html(paths, base: str, d: dict) -> str:
    man = _manifest(paths)
    g = _group(d.get("issues", []))
    rows = "".join(f"<li><b>{html.escape(k)}</b>: {len(v)}개</li>" for k, v in g.items())
    thumbs = "".join(f'<img src="{base}/thumb/{html.escape(aid)}.png" alt="{html.escape(aid)}" title="{html.escape(aid)}" height="{m["frame_h"] * 2}">'
                     for aid, m in man.get("sprites", {}).items())   # n8n 양식은 data: 그림을 지우므로 서버 주소로
    top = "".join(f"<li>[{html.escape(i['severity'])}] {html.escape(i['asset'])}: {html.escape(i['problem'][:140])}</li>"
                  for i in d.get("issues", [])[:8])
    return (f"<p><b>{d.get('round', 1)}번째 결과</b> — Designer QA 판정 <b>{html.escape(str(d.get('verdict')))}</b>, "
            f"문제 {len(d.get('issues', []))}개 (그림: {html.escape(str(man.get('art', 'spec')))})</p><ul>{rows}</ul>"
            f'<p><a href="{html.escape(d.get("review_url", base + "/review"))}" target="_blank">▶ 검토 화면 열기 — 동작을 움직여 보고 소리를 들어 본다</a></p>'
            f"<div>{thumbs}</div>" + (f"<p>QA가 찾은 것 (앞의 8개):</p><ul>{top}</ul>" if top else "") +
            "<p>민얼굴 규칙: 사람은 모두 불특정 다수 — 얼굴에 눈·눈썹·코·입·귀가 보이면 고칠 점으로 적는다.</p>"
            "<p>고칠 점은 한 줄에 하나씩 <code>에셋 이름: 문제</code> 꼴로 (예: <code>player: 머리가 몸에 비해 너무 큼</code>, "
            "<code>rival walk: 무릎이 거꾸로 굽음</code>, <code>sfx_hit: 음악에 묻혀 안 들림</code>).</p>")


def page_html(paths, base: str, d: dict | None = None) -> str:
    man = _manifest(paths)
    qa = {}
    qp = paths.out / "qa_out" / "designer_qa.json"
    if qp.exists():
        qa = json.loads(qp.read_text(encoding="utf-8"))
    issues = (d or {}).get("issues") or qa.get("issues", [])
    g = _group(issues)
    sheets = []
    for aid, m in man.get("sprites", {}).items():
        anims = "".join(f'<figure><canvas data-sheet="{aid}" data-anim="{html.escape(an)}"></canvas><figcaption>{html.escape(an)} · {a.get("fps")}fps · {len(a["frames"])}장</figcaption></figure>'
                        for an, a in m.get("animations", {}).items())
        sheets.append(f'<section><h3>{html.escape(aid)} <small>{m["frame_w"]}×{m["frame_h"]} · 변형 {", ".join(m.get("variants", {}))}</small></h3>'
                      f'<label>변형 <select data-variant="{aid}">' + "".join(f"<option value='{i}'>{html.escape(v)}</option>" for v, i in m.get("variants", {}).items()) +
                      f'</select></label><div class="anims">{anims}</div>'
                      f'<details><summary>시트 전체</summary><img class="px" src="{base}/files/{html.escape(m["file"])}"></details></section>')
    images = "".join(f'<figure><img class="bg" src="{base}/files/{html.escape(m["file"])}"><figcaption>{html.escape(iid)}</figcaption></figure>'
                     for iid, m in man.get("images", {}).items())
    sounds = "".join(f'<li><b>{html.escape(sid)}</b>{" (반복)" if m.get("loop") else ""} <audio controls preload="none" src="{base}/files/{html.escape(m["file"])}"></audio></li>'
                     for sid, m in man.get("sounds", {}).items())
    probs = "".join(f"<h3>{html.escape(k)} ({len(v)})</h3><ul>" + "".join(
        f"<li class='{html.escape(i['severity'])}'>[{html.escape(i['severity'])}] {html.escape(i['asset'])}: {html.escape(i['problem'])}"
        + (f" <i>→ {html.escape(i['fix'])}</i>" if i.get("fix") else "") + "</li>" for i in v) + "</ul>" for k, v in g.items() if v)
    sprites_js = json.dumps({aid: {"file": f"{base}/files/{m['file']}", "fw": m["frame_w"], "fh": m["frame_h"], "anims": m.get("animations", {})}
                             for aid, m in man.get("sprites", {}).items()})
    rnd = (d or {}).get("round", "")
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>승급의 계단 — 디자인 사람 검토 {rnd}</title>
<style>body{{font-family:system-ui,'Noto Sans KR',sans-serif;background:#1E1F22;color:#E8E6DF;margin:24px;max-width:1280px}}
h1{{font-size:24px}} h2{{border-bottom:1px solid #5A5F66;padding-bottom:4px;margin-top:32px}} small{{color:#9aa}}
section{{background:#26282c;border-radius:10px;padding:12px 16px;margin:12px 0}} .anims{{display:flex;flex-wrap:wrap;gap:10px}}
figure{{margin:0;text-align:center;font-size:12px;color:#bbb}} canvas,.px{{image-rendering:pixelated;background:#3a3d44;border-radius:6px}}
.px{{max-width:100%;zoom:2}} .bg{{width:320px;image-rendering:pixelated;border-radius:6px}} #imgs{{display:flex;flex-wrap:wrap;gap:12px}}
li.high{{color:#ff9b8f}} li.mid{{color:#f1d58a}} audio{{height:28px;vertical-align:middle;margin-left:8px}} a{{color:#b8cf7a}} .btn{{display:inline-block;background:#8A9A5B;color:#1E1F22;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none}}</style></head>
<body><h1>디자인 사람 검토 {rnd}번째 — 판정 {html.escape(str((d or {}).get('verdict', qa.get('verdict', ''))))}</h1>
<p>그림: {html.escape(str(man.get('art', 'spec')))} {html.escape(str(man.get('pixellab', '') or ''))}. 결정과 고칠 점은 n8n 양식(또는 명령줄)에 적는다.</p>
{f'<p><a class="btn" href="{html.escape((d or {}).get("form_url"))}" target="_blank">결정 양식 열기 (n8n)</a></p>' if (d or {}).get("form_url") else ''}
<h2>QA가 찾은 것</h2>{probs or '<p>없음</p>'}
<h2>스프라이트 · 동작</h2>{''.join(sheets)}
<h2>배경</h2><div id="imgs">{images}</div>
<h2>소리</h2><ul>{sounds}</ul>
<script>const S={sprites_js};const Z=3;const imgs={{}};
for(const [aid,s] of Object.entries(S)){{const im=new Image();im.src=s.file;imgs[aid]=im;}}
function variant(aid){{const e=document.querySelector(`select[data-variant="${{aid}}"]`);return e?+e.value:0;}}
const cs=[...document.querySelectorAll('canvas')];for(const c of cs){{const s=S[c.dataset.sheet];c.width=s.fw*Z;c.height=s.fh*Z;}}
let t0=performance.now();function tick(now){{for(const c of cs){{const s=S[c.dataset.sheet],a=s.anims[c.dataset.anim],im=imgs[c.dataset.sheet];
 if(!im.complete)continue;const n=a.frames.length,i=a.frames[Math.floor((now-t0)/1000*(a.fps||1))%n];const g=c.getContext('2d');g.imageSmoothingEnabled=false;
 g.clearRect(0,0,c.width,c.height);g.drawImage(im,i*s.fw,variant(c.dataset.sheet)*s.fh,s.fw,s.fh,0,0,s.fw*Z,s.fh*Z);}}requestAnimationFrame(tick);}}
requestAnimationFrame(tick);</script></body></html>"""
