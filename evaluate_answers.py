"""ask.py의 답을 tests/questions.csv의 질문으로 채점한다. ask.py는 바꾸지 않고 부르기만 한다.

python evaluate_answers.py          LLM 없이 찾기와 원인 판정만 채점
python evaluate_answers.py --llm    질문마다 3번씩 LLM까지 실행해 요약이 버려진 비율을 재고 output/answers.md에 저장
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import ask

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
    hits = [x for x in shown if x["type"] in types and (not target or target in (x["product_id"], x["category"]))]
    extra = [x for x in shown if x["type"] not in types]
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
    env = ask.read_env(ask.ROOT / ".env")
    real, missing = ask.make_client(env.get("ANTHROPIC_API_KEY"))
    if not real:
        sys.exit(f"LLM을 실행할 수 없습니다. {missing}")
    replies, results, original = [], [], ask.summarize

    def create(**request):
        response = real.messages.create(**request)
        replies.append("".join(b.text for b in response.content if b.type == "text").strip())
        return response

    def record(*args):  # ask.summarize의 결과만 받아 둔다
        results.append(original(*args))
        return results[-1]

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    ask.summarize = record
    md = ["# 질문별 LLM 요약", "", f"`python evaluate_answers.py --llm`이 만든 파일. 질문마다 {REPEAT}번 실행했다."]
    total, dropped, retried, reasons = 0, 0, 0, Counter()
    try:
        for n, row in enumerate(rows, 1):
            md += ["", f"## {n}. {row['question']}", ""]
            for i in range(1, REPEAT + 1):
                replies.clear()
                results.clear()
                shown, _ = run(row["question"], items, products, client=client,
                               model=env.get("PULSE_MODEL", ask.DEFAULT_MODEL), missing=missing)
                if not results:
                    md.append("진단이 없어 LLM을 부르지 않았다.")
                    break
                summary, why = results[0]
                total += 1
                retried += len(replies) > 1
                ids = ", ".join(x["id"] for x in shown)
                if summary:
                    md.append(f"**{i}회** ({ids}){' 다시 써서 통과' if len(replies) > 1 else ''}\n\n{summary}\n")
                else:
                    dropped += 1
                    reasons[why] += 1
                    draft = f"\n\n> 버린 마지막 응답: {' '.join(replies[-1].split())}" if replies else ""
                    md.append(f"**{i}회** ({ids}) 버림: {why}{draft}\n")
            print(f"  {n}/{len(rows)} 실행", file=sys.stderr, flush=True)
    finally:
        ask.summarize = original
    stats = [f"LLM을 부른 실행 {total}번, 요약 버림 {dropped}번 ({dropped / max(total, 1):.0%}), 다시 쓰기 {retried}번"]
    stats += [f"- {why}: {count}번" for why, count in reasons.most_common()]
    md[3:3] = [""] + stats
    (ROOT / "output" / "answers.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n" + "\n".join(stats) + "\noutput/answers.md에 저장했습니다.")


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
    show(rows, results)
    if args.llm:
        run_llm(rows, items, products)


if __name__ == "__main__":
    main()
