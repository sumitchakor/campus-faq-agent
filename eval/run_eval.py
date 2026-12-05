"""Runs the agent on a question set and records every answer, right or wrong.

    python eval/run_eval.py              # test set (30 questions)
    python eval/run_eval.py --set dev    # development set used for tuning
    python eval/run_eval.py --set fresh  # 10 questions written after v1, never tuned on
    python eval/run_eval.py --llm        # same, with the optional LLM step

Writes eval/results_<set>.md (readable report) and eval/results_<set>.csv.
"""

import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from faq_agent import CampusFAQAgent  # noqa: E402


def grade(item, answer):
    if item["answerable"]:
        if answer.refused:
            return False, "Refused a question the documents can answer"
        missing = [m for m in item["must_include"] if m.lower() not in answer.text.lower()]
        if missing:
            return False, "Answer is missing: " + ", ".join(missing)
        return True, ""
    if answer.refused:
        return True, ""
    return False, "Answered instead of saying I don't know"


def md_cell(text):
    return text.replace("|", "\\|").replace("\n", "<br>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["test", "dev", "fresh"], default="test")
    ap.add_argument("--llm", action="store_true", help="use the optional LLM step (needs LLM_* env vars)")
    args = ap.parse_args()

    llm = None
    if args.llm:
        from faq_agent.llm import OpenAICompatibleLLM
        llm = OpenAICompatibleLLM()
    agent = CampusFAQAgent(llm=llm)

    with open(os.path.join(HERE, f"{args.set}_questions.json"), encoding="utf-8") as fh:
        items = json.load(fh)

    rows = []
    for item in items:
        ans = agent.ask(item["question"], use_llm=args.llm)
        ok, why = grade(item, ans)
        rows.append({
            "id": item["id"],
            "question": item["question"],
            "type": "answerable" if item["answerable"] else "should refuse",
            "expected": ", ".join(item.get("must_include", [])) or "I don't know",
            "agent_answer": ans.text,
            "refused": ans.refused,
            "confidence": f"{ans.confidence:.2f}",
            "source": f"{ans.sources[0].title} > {ans.sources[0].section}" if ans.sources else "",
            "result": "RIGHT" if ok else "WRONG",
            "why_wrong": why,
        })

    total = len(rows)
    right = sum(r["result"] == "RIGHT" for r in rows)
    ans_rows = [r for r in rows if r["type"] == "answerable"]
    ref_rows = [r for r in rows if r["type"] != "answerable"]
    ans_right = sum(r["result"] == "RIGHT" for r in ans_rows)
    ref_right = sum(r["result"] == "RIGHT" for r in ref_rows)
    mode = "extractive + LLM" if args.llm else "extractive"

    suffix = "_llm" if args.llm else ""
    csv_path = os.path.join(HERE, f"results_{args.set}{suffix}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    md_path = os.path.join(HERE, f"results_{args.set}{suffix}.md")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(f"# Evaluation results: {args.set} set ({mode} mode)\n\n")
        fh.write(f"Threshold: {agent.threshold}\n\n")
        fh.write("| Measure | Score |\n|---|---|\n")
        fh.write(f"| Overall accuracy | {right}/{total} ({100 * right / total:.0f}%) |\n")
        if ans_rows:
            fh.write(f"| Answerable questions answered correctly | {ans_right}/{len(ans_rows)} |\n")
        if ref_rows:
            fh.write(f"| Out-of-scope questions correctly refused | {ref_right}/{len(ref_rows)} |\n")
        wrong_answers = sum(1 for r in rows if r["result"] == "WRONG" and not r["refused"])
        fh.write(f"| Wrong answers given (worst kind of error) | {wrong_answers} |\n\n")
        fh.write("| ID | Question | Type | Expected | Agent answer | Conf. | Result | Why wrong |\n")
        fh.write("|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            fh.write("| " + " | ".join(md_cell(str(r[k])) for k in
                     ("id", "question", "type", "expected", "agent_answer", "confidence", "result", "why_wrong")) + " |\n")

    print(f"{args.set} set, {mode}: {right}/{total} right "
          f"(answerable {ans_right}/{len(ans_rows)}, refusals {ref_right}/{len(ref_rows)})")
    for r in rows:
        if r["result"] == "WRONG":
            print(f"  WRONG {r['id']}: {r['question']} -> {r['why_wrong']}")
    print(f"Saved {os.path.relpath(md_path)} and {os.path.relpath(csv_path)}")


if __name__ == "__main__":
    main()
