# Campus FAQ Agent: Dept. of Information Technology, KJSIT

An assistant that answers student questions **only** from a defined set of department documents, shows the source of every answer, and says **"I don't know"** when the answer is not in those documents.

Built as the *Campus FAQ agent* exercise from the 17 October session on AI-agent skills (KJSIT, Department of IT). The exercise tests **grounding, retrieval and refusal behaviour**.

**Demo video (2 min):** _add your screen-recording link here_

| | |
|---|---|
| Knowledge base | 11 documents (41 sections) built from KJSIT's official website and 2026-27 brochure, each with its source URL |
| Answers | Copied word for word from the documents, with document, section and link |
| Refusal | Says "I don't know" when the documents do not cover the question |
| Test results | 30/30 on the test set and 10/10 on a later fresh set, after fixes ([details and caveats](WRITEUP.md#4-how-it-was-measured)); first honest run was 23/30 |
| Install | Nothing to install. Python 3.8+ standard library only |

---

## Quick start

```bash
# 1. Get the code
git clone <your-repo-url>
cd campus-faq-agent

# 2. Ask a question from the terminal (use "python3" on Mac/Linux, "python" on Windows)
python ask.py "Who is the HOD of the IT department?"

# 3. Or chat in the terminal
python ask.py

# 4. Or open the web page
python web.py
#    then open http://127.0.0.1:8000 in your browser
```

Example:

```
$ python ask.py "What is the CAP choice code for IT?"

The CAP choice code for B.Tech Information Technology is 320924610.

Source: Department of Information Technology > B.Tech Information Technology seats
        https://kjsit-files.somaiya.edu.in/Admission/2026-27/KJSIT+-+Brochure+2026-27.pdf (retrieved 2026-12-05)

$ python ask.py "What are the canteen timings?"

I don't know. I could not find this in the department documents I was given. Please check with
the IT department office or the official website: https://kjsit.somaiya.edu.in/en
```

Add `--debug` to see the confidence score and the source file.

## How it works

```
question
   │
   ▼
1. Normalise      "HOD of IT", "sem V" -> "head department information technology", "semester 5"
   │
   ▼
2. Retrieve       BM25 search (written from scratch) over 41 document sections -> top 5
   │
   ▼
3. Ground check   How much of the question's meaning (idf-weighted key words) does the best
   │              section actually contain?  below 0.70 ──► "I don't know"
   ▼
4. Answer         copy the matching line(s) word for word + cite document, section, URL
   │
   ▼
5. (optional)     LLM rewrites the answer as a sentence from the retrieved sections only;
                  if it does not cite a section, the extractive answer is shown instead
```

Why extractive by default: an answer copied from a document cannot contain a made-up fact, and the results are the same on every run, so the evaluation can be repeated by anyone.

## Evaluation

```bash
python eval/run_eval.py              # 30-question test set  -> eval/results_test.md
python eval/run_eval.py --set dev    # 12 development questions used to pick the threshold
python eval/run_eval.py --set fresh  # 10 questions written after the first test run
python -m unittest discover -s tests -v   # 13 unit tests
```

| Run | Score | Wrong answers given |
|---|---|---|
| Test set, first run (v1) | 23/30 | 1 (7 misses: 6 refusals that should have been answers, 1 unhelpful line) |
| Fresh set, before final fixes | 8/10 | 0 (2 refusals that should have been answers) |
| Test set, final | 30/30 | 0 |
| Fresh set, final | 10/10 | 0 |

The final numbers are **optimistic**: the fixes were made after seeing the v1 and fresh-set failures. Every answer, right and wrong, is recorded in `eval/results_*.md`, and earlier runs are kept in `eval/history/`. What failed and what is still weak is in [WRITEUP.md](WRITEUP.md).

## Responsible use

- **No personal data:** the documents contain institutional contacts only. Personal mobile numbers printed in the brochure were deliberately left out. Questions are not logged or stored.
- **Sources cited:** every document records its source URL and retrieval date, and every answer shows them.
- **Refuses instead of guessing:** out-of-scope questions get "I don't know" and a pointer to the official website.
- **Human approval before publishing:** any change to `docs/` should be checked against the official source by a person before it goes live. Facts like fees change every year.
- **Prompt injection:** in LLM mode the model only sees retrieved document sections, and an answer without a valid citation is discarded.

## Updating the documents

Each file in `docs/` looks like this:

```markdown
---
title: Fee structure 2026-27
source: https://link-to-official-source
retrieved: 2026-12-05
---

## Section heading
- One fact per line, written as a full sentence.
```

Add or edit a file, then run `python eval/run_eval.py` to make sure nothing broke. Write each fact as a complete sentence that names its subject ("B.Tech Information Technology has 120 seats", not just "120 seats"), because a single line is what the agent returns.

## Optional LLM mode

The agent works fully without an LLM. To have answers rephrased as natural sentences, point it at any OpenAI-compatible endpoint (Gemini, Groq, OpenAI, or Ollama running locally):

```bash
# Mac/Linux (Windows PowerShell: $env:LLM_BASE_URL="...")
export LLM_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai"
export LLM_API_KEY="your-key"          # never commit this
export LLM_MODEL="model-name"          # a chat model your provider lists
python ask.py --llm "Who is the HOD of the IT department?"
python web.py --llm
```

The grounding check still runs first, so out-of-scope questions never reach the LLM.

## Project structure

```
campus-faq-agent/
├── ask.py                  terminal interface
├── web.py                  web interface (standard library only)
├── faq_agent/
│   ├── text.py             normalisation, stop words, synonyms, stemming
│   ├── corpus.py           loads docs/ into sections and lines
│   ├── retriever.py        BM25 and the grounding (coverage) score
│   ├── agent.py            retrieve, check, answer or refuse
│   ├── llm.py              optional LLM step and its citation check
│   └── static/index.html   the web page
├── docs/                   the 11 department documents (the agent's only knowledge)
├── eval/                   question sets, evaluation script, recorded results
├── tests/                  unit tests
└── WRITEUP.md              problem, approach, what failed, how it was measured
```

## Known limitations

See [WRITEUP.md, section 5](WRITEUP.md#5-known-limitations). The most important one: for an ambiguous question such as "How many seats in computer engineering?" the agent returns the PhD intake line instead of asking whether you mean B.Tech or PhD.

## Sources

- KJSIT Introduction page: https://kjsit.somaiya.edu.in/en/introduction
- B.Tech Information Technology programme page: https://kjsit.somaiya.edu.in/en/programme/information-technology-engineering
- KJSIT Information Brochure 2026-27: https://kjsit-files.somaiya.edu.in/Admission/2026-27/KJSIT+-+Brochure+2026-27.pdf

All retrieved on 5 December 2026. Information may have changed since; the official website is the final authority.
