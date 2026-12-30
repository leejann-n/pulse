"""ask.py의 답을 tests/questions.csv의 질문으로 채점한다. ask.py는 바꾸지 않고 부르기만 한다.

python evaluate_answers.py          LLM 없이 찾기와 원인 판정만 채점
python evaluate_answers.py --llm    질문마다 3번씩 LLM까지 실행해 요약이 버려진 비율을 재고 output/answers.md에 저장
"""
import argparse
import csv
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import ask
import understand

ROOT = Path(__file__).parent
REPEAT = 3


def load_questions():
    with open(ROOT / "tests" / "questions.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


# --- 채점 ---
def grade(row, shown):
    """shown은 답에 나온 진단 목록. 해당 없는 항목은 None."""
    if row["answer_kind"] == "none":
        reasons = ["진단이 없어야 하는데 " + ", ".join(x["id"] for x in shown) + "을 내놓음"] if shown else []
        return {"found": None, "clean": None, "verdict": None, "none": not shown, "passed": not shown, "reasons": reasons}
    types, target = row["expected_types"].split("|"), row["expected_target"]
    spans = understand.windows(row["expected_period"], date.max) if row["expected_period"] else None
    fits = lambda x: (x["type"] in types and (not target or target in (x["product_id"], x["category"]))
                      and (not spans or understand.gap(x, spans) == 0))
    hits = [x for x in shown if fits(x)]
    extra = [x for x in shown if not fits(x)]  # 유형, 대상, 시기 중 하나라도 어긋나면 섞인 것이다
    wrong = [x for x in hits if x["cause_level"] != row["answer_kind"]]
    reasons = []
    if not hits:
        reasons.append("찾지 못함")
    if extra:
        reasons.append("섞임: " + ", ".join(f"{x['id']}({x['type']})" for x in extra))
    if wrong:
        reasons.append("판정 다름: " + ", ".join(f"{x['id']}은 {x['cause_level']}" for x in wrong))
    return {"found": bool(hits), "clean": not extra, "verdict": not wrong if hits else None, "none": None,
            "passed": not reasons, "reasons": reasons}


def run(question, items, products, **llm):
    """ask.py의 답에 나온 진단을 화면 순서대로, 그리고 답 전체를 돌려준다."""
    text = ask.answer(question, items, products, **llm)
    shown = sorted((x for x in items if ask.evidence(x) in text), key=lambda x: text.index(ask.evidence(x)))
    for line in text.splitlines():
        if line.startswith("그 밖의 관련 진단: "):
            ids = line.split(": ", 1)[1].split(", ")
            shown += [x for x in items if x["id"] in ids]
    return shown, text


def show(rows, results):
    mark = {True: "O", False: "X", None: "-"}
    print("| # | 질문 | 종류 | 나온 진단 | 찾기 | 섞임 | 판정 | 없음 | 결과 | 틀린 이유 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for n, (row, (shown, g)) in enumerate(zip(rows, results), 1):
        cells = [n, row["question"], row["answer_kind"], ", ".join(x["id"] for x in shown) or "없음",
                 mark[g["found"]], mark[g["clean"]], mark[g["verdict"]], mark[g["none"]],
                 "통과" if g["passed"] else "실패", "; ".join(g["reasons"])]
        print("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
    print()
    for kind in ("linked", "unknown", "none"):
        passed = [g["passed"] for row, (_, g) in zip(rows, results) if row["answer_kind"] == kind]
        print(f"{kind}: {sum(passed)}/{len(passed)}")
    print(f"전체: {sum(g['passed'] for _, g in results)}/{len(results)}")


# --- LLM ---
def run_llm(rows, items, products):
    """질문마다 REPEAT번 질문 이해와 요약까지 실행하고 채점한다."""
    env = ask.read_env(ask.ROOT / ".env")
    real, missing = ask.make_client(env.get("ANTHROPIC_API_KEY"))
    if not real:
        sys.exit(f"LLM을 실행할 수 없습니다. {missing}")
    intents, replies, results, original = [], [], [], ask.summarize

    def create(**request):
        response = real.messages.create(**request)
        text = "".join(b.text for b in response.content if b.type == "text").strip()
        (intents if request["system"] == understand.SYSTEM else replies).append(text)
        return response

    def record(*args):  # ask.summarize의 결과만 받아 둔다
        results.append(original(*args))
        return results[-1]

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    ask.summarize = record
    md, graded, seconds = [], [], []
    total, dropped, retried, fallbacks, reasons = 0, 0, 0, 0, Counter()
    try:
        for n, row in enumerate(rows, 1):
            md += ["", f"## {n}. {row['question']}", ""]
            runs = []
            for i in range(1, REPEAT + 1):
                intents.clear()
                replies.clear()
                results.clear()
                began = time.perf_counter()
                shown, text = run(row["question"], items, products, client=client,
                                  model=env.get("PULSE_MODEL", ask.DEFAULT_MODEL), missing=missing)
                seconds.append(time.perf_counter() - began)
                g = grade(row, shown)
                runs.append((shown, g))
                fallbacks += "낱말 방식으로" in text
                ids = ", ".join(x["id"] for x in shown) or "없음"
                md.append(f"**{i}회** 진단: {ids} / {'통과' if g['passed'] else '실패: ' + '; '.join(g['reasons'])}")
                md.append(f"\n- 질문 이해: `{' '.join(intents[-1].split()) if intents else '실패'}`")
                if not results:
                    md.append("\n" + text.split("\n\n")[0] + "\n")
                    continue
                summary, why = results[0]
                total += 1
                retried += len(replies) > 1
                if summary:
                    md.append(f"\n{summary}\n")
                else:
                    dropped += 1
                    reasons[why] += 1
                    draft = f"\n\n> 버린 마지막 응답: {' '.join(replies[-1].split())}" if replies else ""
                    md.append(f"\n요약 버림: {why}{draft}\n")
            graded.append(runs)
            print(f"  {n}/{len(rows)} 실행", file=sys.stderr, flush=True)
    finally:
        ask.summarize = original

    ids = lambda shown: ", ".join(x["id"] for x in shown) or "없음"
    table = ["| # | 질문 | 1회 | 2회 | 3회 | 틀린 이유 |", "|---|---|---|---|---|---|"]
    differ = []
    for n, (row, runs) in enumerate(zip(rows, graded), 1):
        why = dict.fromkeys(r for _, g in runs for r in g["reasons"])
        cells = [f"{ids(s)} {'O' if g['passed'] else 'X'}" for s, g in runs]
        table.append(f"| {n} | {row['question']} | " + " | ".join(cells) + f" | {'; '.join(why)} |")
        if len({tuple(x["id"] for x in s) for s, _ in runs}) > 1:
            differ.append(n)
    stats = []
    for kind in ("linked", "unknown", "none", "전체"):
        chosen = [runs for row, runs in zip(rows, graded) if kind in ("전체", row["answer_kind"])]
        per_run = " / ".join(str(sum(runs[i][1]["passed"] for runs in chosen)) for i in range(REPEAT))
        always = sum(all(g["passed"] for _, g in runs) for runs in chosen)
        stats.append(f"- {kind}: 회차별 {per_run}, 3번 모두 통과 {always} (문항 {len(chosen)})")
    stats += [f"- 3번의 진단이 서로 달랐던 질문: {', '.join(map(str, differ)) or '없음'}",
              f"- 질문 하나당 평균 {sum(seconds) / len(seconds):.1f}초 (가장 오래 {max(seconds):.1f}초)",
              f"- 낱말 방식으로 돌아간 실행 {fallbacks}번",
              f"- 요약을 부른 실행 {total}번, 버림 {dropped}번 ({dropped / max(total, 1):.0%}), 다시 쓰기 {retried}번"]
    stats += [f"  - {why}: {count}번" for why, count in reasons.most_common()]
    head = ["# 질문별 LLM 실행 결과", "", f"`python evaluate_answers.py --llm`이 만든 파일. 질문마다 {REPEAT}번 실행했다.", ""]
    (ROOT / "output" / "answers.md").write_text("\n".join(head + stats + [""] + table + md) + "\n", encoding="utf-8")
    print("\n[LLM]\n" + "\n".join(table + [""] + stats) + "\noutput/answers.md에 저장했습니다.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true")
    args = ap.parse_args()
    items, products = ask.load()
    rows = load_questions()
    results = []
    for row in rows:
        shown, _ = run(row["question"], items, products)
        results.append((shown, grade(row, shown)))
    print("[낱말 방식]")
    show(rows, results)
    if args.llm:
        run_llm(rows, items, products)


if __name__ == "__main__":
    main()
