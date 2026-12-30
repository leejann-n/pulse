"""ask.py의 답을 tests/questions.csv의 질문으로 채점한다. ask.py는 바꾸지 않고 부르기만 한다.

python evaluate_answers.py          LLM 없이 찾기와 원인 판정만 채점
python evaluate_answers.py --llm    질문마다 3번씩 LLM으로 질문을 이해해 채점하고 output/answers_(질문 파일)_(모델).md에 저장
--questions 파일경로                 채점할 질문 파일 (기본값 tests/questions.csv)
--model 모델이름                      .env의 PULSE_MODEL 대신 쓸 모델
"""
import argparse
import csv
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import ask
import understand

ROOT = Path(__file__).parent
REPEAT = 3
QUESTIONS = ROOT / "tests" / "questions.csv"


def load_questions(path=QUESTIONS):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def result_path(source, model):
    """LLM 결과 파일. 질문 파일과 모델마다 따로 저장한다."""
    return ROOT / "output" / f"answers_{source.stem}_{model}.md"


# --- 채점 ---
def grade(row, shown):
    """shown은 답에 나온 진단 목록. 해당 없는 항목은 None."""
    if row["answer_kind"] == "none":
        reasons = ["진단이 없어야 하는데 " + ", ".join(x["id"] for x in shown) + "을 내놓음"] if shown else []
        return {"found": None, "clean": None, "verdict": None, "none": not shown, "passed": not shown, "reasons": reasons}
    types, target = row["expected_types"].split("|"), row["expected_target"]
    spans = [understand.month_span(row["expected_period"])] if row["expected_period"] else None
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
def run_llm(rows, items, products, source, model=None):
    """질문마다 REPEAT번 LLM으로 질문을 이해하고 채점한다. 모델 비교에 쓸 합계를 돌려준다."""
    env = ask.read_env(ask.ROOT / ".env")
    model = model or env.get("PULSE_MODEL", ask.DEFAULT_MODEL)
    real, missing = ask.make_client(env.get("ANTHROPIC_API_KEY"))
    if not real:
        sys.exit(f"LLM을 실행할 수 없습니다. {missing}")
    intents, tokens = [], {"input_tokens": 0, "output_tokens": 0, "calls": 0}

    def create(**request):
        response = real.messages.create(**request)
        tokens["calls"] += 1
        for name in ("input_tokens", "output_tokens"):  # 생각에 쓴 토큰은 출력에 들어 있다
            tokens[name] += getattr(getattr(response, "usage", None), name, 0)
        intents.append("".join(b.text for b in response.content if b.type == "text").strip())
        return response

    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    md, graded, seconds, fallbacks, asked, none_shown = [], [], [], 0, 0, 0
    seen = []  # 질문별로 3번의 (진단 목록, 되물었는지)
    for n, row in enumerate(rows, 1):
        md += ["", f"## {n}. {row['question']}", ""]
        runs = []
        seen.append(set())
        for i in range(1, REPEAT + 1):
            intents.clear()
            began = time.perf_counter()
            shown, text = run(row["question"], items, products, client=client, model=model, missing=missing)
            seconds.append(time.perf_counter() - began)
            g = grade(row, shown)
            back = ask.ASK_BACK in text
            runs.append((shown, g, back))
            seen[-1].add((tuple(x["id"] for x in shown), back))
            fallbacks += "낱말 방식으로" in text
            asked += back
            none_shown += row["answer_kind"] == "none" and bool(shown)
            ids = ", ".join(x["id"] for x in shown) or ("되물음" if back else "없음")
            md.append(f"**{i}회** 진단: {ids} / {'통과' if g['passed'] else '실패: ' + '; '.join(g['reasons'])}")
            md.append(f"\n- 질문 이해: `{' '.join(intents[-1].split()) if intents else '실패'}`")
            md.append("\n" + text.split("\n\n")[0].replace("\n", "  \n") + "\n")
        graded.append(runs)
        print(f"  {n}/{len(rows)} 실행", file=sys.stderr, flush=True)

    ids = lambda shown, back: ", ".join(x["id"] for x in shown) or ("되물음" if back else "없음")
    table = ["| # | 질문 | 1회 | 2회 | 3회 | 틀린 이유 |", "|---|---|---|---|---|---|"]
    differ = []
    for n, (row, runs) in enumerate(zip(rows, graded), 1):
        why = dict.fromkeys(r for _, g, _ in runs for r in g["reasons"])
        cells = [f"{ids(s, back)} {'O' if g['passed'] else 'X'}" for s, g, back in runs]
        table.append(f"| {n} | {row['question']} | " + " | ".join(cells) + f" | {'; '.join(why)} |")
        if len(seen[n - 1]) > 1:
            differ.append(n)
    stats = []
    for kind in ("linked", "unknown", "none", "전체"):
        chosen = [runs for row, runs in zip(rows, graded) if kind in ("전체", row["answer_kind"])]
        per_run = " / ".join(str(sum(runs[i][1]["passed"] for runs in chosen)) for i in range(REPEAT))
        always = sum(all(run[1]["passed"] for run in runs) for runs in chosen)
        stats.append(f"- {kind}: 회차별 {per_run}, 3번 모두 통과 {always} (문항 {len(chosen)})")
    total = {"passed": sum(run[1]["passed"] for runs in graded for run in runs), "total": len(rows) * REPEAT,
             "differ": len(differ), "none_shown": none_shown, "asked": asked, "fallbacks": fallbacks,
             "seconds": sum(seconds) / len(seconds), **tokens}
    stats += [f"- 통과한 실행 {total['passed']}/{total['total']}번, none 질문에 진단을 내놓은 실행 {none_shown}번, 되물은 실행 {asked}번",
              f"- 3번의 결과가 서로 달랐던 질문: {', '.join(map(str, differ)) or '없음'}",
              f"- 질문 하나당 평균 {total['seconds']:.1f}초 (가장 오래 {max(seconds):.1f}초)",
              f"- 낱말 방식으로 돌아간 실행 {fallbacks}번",
              f"- 호출 {tokens['calls']}번, 입력 토큰 {tokens['input_tokens']}, 출력 토큰 {tokens['output_tokens']}"]
    path = result_path(source, model)
    head = ["# 질문별 LLM 실행 결과", "",
            f"`python evaluate_answers.py --llm`이 만든 파일. 모델 `{model}`, 질문 파일 `{source.name}`, 질문마다 {REPEAT}번 실행했다.", ""]
    path.write_text("\n".join(head + stats + [""] + table + md) + "\n", encoding="utf-8")
    print("\n[LLM]\n" + "\n".join(table + [""] + stats) + f"\noutput/{path.name}에 저장했습니다.")
    return total


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", action="store_true")
    ap.add_argument("--questions", type=Path, default=QUESTIONS)
    ap.add_argument("--model")
    return ap.parse_args(argv)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    items, products = ask.load()
    rows = load_questions(args.questions)
    results = []
    for row in rows:
        shown, _ = run(row["question"], items, products)
        results.append((shown, grade(row, shown)))
    print("[낱말 방식]")
    show(rows, results)
    if args.llm:
        run_llm(rows, items, products, args.questions, args.model)


if __name__ == "__main__":
    main()
