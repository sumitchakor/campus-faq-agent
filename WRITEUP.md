# Campus FAQ Agent: project write-up

## 1. The problem

Students keep asking the same questions about the department: who the HOD is, what the fees are, which honours degrees exist, how many seats there are. The answers are spread across a website and a 50-page brochure.

A general chatbot is risky for this. If it does not know a fee or a cut-off, it can make one up, and a confident wrong answer about fees or eligibility is worse than no answer.

**Goal:** an assistant that answers only from a fixed set of department documents, shows where each answer came from, and says "I don't know" for everything else.

## 2. The approach

**Knowledge base.** I turned KJSIT's official Introduction page, the B.Tech IT programme page and the 2026-27 brochure into 11 short Markdown documents (41 sections, 100 facts). Each fact is one full sentence, and each document records its source URL and retrieval date. Personal mobile numbers in the brochure were left out on purpose.

**Retrieval.** BM25, written from scratch in about 50 lines, ranks the document sections against the question. Before matching, both the question and the documents are normalised the same way: "IT" in capitals becomes "information technology", "HOD" becomes "head department", "Semester V" becomes "semester 5", plurals and simple verb endings are folded.

**Grounding check (the refusal).** BM25 always returns *something*, even for "What are the canteen timings?", so its ranking alone cannot decide whether to answer. Instead, for the best section I measure **coverage**: the share of the question's key words (weighted by how rare they are, i.e. their idf) that actually appear in that section. Synonyms count ("cost" matches "fee"). If coverage is below **0.70**, the agent refuses. A word that appears in no document, such as "canteen", "wifi" or "principal", carries the highest weight, so a question about it is refused.

**Answer.** The agent copies the best-matching line(s) word for word and cites the document, section and URL. Nothing is generated, so nothing can be invented.

**Optional LLM.** With `--llm`, an LLM rewrites the answer as a sentence, but only from the retrieved sections, and only if it cites one of them by number. Otherwise the copied answer is shown. Out-of-scope questions are refused before the LLM is called.

## 3. What failed (and what I changed)

1. **BM25 score cannot decide when to refuse.** "Refuse if the BM25 score is low" sounds simpler, so I checked it across all 52 questions. It does not work: the answerable "When was KJSIT established?" scores only 3.1, while the out-of-scope "What is the average placement package for IT students?" scores 14.8, because it shares many words with the placements section. No single cut-off separates them. Coverage does: it asks whether the *whole* question is covered, so the missing word "average" pulls the score down.

2. **Common words counted as missing facts.** On the 12 development questions, "What is the *name* of the technical fest?" and "Which honours degrees can I *take*?" scored 0.57 and would have been refused, while "What is the hostel fee *per* year?" (not in the documents) scored 0.61. Adding these words to the stop-word list fixed both. After that, every answerable development question scored 1.00 and every unanswerable one stayed at or below 0.59, so I set the threshold to **0.70**, in the gap between them. The threshold was chosen on the development set only.

3. **First run on the 30-question test set: 23/30.** All 8 out-of-scope questions were correctly refused, but 7 answerable ones failed:
   - 6 were refused because of words that describe the *asking*, not the topic: "*full* address", "*closest* stations", "minor degrees *available*", "clubs students can *join*", "*taught* in semester 5". "Who *decides* the fees" did not match "fees are *decided*" in the document.
   - "Semester 5 and 6" did not match "Semesters V and VI".
   - "What *percentage* is needed in HSC?" matched "HSC *mark* sheets" in the documents list instead of "45% *marks*" in the eligibility rules: an answer, but the wrong one.

   Fixes, all general rather than per-question: a list of question-phrasing words, a small stemmer that also folds verb endings, roman numerals after "semester" turned into digits, and "%" turned into the word "percent".

4. **Fresh questions after the fixes: 8/10.** To check that the fixes were not just tuned to the test set, I wrote 10 new questions *before* running the fixed agent on them. Two were wrongly refused: "How many e-books does the library *have*?" ("have" was not a stop word) and "Which company *gave* the 13.8 LPA package?" ("gave" was not, although "give" was). I added the missing auxiliary verbs, mapped "sem" to "semester", and let the agent compare the top 5 sections instead of the top 3.

## 4. How it was measured

Each question set is a JSON file. Answerable questions list the facts the answer *must* contain (for example "Radhika Kotecha" or "1,83,500"). Out-of-scope questions must be refused. `eval/run_eval.py` runs every question, records the agent's full answer, and marks it RIGHT or WRONG with the reason. Results are saved as Markdown and CSV in `eval/`, and earlier runs are kept in `eval/history/`.

| Run | Answerable correct | Out-of-scope refused | Total | Wrong answers given |
|---|---|---|---|---|
| Dev set (12, used for tuning) | 7/7 | 5/5 | 12/12 | 0 |
| Test set v1 (30) | 15/22 | 8/8 | 23/30 (77%) | 1 |
| Fresh set before final fixes (10) | 4/6 | 4/4 | 8/10 | 0 |
| Test set, final (30) | 22/22 | 8/8 | 30/30 | 0 |
| Fresh set, final (10) | 6/6 | 4/4 | 10/10 | 0 |

**Read the final numbers with care.** The fixes were made after looking at the failures in these same sets, so 30/30 and 10/10 overstate how the agent will do on new questions. The honest estimate of performance on unseen questions is the first run on each set: **23/30** and **8/10**. Across all runs, the agent never answered an out-of-scope question; its typical mistake is refusing a question it could have answered, which is the safer error.

There are also 13 unit tests (`python -m unittest discover -s tests -v`). They check that every answer line is copied exactly from a document, that out-of-scope and prompt-injection questions are refused, and that the LLM step is discarded when it gives no citation, cites a section that does not exist, or the LLM server is down.

## 5. Known limitations

Found by asking extra questions after the final run:

- **Ambiguous questions get one guess.** "How many seats in computer engineering?" returns the PhD intake (15 seats) instead of asking "B.Tech or PhD?". The line itself says "PhD intake", but a hurried reader could be misled. This is the most important weakness.
- **Vague questions.** "What's the fee?" returns the line about who decides fees, not the fee table.
- **One line, not a summary.** "Tell me about the IT department" returns only the HOD line.
- **Questions made only of common words.** "Where is the college?" is refused, because after removing stop words nothing is left to search for ("What is the address of the college?" works).
- **Some answers need reasoning.** "What is the fee for the IT branch?" is refused, although the documents say the same fee table applies to all branches.
- **Keyword matching has no real understanding.** "comps" for Computer Engineering, or a question in Hindi or Marathi, will not match.
- **Information goes out of date.** The documents are a snapshot from 5 December 2026. Fees and intakes change every year.

## 6. Responsible use

- No personal data in the documents or in the prompts; questions are not logged or stored.
- Every answer cites its source; every document records where and when it was taken from.
- The agent refuses rather than guesses, and points to the official website.
- A person must check any change to the documents against the official source before it is published.

## 7. Next steps

- Ask a clarifying question when the top sections cover the question equally well (fixes the "seats" problem).
- Replace keyword matching with sentence embeddings so "comps" or paraphrases match, while keeping the coverage-based refusal.
- Grow the test set with real questions collected from students, keeping a held-out part that is never used for tuning.
