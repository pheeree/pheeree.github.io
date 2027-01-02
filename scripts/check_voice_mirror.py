#!/usr/bin/env python3
"""무색의 거울 — 드래프트를 우리 목록·외부 어휘 사전·구조 신호에 대 보는 비차단 보고.

1. 살펴 쓰는 말: voice.md §5 "살펴 쓰는 말" 표에 있는 말의 쓰임을 모두 줄 번호로 보여 준다.
   금지가 아니다 — 쓰임마다 그 문장에서 가리키는 관계의 이름이 따로 있는지 본다.
2. 비교: '비교-'·'견주-'가 든 문장 가운데 비교 상대 표지(와·과·보다·대비·끼리·사이)가
   문장 안에 없는 것(voice.md §8 "비교는 양쪽을 문장 안에"). "무엇과 무엇"은 자리 표시라 상대로 치지 않는다.
3. 어휘: im-not-ai 어휘 사전(scripts/data/im-not-ai/, MIT)에 걸린 말과 그 항목의
   "바꿀 때·둘 때·처방"을 나란히 보여 준다. 1이 이미 보고한 쓰임은 빼고 센다.
4. 구조: 부정 대구 연쇄, 대시(—) 밀도, 문장으로 끝나는 소제목.

voice_lint가 잘못된 색(거친 커뮤니티 말투)을 잡는다면, 이 스크립트는 무색(누구의 것도
아닌 평균 말투)을 비춘다. 근거와 운용 원칙은 voice.md, 데이터 출처는 scripts/data/im-not-ai/NOTICE.md.
exit 0 고정 — 보고만 한다.

사용: check_voice_mirror.py <글.md> [...] [--genre 논문|보고서|일반] [--summary]
"""
import argparse
import json
import re
from pathlib import Path

LEXICON = Path(__file__).resolve().parent / "data" / "im-not-ai" / "lexicon.json"
VOICE = Path(__file__).resolve().parent.parent / "voice.md"
WATCH_HEADING = "#### 살펴 쓰는 말"
WATCH_LIMIT = 3  # voice.md §5 — 한 편에 세 번째 쓰임부터 남발 신호
PARTICLES = "이|을|은|의|으로|로|에|에서|도|만"  # '과'는 뺀다 — "결과"가 '결'로 잡힌다
SKIP_PREFIXES = ("[^", "|", ">", "{:")  # 각주 정의(원문 인용)·표·블록인용(앞 글 인용)·kramdown 지시자
# "뿐(만) 아니라"는 더하기라 대구가 아니고, "아니라고·아니라면"은 인용·조건이다
NEGATION = re.compile(r"(?<!뿐 )(?<!뿐만 )(?<!뿐)아니라(?![고면는])|것이 아니|것은 아니")
DECLARATIVE_END = re.compile(r"(다|요|죠|니다)[.!]?$")
CHAIN_GAP = 2      # 부정 대구 두 번이 문장 두 개 이내로 붙으면 연쇄로 본다
DASH_LIMIT = 2     # 상류 J-3 권고: 문서당 1~2회
HEADING_LIMIT = 1  # 상류 C-13: 문서당 1회는 허용, 2회부터
COMPARE = re.compile(r"견주|비교")
# 비교 상대를 가리키는 표지. '결과 '의 '과'는 빼고, 숫자·기호 뒤 '와·과'(46.3%와)도 잡힌다
COUNTERPART = re.compile(r"(?<!결)[와과]의?\s|보다|에 비해|에 견주|대비|끼리|사이|전후|마다|\s대\s|\s간의?\s"
                         r"|(?<![가-힣])(?:둘|두\s|세\s|네\s)")  # ' 간 '은 앞 공백 필수 — '시간'이 잡히지 않게
PLACEHOLDER = re.compile(r"무엇과 무엇")  # 의제 문장 "무엇과 무엇을 견주는지가…" — 양쪽의 이름이 아니다
METHOD = re.compile(r"(?:쌍체|짝|쌍|paired|다중|사후)\s?비교")  # 통계 방법의 이름이지 비교 주장이 아니다


def dash_count(text, is_title):
    """덧붙이는 설명으로 쓴 대시만 센다. 제목의 "주제 — 부제"와 목록의 "**이름** — 설명"은 정해진 형식이다."""
    if is_title:
        return 0
    text = re.sub(r"^- \*\*.+?\*\*\s*—", "", text)
    return text.count("—")


def prose_lines(path):
    """(줄 번호, 텍스트, 종류 title|heading|prose) — 제목과 본문 산문만. 코드·각주·표·블록인용 제외."""
    lines = path.read_text(encoding="utf-8").splitlines()
    out, i = [], 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            m = re.match(r'title:\s*"?(.*?)"?\s*$', lines[i])
            if m:
                out.append((i + 1, m.group(1), "title"))
            i += 1
        i += 1
    fence = False
    for n in range(i, len(lines)):
        s = lines[n].strip()
        if s.startswith("```"):
            fence = not fence
            continue
        if fence or not s or s.startswith(SKIP_PREFIXES):
            continue
        out.append((n + 1, s, "heading" if re.match(r"#{2,4} ", s) else "prose"))
    return out


