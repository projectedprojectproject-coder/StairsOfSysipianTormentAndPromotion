"""n8n 사람 검토 양식(Wait)을 명령줄에서 낸다 — 브라우저 없이 시험하거나, 서버에서 돌릴 때.

에이전트 서버 로그에서 마지막 '기다림' 줄의 양식 주소(서명 포함)를 찾아, 양식 칸에 맞춰 UTF-8 multipart로 보낸다.

  python tools/n8n/submit_form.py <에이전트 서버 로그> plan   승인
  python tools/n8n/submit_form.py <로그> plan   "고쳐서 다시 짜기" --notes "T2에 걷기 프레임도" --drop "T4"
  python tools/n8n/submit_form.py <로그> plan   중단
  python tools/n8n/submit_form.py <로그> design 승인
  python tools/n8n/submit_form.py <로그> design "고쳐서 다시 만들기" --sprite "player: 머리가 큼" --sound "sfx_hit: 묻힘"

양식 칸 순서는 build_workflow.py와 같다 (field-0은 미리보기):
  plan:   1 계획 결정 · 2 계획 고칠 점 · 3 뺄 일 · 4 Planner QA 고칠 점도 함께 보내기
  design: 1 결정 · 2 스프라이트 · 3 애니메이션 · 4 사운드 고칠 점 · 5 QA 고칠 점도 함께 보내기
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
import uuid

KEYS = {"plan": "계획 사람 검토를 기다림", "design": "] 사람 검토를 기다림"}


def last_form_url(log_path: str, kind: str) -> str:
    text = open(log_path, encoding="utf-8", errors="replace").read()
    urls = [m.group(1) for ln in text.splitlines() if KEYS[kind] in ln for m in [re.search(r"결정 양식 (\S+)", ln)] if m]
    if not urls:
        sys.exit(f"로그에 {kind} 검토 양식 주소가 없음 — 워크플로가 아직 그 단계에 오지 않았다")
    return urls[-1]


def submit(url: str, fields: list[tuple[str, str]]) -> tuple[int, str]:
    b = uuid.uuid4().hex
    body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8") for k, v in fields)
    req = urllib.request.Request(url, data=body + f"--{b}--\r\n".encode(), method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()[:300].decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log"); ap.add_argument("kind", choices=["plan", "design"]); ap.add_argument("decision")
    ap.add_argument("--notes", default=""); ap.add_argument("--drop", default="")
    ap.add_argument("--sprite", default=""); ap.add_argument("--animation", default=""); ap.add_argument("--sound", default="")
    ap.add_argument("--no-qa", action="store_true", help="QA 고칠 점은 함께 보내지 않음")
    a = ap.parse_args()
    qa = "아니오" if a.no_qa else "예"
    if a.kind == "plan":
        fields = [("field-1", a.decision), ("field-2", a.notes), ("field-3", a.drop), ("field-4", qa)]
    else:
        fields = [("field-1", a.decision), ("field-2", a.sprite), ("field-3", a.animation), ("field-4", a.sound), ("field-5", qa)]
    code, text = submit(last_form_url(a.log, a.kind), fields)
    print(code, text)
    return 0 if code == 200 else 1


if __name__ == "__main__":
    sys.exit(main())
