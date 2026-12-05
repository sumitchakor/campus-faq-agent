"""Text normalisation and tokenisation shared by the documents and the questions.

Both sides go through exactly the same steps, so a word in a question can only
match a word in a document if they normalise to the same token.
"""

import re

# Common English words that carry no meaning for retrieval, plus a few words
# that appear in almost every question about this college.
_STOPWORDS = """
    a an the of in on at to for from by with and or is are was were be been being
    am do does did done can could should would will shall may might must have has had having
    i me my mine we us our ours you your yours he him his she her they them their
    this that these those there here it its as about into than then so if not no
    any all some much many more most very just also only
    what which who whom whose when where why how
    tell please give gave given know need get got want let like take taken per name named called
    s t ll ve d re
    kjsit kjsieit somaiya college institute institution
"""

# Words that describe the *asking*, not the topic. Added after the first test
# run (v1), where "full address", "clubs can students join" and "which minor
# degrees are available" were refused because these words are not in the docs.
_QUESTION_FILLER = """
    available full complete exact exactly join joining taught teach required
    require detail details list mention mentioned currently
"""

# Abbreviations and spellings rewritten to one canonical form before tokenising.
# Order matters: longer patterns first.
_PHRASES = [
    (r"\bb\.?\s?tech\b", "btech"),
    (r"\bm\.?\s?tech\b", "mtech"),
    (r"\bph\.?\s?d\.?", "phd"),
    (r"\be\s?&\s?tc\b|\bextc\b|\bentc\b", "electronics telecommunication"),
    (r"\bai\s?&\s?ds\b|\baids\b", "artificial intelligence data science"),
    (r"\bh\.?o\.?d\.?(?=\W|$)|\bhod's\b|\bhods\b", "head department"),
    (r"\bdept\b\.?", "department"),
    (r"\bsems?\b", "semester"),
    (r"%", " percent"),
    (r"\bdse\b", "direct second year"),
]

# Question words mapped to the words the documents actually use.
# Each question token becomes a *group*: the token itself plus its synonyms.
_SYNONYMS = {
    "cost": ["fee"],
    "price": ["fee"],
    "charge": ["fee"],
    "pay": ["fee"],
    "seat": ["intake"],
    "intake": ["seat"],
    "accommodation": ["hostel"],
    "stay": ["hostel"],
    "salary": ["package", "lpa"],
    "package": ["lpa"],
    "ctc": ["package", "lpa"],
    "fest": ["festival"],
    "festival": ["fest"],
    "founded": ["established"],
    "start": ["established", "started"],
    "phone": ["number", "telephone", "contact"],
    "call": ["phone", "telephone"],
    "mail": ["email"],
    "email": ["mail"],
    "located": ["address", "location"],
    "location": ["address", "located"],
    "station": ["railway"],
    "train": ["railway", "station"],
    "closest": ["nearest"],
    "close": ["nearest"],
    "near": ["nearest"],
    "percentage": ["percent"],
    "eligible": ["eligibility"],
    "criteria": ["eligibility"],
    "book": ["library"],
    "subject": ["course", "curriculum"],
    "syllabus": ["curriculum", "course"],
    "scholarship": ["freeship"],
    "recruiter": ["company"],
    "company": ["recruiter"],
    "satellite": ["beliefsat"],
    "honor": ["honour"],
    "program": ["programme"],
    "course": ["programme"],
}

_ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7", "viii": "8"}
# "Semester V", "Semesters III and IV", "sem 5 to 6" -> digits, only next to the
# word semester, so the pronoun "I" is never turned into a number.
_SEMESTER = re.compile(
    r"\b(sem(?:ester)?s?)\s+((?:[ivx]+|\d)(?:\s*(?:,|and|to|&|-)\s*(?:sem(?:ester)?s?\s+)?(?:[ivx]+|\d))*)\b"
)


def _semester_digits(match):
    numbers = re.sub(r"\b[ivx]+\b", lambda m: _ROMAN.get(m.group(0), m.group(0)), match.group(2))
    return match.group(1) + " " + numbers


def normalise(text):
    # "IT" in capitals means Information Technology, not the pronoun "it".
    text = re.sub(r"\bIT\b", " information technology ", text)
    text = text.lower()
    text = re.sub(r"['’]s\b", "", text)  # possessive: "department's" -> "department"
    text = _SEMESTER.sub(_semester_digits, text)
    for pattern, replacement in _PHRASES:
        text = re.sub(pattern, " " + replacement + " ", text)
    return text


def stem(word):
    """A deliberately tiny stemmer: folds plurals and simple verb endings.

    "decides", "decided", "decide" -> "decid"; "fees" -> "fee"; "clubs" -> "club".
    It does not need to produce real words, only the same token on both sides.
    """
    if word.isdigit():
        return word
    if len(word) > 4 and word.endswith("ies"):
        word = word[:-3] + "y"
    elif len(word) > 4 and word.endswith(("sses", "ches", "shes", "xes")):
        word = word[:-2]
    elif len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    if len(word) > 5 and word.endswith("ed"):
        word = word[:-2]
    elif len(word) > 5 and word.endswith("ing"):
        word = word[:-3]
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]
    return word


STOPWORDS = set(_STOPWORDS.split()) | set(_QUESTION_FILLER.split())
_STOP_STEMS = {stem(w) for w in STOPWORDS}
SYNONYMS = {stem(k): [stem(v) for v in vals] for k, vals in _SYNONYMS.items()}


def tokens(text):
    """Normalised, stemmed content tokens of a piece of text."""
    words = re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", normalise(text))
    out = []
    for w in words:
        if w in STOPWORDS:
            continue
        w = stem(w)
        if w in _STOP_STEMS:
            continue
        out.append(w)
    return out


def query_groups(question):
    """Turn a question into groups of alternative tokens.

    A group is satisfied if any of its tokens appears in a passage. Duplicate
    groups are dropped so repeating a word does not inflate its weight.
    """
    groups = []
    seen = set()
    for t in tokens(question):
        if t in seen:
            continue
        seen.add(t)
        groups.append(list(dict.fromkeys([t] + SYNONYMS.get(t, []))))
    return groups