def watch_pattern(term):
    """'닿-'처럼 붙임표로 끝나면 어간(활용형 모두), 한 글자 명사는 조사 붙은 꼴까지만(결과·겹치다 제외)."""
    if term.endswith("-"):
        return re.compile(re.escape(term[:-1]))
    if len(term) == 1:
        return re.compile(rf"(?<![가-힣]){term}(?:{PARTICLES})?(?![가-힣])")
    return re.compile(re.escape(term))


def watch_terms():
    """voice.md '살펴 쓰는 말' 표 → [(말, 정규식, 그대로 두는 경우, 대신하던 관계)]. 첫 행은 머리글."""
    lines = VOICE.read_text(encoding="utf-8").splitlines()
    start = next((i for i, s in enumerate(lines) if s.startswith(WATCH_HEADING)), len(lines))
    rows = []
    for s in lines[start + 1:]:
        if s.startswith("#"):
            break
        if s.startswith("|") and not s.startswith("|---"):
            rows.append([c.strip() for c in s.strip().strip("|").split("|")])
    return [(r[0], watch_pattern(r[0]), r[1], r[2]) for r in rows[1:]]


def watch_hits(lines, terms):
    """말마다 쓰임 [(줄, 예문)], 그리고 어휘 사전 보고에서 뺄 줄별 글자 구간."""
    watched, covered = [], {}
    for term, rx, keep, relation in terms:
        uses = []
        for n, text, _ in lines:
            for m in rx.finditer(text):
                uses.append((n, text[max(0, m.start() - 18): m.end() + 18]))
                covered.setdefault(n, []).append(m.span())
        if uses:
            watched.append((term, keep, relation, uses))
    return watched, covered


def lexicon_hits(lines, genre, covered):
    data = json.loads(LEXICON.read_text(encoding="utf-8"))
    hits = []
    for e in data["entries"]:
        if genre in (e.get("skip_genres") or []):
            continue
        pattern = e.get("regex_detect") or e.get("regex")
        if not pattern:
            continue
        rx = re.compile(pattern)
        exclude = e.get("regex_detect_exclude") or e.get("regex_exclude")
        rx_ex = re.compile(exclude) if exclude else None
        found = []
        for n, text, _ in lines:
            if rx_ex and rx_ex.search(text):
                continue
            for m in rx.finditer(text):
                if any(a < m.end() and m.start() < b for a, b in covered.get(n, ())):
                    continue  # '살펴 쓰는 말'이 이미 보고한 쓰임
                found.append((n, text[max(0, m.start() - 18): m.end() + 18]))
        if found:
            hits.append((e, found))
    hits.sort(key=lambda h: (-len(h[1]), h[0]["tier"] != "change"))
    return data["meta"], hits


def sentences_of(lines, kinds=("prose",)):
    """(줄 번호, 문장) — 산문은 문장으로 나누고, 제목·소제목은 한 줄을 한 문장으로."""
    out = []
    for n, text, kind in lines:
        if kind == "prose":
            out += [(n, s) for s in re.split(r"(?<=[.!?])\s+", text) if s]
        elif kind in kinds:
            out.append((n, text))
    return out


def compare_gaps(lines):
    """비교 상대 표지가 그 문장에도 바로 앞 문장에도 없는 비교 문장 [(줄, 문장, 의제 문장 인용인가)].

    voice.md §8 ①: 비교한 대상들은 문장 안에, 바로 앞 문장에 있으면 되풀이하지 않는다.
    소제목·제목은 앞 문장에 기대지 않는다. 판단은 글쓴이 몫이다.
    """
    out, prev = [], ""
    for n, text, kind in lines:
        units = [x for x in re.split(r"(?<=[.!?])\s+", text) if x] if kind == "prose" else [text]
        for s in units:
            window = PLACEHOLDER.sub("", s if kind != "prose" else prev + " " + s)
            if COMPARE.search(METHOD.sub("", s)) and not COUNTERPART.search(window):
                out.append((n, s, bool(PLACEHOLDER.search(s))))
            if kind == "prose":
                prev = s
    return out


def structure_signals(lines):
    sentences = sentences_of(lines)  # 소제목 제외
    neg = [k for k, (_, s) in enumerate(sentences) if NEGATION.search(s)]
    chains = [(sentences[a][0], sentences[b][0]) for a, b in zip(neg, neg[1:]) if b - a <= CHAIN_GAP]
    dashes = [n for n, text, kind in lines for _ in range(dash_count(text, kind == "title"))]
    headings = [(n, text) for n, text, kind in lines
                if kind == "heading" and not text.rstrip().endswith("?")
                and DECLARATIVE_END.search(re.sub(r"^#+\s*", "", text).rstrip())]
    return neg, chains, dashes, headings


