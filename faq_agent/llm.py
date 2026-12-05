"""Optional LLM step. Uses only the Python standard library.

Works with any OpenAI-compatible chat completions endpoint, configured with
environment variables:

    LLM_BASE_URL   e.g. https://api.groq.com/openai/v1
                        https://generativelanguage.googleapis.com/v1beta/openai
                        http://localhost:11434/v1        (Ollama, runs offline)
    LLM_API_KEY    your key (any text for Ollama)
    LLM_MODEL      model name offered by that provider

Never put keys in the code or commit them to GitHub.
"""

import json
import os
import re
import urllib.error
import urllib.request

SYSTEM_PROMPT = (
    "You are the Campus FAQ assistant for the Department of Information Technology, "
    "K J Somaiya Institute of Technology. Answer the student's question using ONLY the "
    "numbered passages provided. Do not use any outside knowledge. "
    "Answer in one or two short sentences and cite the passage numbers you used, like [1]. "
    "If the passages do not contain the answer, reply with exactly: I don't know."
)


class LLMError(Exception):
    pass


def build_prompt(question, passages):
    blocks = []
    for i, p in enumerate(passages, start=1):
        blocks.append(f"[{i}] {p.doc_title} - {p.section}\n{p.text}")
    user = "Passages:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"
    return SYSTEM_PROMPT, user


def check_llm_reply(reply, n_passages):
    """Return (verdict, text, cited_indexes).

    verdict is "refused", "ok" (has at least one valid [n] citation) or "invalid".
    """
    text = (reply or "").strip()
    if not text:
        return "invalid", text, []
    if re.match(r"^\s*i\s+(do not|don['’]t)\s+know\b", text, re.IGNORECASE):
        return "refused", text, []
    cited = sorted({int(n) - 1 for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= n_passages})
    if not cited:
        return "invalid", text, []
    return "ok", text, cited


class OpenAICompatibleLLM:
    def __init__(self, base_url=None, api_key=None, model=None, timeout=30):
        self.base_url = (base_url or os.environ.get("LLM_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.environ.get("LLM_API_KEY", "")
        self.model = model or os.environ.get("LLM_MODEL", "")
        self.timeout = timeout
        missing = [n for n, v in (("LLM_BASE_URL", self.base_url), ("LLM_API_KEY", self.api_key),
                                  ("LLM_MODEL", self.model)) if not v]
        if missing:
            raise LLMError("missing environment variable(s): " + ", ".join(missing))

    def complete(self, system, user):
        body = json.dumps({
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + self.api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            raise LLMError(f"HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise LLMError(f"connection failed: {exc}") from exc
        except (KeyError, IndexError, ValueError) as exc:
            raise LLMError("unexpected response format") from exc
