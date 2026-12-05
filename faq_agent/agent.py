"""The Campus FAQ agent.

How a question is answered:
1. Retrieve: BM25 finds the 5 passages that best match the question.
2. Ground:   measure how much of the question's meaning (idf-weighted key
             words) the best passage actually contains. Below the threshold,
             the agent refuses with "I don't know" instead of guessing.
3. Answer:   copy the matching line(s) word for word from that passage and
             cite the document, section and source URL.
4. Optional: with --llm, an LLM rewrites the answer as a sentence, but only
             from the retrieved passages, and only if it cites one of them.
             Anything else falls back to the extractive answer in step 3.
"""

from dataclasses import dataclass, field
from typing import List, Optional

from .corpus import DEFAULT_DOCS_DIR, load_passages
from .retriever import BM25
from .text import query_groups, tokens

# Chosen on the development questions (eval/dev_questions.json), never on the
# test questions. See WRITEUP.md for how it was picked.
DEFAULT_THRESHOLD = 0.70
MAX_QUESTION_CHARS = 500
OFFICIAL_SITE = "https://kjsit.somaiya.edu.in/en"

REFUSAL = (
    "I don't know. I could not find this in the department documents I was given. "
    "Please check with the IT department office or the official website: " + OFFICIAL_SITE
)


@dataclass
class Source:
    title: str
    section: str
    url: str
    retrieved: str
    file: str


@dataclass
class Answer:
    question: str
    text: str
    refused: bool
    confidence: float
    sources: List[Source] = field(default_factory=list)
    mode: str = "extractive"
    note: Optional[str] = None

    def to_dict(self):
        return {
            "question": self.question,
            "answer": self.text,
            "refused": self.refused,
            "confidence": round(self.confidence, 3),
            "mode": self.mode,
            "note": self.note,
            "sources": [s.__dict__ for s in self.sources],
        }


class CampusFAQAgent:
    def __init__(self, docs_dir=DEFAULT_DOCS_DIR, threshold=DEFAULT_THRESHOLD, llm=None):
        self.passages = load_passages(docs_dir)
        self.index = BM25(self.passages)
        self.threshold = threshold
        self.llm = llm  # an object with .complete(system, user) -> str, or None

    # ---- helpers -------------------------------------------------------
    def _refuse(self, question, confidence, note=None):
        return Answer(question, REFUSAL, True, confidence, note=note)

    @staticmethod
    def _source(p):
        return Source(p.doc_title, p.section, p.source, p.retrieved, p.file)

    def _pick_lines(self, groups, passage):
        header = tokens(passage.doc_title + " " + passage.section)
        header_cov = self.index.coverage(groups, header)
        line_cov = [self.index.coverage(groups, header + lt) for lt in passage.line_tokens]
        best = max(line_cov)
        if best - header_cov < 0.05:
            # The heading alone answers the question (e.g. "what documents are
            # needed?"), so the whole section is the answer.
            return passage.lines[:6]
        return [l for l, c in zip(passage.lines, line_cov) if c >= best - 1e-9][:3]

    # ---- main entry point ----------------------------------------------
    def ask(self, question, use_llm=False):
        question = (question or "").strip()
        if not question:
            return self._refuse(question, 0.0, "Empty question.")
        if len(question) > MAX_QUESTION_CHARS:
            return self._refuse(question[:MAX_QUESTION_CHARS], 0.0, "Question too long.")

        groups = query_groups(question)
        if not groups:
            return self._refuse(question, 0.0, "No searchable words in the question.")

        hits = self.index.search(groups, top_k=5)
        if not hits:
            return self._refuse(question, 0.0, "No matching passage.")

        # Among the top 5 passages, keep the one that covers the question best.
        scored = [(self.index.coverage(groups, p.tokens), rank, p) for rank, (_, p) in enumerate(hits)]
        scored.sort(key=lambda x: (-x[0], x[1]))
        confidence, _, best = scored[0]
        if confidence < self.threshold:
            return self._refuse(question, confidence, "Best passage does not cover the question.")

        lines = self._pick_lines(groups, best)
        extractive = Answer(
            question,
            "\n".join(lines),
            False,
            confidence,
            sources=[self._source(best)],
        )

        if use_llm and self.llm is not None:
            return self._llm_answer(question, [p for _, _, p in scored], extractive)
        return extractive

    def _llm_answer(self, question, passages, fallback):
        from .llm import build_prompt, check_llm_reply, LLMError

        system, user = build_prompt(question, passages)
        try:
            reply = self.llm.complete(system, user)
        except LLMError as exc:
            fallback.note = f"LLM unavailable ({exc}); showing the extractive answer."
            return fallback
        verdict, text, cited = check_llm_reply(reply, len(passages))
        if verdict == "refused":
            return Answer(question, REFUSAL, True, fallback.confidence, mode="llm",
                          note="The LLM found no answer in the passages.")
        if verdict == "ok":
            return Answer(question, text, False, fallback.confidence,
                          sources=[self._source(passages[i]) for i in cited], mode="llm")
        fallback.note = "LLM reply had no valid citation; showing the extractive answer instead."
        return fallback
