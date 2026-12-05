"""Ask the Campus FAQ agent from the terminal.

    python ask.py "Who is the HOD of the IT department?"
    python ask.py                      # interactive mode, type 'exit' to quit
    python ask.py --debug "..."        # also show confidence and source file
    python ask.py --llm "..."          # optional LLM step (see README)
"""

import argparse
import sys

from faq_agent import CampusFAQAgent


def show(ans, debug=False):
    print("\n" + ans.text)
    for s in ans.sources:
        print(f"\nSource: {s.title} > {s.section}\n        {s.url} (retrieved {s.retrieved})")
    if ans.note:
        print(f"\nNote: {ans.note}")
    if debug:
        print(f"\n[debug] confidence={ans.confidence:.2f} mode={ans.mode} refused={ans.refused}"
              + (f" file=docs/{ans.sources[0].file}" if ans.sources else ""))
    print()


def main():
    ap = argparse.ArgumentParser(description="Campus FAQ agent (KJSIT, Dept. of IT)")
    ap.add_argument("question", nargs="*", help="your question; leave empty for interactive mode")
    ap.add_argument("--debug", action="store_true", help="show confidence score and source file")
    ap.add_argument("--llm", action="store_true", help="rephrase answers with an LLM (needs LLM_* env vars)")
    args = ap.parse_args()

    llm = None
    if args.llm:
        from faq_agent.llm import OpenAICompatibleLLM, LLMError
        try:
            llm = OpenAICompatibleLLM()
        except LLMError as exc:
            sys.exit(f"Cannot use --llm: {exc}. See README.md, section 'Optional LLM mode'.")

    agent = CampusFAQAgent(llm=llm)

    if args.question:
        show(agent.ask(" ".join(args.question), use_llm=args.llm), args.debug)
        return

    print("Campus FAQ agent - Dept. of IT, KJSIT. I only answer from the department documents.")
    print("Type a question, or 'exit' to quit.\n")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if q.lower() in {"exit", "quit", "q"}:
            break
        if q:
            show(agent.ask(q, use_llm=args.llm), args.debug)


if __name__ == "__main__":
    main()