def report(path, genre, summary):
    lines = prose_lines(path)
    watched, covered = watch_hits(lines, watch_terms())
    gaps = compare_gaps(lines)
    meta, hits = lexicon_hits(lines, genre, covered)
    neg, chains, dashes, headings = structure_signals(lines)
    warns = [bool(chains), len(dashes) > DASH_LIMIT, len(headings) > HEADING_LIMIT]
    over = sum(1 for w in watched if len(w[3]) >= WATCH_LIMIT)

    print(f"═══ {path.name} — 살펴 쓰는 말 {sum(len(w[3]) for w in watched)}회(⚠ {over}종) · "
          f"비교 상대 확인 {len(gaps)}문장 · 어휘 {len(hits)}종 {sum(len(f) for _, f in hits)}회 · 구조 경고 {sum(warns)}건 "
          f"(사전 v{meta['version']}, 장르 '{genre}')")
    if summary:
        return
    if watched:
        print("\n[살펴 쓰는 말] voice.md §5 — 금지가 아니다. 쓰임마다 그 문장에서 이 말이 가리키는 관계의 "
              "이름을 찾고, 그 이름이 이 말이면 둔다. 한 대체어로 돌려 막지 않는다.")
        for term, keep, relation, uses in watched:
            mark = "⚠" if len(uses) >= WATCH_LIMIT else "·"
            print(f"\n  {mark} {term} — {len(uses)}회 (줄 {', '.join(str(n) for n, _ in uses)})")
            print(f"    예: …{uses[0][1]}…")
            print(f"    그대로 둘 때: {keep}")
            print(f"    표본에서 대신하던 관계: {relation}")
    if gaps:
        print("\n[비교] voice.md §8 — 문장 안에 비교 상대가 보이지 않는 비교. 바로 앞 문장에 양쪽이 있으면 둔다. "
              "없으면 비교한 대상들, 지표, 맞춘 조건을 적는다.")
        for n, sent, quoted in gaps:
            tail = " ← 의제 문장 인용: 인용 대신 이 글이 비교한 두 대상과 지표를" if quoted else ""
            print(f"  줄 {n}: {sent[:110]}{'…' if len(sent) > 110 else ''}{tail}")
    if hits:
        print("\n[어휘] 걸린 말 — '바꿀 때'에 해당할 때만 고친다. 일괄 치환 금지, 고치면서 새 티를 넣지 않는다.")
        for e, found in hits:
            grade = "2점" if e.get("restore") else "1점"
            where = ", ".join(str(n) for n, _ in found[:8]) + (" …" if len(found) > 8 else "")
            print(f"\n  · {e['headword']} [{e['id']}, 평가 {grade}] — {len(found)}회 (줄 {where})")
            print(f"    예: …{found[0][1]}…")
            for label, key in (("바꿀 때", "change_when"), ("둘 때", "keep_when"), ("처방", "how")):
                text = (e.get(key) or {}).get(genre)
                if text:
                    print(f"    {label}: {text}")
    print("\n[구조]")
    chain_lines = ", ".join(f"{a}→{b}" for a, b in chains)
    print(f"  {'⚠' if warns[0] else '·'} 부정 대구(A가 아니라 B) {len(neg)}회, 연쇄 {len(chains)}곳"
          + (f" (줄 {chain_lines}) — 연쇄마다 하나만 남기고 나머지는 직접 서술로. 전부 지우지는 않는다." if chains else ""))
    dash_lines = ", ".join(str(n) for n in sorted(set(dashes))[:12])
    print(f"  {'⚠' if warns[1] else '·'} 대시(—) {len(dashes)}회 (권고 {DASH_LIMIT}회 이하)"
          + (f" (줄 {dash_lines}) — 쉼표·괄호·별도 문장으로." if warns[1] else ""))
    print(f"  {'⚠' if warns[2] else '·'} 문장으로 끝나는 소제목 {len(headings)}개 (권고 {HEADING_LIMIT}개 이하)"
          + (" — 짧은 명사구로 줄이고, 주장은 아래 문단 첫 문장으로 옮긴다." if warns[2] else ""))
    for n, text in headings if warns[2] else []:
        print(f"      줄 {n}: {text}")
    print()


def main():
    ap = argparse.ArgumentParser(description="무색의 거울 — 비차단 보고")
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--genre", default="논문", choices=["논문", "보고서", "일반"],
                    help="사전의 장르별 기준 (기본 논문 — 논문을 읽고 쓰는 연구 노트)")
    ap.add_argument("--summary", action="store_true", help="글마다 한 줄 요약만")
    args = ap.parse_args()
    for p in args.paths:
        report(p, args.genre, args.summary)


if __name__ == "__main__":
    main()
