"""Rule-based fluent English: smooths the literal template without changing the analysis.

Offline and deterministic. The template (``Reading.translation`` + ``Reading.alignment``) is cut
into tokens; an aligned word is one token that carries its word index, everything else
(function words, punctuation, bracketed supplied words) has ``word=None``. Each rule is a small
pure function ``(tokens, reading) -> tokens`` that may insert, drop or move unaligned tokens,
re-order an aligned word with its neighbours, or re-word an aligned token, but never drops an aligned
word. The result is accepted only if every check in ``fluent_checks`` passes on it, beyond
what already failed on the template itself.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import Callable, Optional

from . import english
from .fluent_checks import Failure, Rendering, check_supplied, run_checks, unrendered
from .fluent_more import coordination, drop_particles, questions, unglossed  # noqa: F401  (rules of RULES)
from .fluent_tok import PUNCT, Tok, _asked_with_do, _is_name, _pronoun, _sentence_start, _w
from .model import Alignment, Reading, Word
from .translate_polarity import is_comparative
from .translate_words import KRT_NOUNS

NOTE_OK = "rule-based; checks passed"
_PIECE = re.compile(r"\[[^\]]*\]|[^\s,;.?!:\-\[\]“”]+|[,;.?!:\-“”]")
_AUX = {"is", "are", "am", "was", "were", "will", "shall", "do", "did", "does", "has", "have"}
_DET = {"such", "other", "same", "the", "a", "an", "this", "that", "these", "those", "my", "your", "his", "her", "its", "our", "their", "any",
        "all", "some", "no", "each", "every", "whose", "which"}
_DANGLING = {"and", "or", "but", "of", "to", "in", "by", "with", "from", "as", "for", "at", "on", "who", "which"}
_WH = {"who", "what", "whom", "whose", "which"}
_MASS = {"water", "fire", "speech", "dharma", "truth", "joy", "anger", "grief", "affection", "valour", "virtue",
         "knowledge", "austerity", "study", "patience", "battle", "fortune", "happiness", "wealth", "time"}
_NO_ARTICLE = {"someone", "anyone", "everyone", "something", "anything", "nothing", "everything", "one", "no one"}
_NOUN_SKIP = {"विशेषण", "समासपूर्वपद", "सम्बोधन", "क्रिया", "अव्यय", "सम्बन्ध"}
_ADJ = {"विशेषण", "विधेय"}
_AGENT_END = ("er", "or", "ist")
_DEGREE = ("तर", "तम", "ईयस्", "इष्ठ")  # 5.3.55-57: "holier" is a comparative, not an agent noun
_ADJ_WORDS = {"like", "equal", "good", "best", "great", "other", "dear", "fine", "firm", "such", "same", "all", "only",
              "noble", "wise", "high", "low", "steadfast", "clean", "well", "mahat", "large", "small", "many", "much"}
_PREP_START = ("of", "in", "by", "to", "from", "with", "for", "on", "at", "like", "as")


Rule = Callable[[list[Tok], Reading], list[Tok]]


# ---------------------------------------------------------------- tokens <-> text

def tokenize(reading: Reading) -> list[Tok]:
    """Template -> tokens; aligned spans stay whole, gaps are cut into words and punctuation."""
    text, out, pos = reading.translation, [], 0
    for a in sorted(reading.alignment, key=lambda x: x.start):
        out += [Tok(m) for m in _PIECE.findall(text[pos:a.start])]
        span = text[a.start:a.end]
        if span[:1].isupper() and not reading.words[a.word].gloss[:1].isupper() and a.start == 0:
            span = span[0].lower() + span[1:]  # a capital that only marks the sentence start
        out.append(Tok(span, a.word, glue=bool(out) and a.start == pos and out[-1].word is not None))
        pos = a.end
    return out + [Tok(m) for m in _PIECE.findall(text[pos:])]


def render(toks: list[Tok]) -> tuple[str, list[Alignment]]:
    """Text and exact spans of the aligned tokens."""
    out, spans = "", []
    for i, t in enumerate(toks):
        glued = i == 0 or t.glue or t.text in PUNCT | {"”"} or t.text == "-" or toks[i - 1].text in ("-", "“")
        out += ("" if glued else " ")
        if t.word is not None:
            spans.append(Alignment(t.word, len(out), len(out) + len(t.text)))
        out += t.text
    return out, spans


# ---------------------------------------------------------------- rules

def unbracket(toks, reading):
    """Supplied words lose their brackets ('[is]' -> 'is'); a supplied 'He is' stays lower case mid-sentence."""
    out = []
    for t in toks:
        if t.word is None and t.text.startswith("["):
            inner = t.text.strip("[]")
            first = inner.split()[0] if inner.split() else ""
            if first in ("He", "She", "They", "It", "We"):
                inner = inner[0].lower() + inner[1:]
            out += [Tok(p) for p in inner.split()]
        else:
            out.append(t)
    return out


def smooth_compounds(toks, reading):
    """Two-member compounds: dvandva 'a-b' -> 'a and b'; tatpurusha with an agent noun last -> 'b of a'."""
    toks = list(toks)
    for c in reading.compounds:
        if len(c.members) != 2:
            continue
        a, b = c.members
        pos = {t.word: i for i, t in enumerate(toks) if t.word is not None}
        if a not in pos or b not in pos or pos[b] != pos[a] + 2 or toks[pos[a] + 1].text != "-":
            continue
        i = pos[a]
        if c.samasa == "द्वन्द्व":
            toks[i + 1] = Tok("and")
        elif c.samasa == "तत्पुरुष" and reading.words[b].gloss.lower().endswith(_AGENT_END) \
                and toks[i + 2].text.lower().endswith(("er", "ers", "or", "ors", "ist", "ists")):
            toks[i:i + 3] = [toks[i + 2], Tok("of"), toks[i]]
    return toks


def possessive_names(toks, reading):
    """'<head phrase> of <Name>' -> '<Name>'s <head phrase>' for a one-word proper-name possessor."""
    toks = list(toks)
    i = 1
    while i < len(toks) - 1:
        t, w = toks[i + 1], _w(reading, toks[i + 1])
        if toks[i].text == "of" and toks[i].word is None and _is_name(w) and w.role == "सम्बन्ध" and w.head is not None \
                and not t.text.endswith("'s") and not _pronoun(w):  # "this worry of mine" stays
            if toks[i - 1].word != w.head or (i > 1 and toks[i - 2].text == "-") or _is_name(_w(reading, toks[i - 1])):
                i += 1
                continue
            j = i - 1
            while j > 0 and toks[j - 1].word is not None and reading.words[toks[j - 1].word].role == "विशेषण" \
                    and reading.words[toks[j - 1].word].head == w.head and toks[j - 1].text != "-" \
                    and not (j > 1 and toks[j - 2].text == "-"):
                j -= 1
            dem = toks[j - 1] if j > 0 else None  # स रामस्य भ्राता: the noun qualifies the pronoun said before it
            if any(_pronoun(_w(reading, x)) for x in toks[j:i]) or (
                    dem is not None and dem.word == reading.words[w.head].head and _pronoun(_w(reading, dem))):
                i += 1
                continue  # "that wife of Rāma", "that brother of Rāma": a demonstrative keeps the possessor after
            toks[j:i + 2] = [Tok(t.text + "'s", t.word)] + toks[j:i]
        i += 1
    return toks


def verb_agreement(toks, reading):
    """be-forms agree with the preceding subject; present 3rd singular verbs take -s."""
    toks = list(toks)
    for i, t in enumerate(toks):
        if t.word is None and t.text in ("is", "are", "am"):
            subj = next((x for x in reversed(toks[_sentence_start(toks, i):i]) if x.word is not None
                         and (reading.words[x.word].role == "कर्ता" or _pronoun(reading.words[x.word]))), None)
            m = reading.words[subj.word].morph if subj else None
            if m is not None and m.kind == "subanta":
                if english.is_pronoun(m.lemma) and subj.text.lower() == "i":
                    toks[i] = Tok("am")
                else:
                    toks[i] = Tok("are" if m.vacana in ("बहुवचन", "द्विवचन") or subj.text.lower() in ("you", "we", "they")
                                  else "is")
        w = _w(reading, t)
        m = w.morph if w else None
        before = toks[i - 1].text.lower() if i else ""
        if m and m.kind == "tinanta" and m.lakara == "लट्" and m.purusha == "प्रथमपुरुष" and m.vacana == "एकवचन" \
                and w.gloss and t.text.lower() == english.base(w.gloss.split()[0]) \
                and before not in ("not", "does", "do", "did", "to", "will", "should", "may", "would", "shall") \
                and not _asked_with_do(toks, i, reading):
            toks[i] = Tok(english.third_singular(t.text.lower()), t.word)
    return toks


def relative_clauses(toks, reading):
    """A relative pronoun (यद्) after a noun opens a clause set off by a comma."""
    out = []
    for i, t in enumerate(toks):
        w = _w(reading, t)
        restrictive = w is not None and w.role == "विशेषण" and bool(out) and out[-1].word == w.head  # "the man who gives up"
        if w and w.morph and w.morph.lemma == "यद्" and out and not restrictive and out[-1].text not in PUNCT | {"and", "or", "O", "he", "she", "they", "him", "her", "them", "those", "it", "“"} \
                and out[-1].text.lower() not in ("by", "to", "in", "with", "from", "of"):
            out.append(Tok(","))
        out.append(t)
    return out


def vocatives(toks, reading):
    """'O sage' is set off by commas."""
    out = []
    for i, t in enumerate(toks):
        w = _w(reading, t)
        glued = (i + 1 < len(toks) and toks[i + 1].text == "-") or (i and toks[i - 1].text == "-")
        if w and w.role == "सम्बोधन" and not w.in_compound and not glued:
            mod = bool(out) and out[-1].word is not None and reading.words[out[-1].word].head == t.word
            if out and out[-1].text not in PUNCT and out[-1].text != "O" and not mod:
                out.append(Tok(","))
            out.append(t)
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            nw = _w(reading, nxt) if nxt else None
            own = nw is not None and (nw.role == "सम्बोधन" or nw.head == t.word
                                      or (nw.compound is not None and nw.compound == w.compound))  # "O best of men"
            if nxt and nxt.text not in PUNCT and not (nxt.word is None and nxt.text in ("of", "in")) and not own:
                out.append(Tok(","))
            continue
        out.append(t)
    return out


def instrument_with(toks, reading):
    """An instrument of an active verb is "with" (with an arrow); "by" stays for agents and causes of participles."""
    out = list(toks)
    for i, t in enumerate(out[1:], 1):
        w = _w(reading, t)
        k = i - 1
        while k > 0 and out[k].word is None and out[k].text.lower() in _DET:  # "by his hand": the by stands before "his"
            k -= 1
        prev = out[k]
        if w and w.role == "करण" and prev.word is None and prev.text == "by" and w.head is not None \
                and 0 <= w.head < len(reading.words):
            h = reading.words[w.head].morph
            if h is not None and h.kind == "tinanta" and (h.prayoga or "") not in ("कर्मणि", "भावे"):
                out[k] = Tok("with")
    return out


def apposition(toks, reading):
    """Qualifiers that follow a proper name are set off by commas."""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        out.append(t)
        if _is_name(_w(reading, t)) and i + 1 < len(toks) and _w(reading, t).role != "भावलक्षण":  # "when Rāma had gone"
            j = i + 1
            while j < len(toks) and toks[j].word is not None and reading.words[toks[j].word].role == "विशेषण" \
                    and reading.words[toks[j].word].head == t.word:
                j += 1
            if j > i + 1:
                out += [Tok(",")] + toks[i + 1:j]
                if j < len(toks) and toks[j].text not in PUNCT:
                    out.append(Tok(","))
                i = j
                continue
        i += 1
    return out


def _hyphen_start(toks, j: int) -> int:
    """Index where the hyphenated chain that token ``j`` is the tail of begins ("weapon-hand": the "weapon")."""
    while j >= 2 and toks[j - 1].text == "-":
        j -= 2
    return j


def _qualifier_start(toks, i, t, reading) -> int:
    """The first token of the qualifiers before the noun ``t`` (at ``i``): its own qualifiers and compound members,
    and theirs ("supremely pleased king": the member qualifies the qualifier)."""
    j, inside = i, {t.word}
    while j > 0 and toks[j - 1].word is not None and toks[j - 1].text.lower() not in ("with", "without"):
        w = reading.words[toks[j - 1].word]
        if w.head not in inside or not (w.role == "विशेषण" or w.in_compound):
            break
        j -= 1
        inside.add(toks[j].word)
    return j


def _phrase_start(toks, i, t, reading) -> int:
    return _hyphen_start(toks, _qualifier_start(toks, i, t, reading))


def _no_article_context(toks, i: int, j: int, w, reading) -> bool:
    """True when the phrase from ``j`` to the noun at ``i`` takes no article: after a determiner, a possessive,
    "of" or "own" ("of own master"), before "one" ("by one great arrow"), after a preposition or a name, or with
    a name or genitive inside."""
    prev = toks[j - 1].text.lower() if j else ""
    if prev in _DET or prev.endswith("'s") or prev in ("of", "-", "own") or toks[j].text.lower() in _DET \
            or toks[j].text.lower().split()[0] == "one":
        return True
    if j and toks[j - 1].word is not None and (toks[j - 1].text.lower().split()[0] in _PREP_START
                                               or _is_name(_w(reading, toks[j - 1]))):
        return True
    return any(_is_name(_w(reading, x)) or (x.word is not None and reading.words[x.word].role == "सम्बन्ध")
               for x in toks[j:i])


def articles(toks, reading):
    """'the' / 'a' before singular common-noun phrases; never before names, pronouns, plurals or mass nouns."""
    ins: dict[int, str] = {}
    for i, t in enumerate(toks):
        w = _w(reading, t)
        m = w.morph if w else None
        if not (m and m.kind == "subanta" and w.gloss and not w.in_compound) or _pronoun(w):
            continue
        if any(0 <= i + 2 * d < len(toks) and toks[i + d].text == "after" and toks[i + 2 * d].text == t.text
               for d in (-1, 1)):
            continue  # "month after month" (8.1.4): no article on either
        if _is_name(w) and not (m.vacana == "बहुवचन" and t.text.endswith("s") and " " not in t.text):
            continue  # a plural name takes "the" (the Pāṇḍavas); a single name never does
        g = w.gloss.lower().split()[0]
        if (m.krt and (m.lemma, m.krt) not in KRT_NOUNS) or g in _ADJ_WORDS or (i and t.text[:1].isupper() and not _is_name(w)):
            continue  # (a participle used as a noun, गीतम् "a song", takes an article; a capital is a name: "Sanskrit")
        if w.role == "विधेय" and (not t.text.lower().endswith(_AGENT_END) or m.lemma.endswith(_DEGREE)
                                  or is_comparative(m.lemma)):
            continue  # "a protector", never "a holier"
        plural_name = _is_name(w) and m.vacana == "बहुवचन"
        if plural_name:
            ins[_phrase_start(toks, i, t, reading)] = "the"
            continue
        if w.role in _NOUN_SKIP or m.vacana != "एकवचन" or w.gloss.lower() in _MASS or m.vibhakti == "सम्बोधन":
            continue
        if t.text.lower().split()[0] in _MASS | {"this", "that"} or t.text.endswith(("ing",)) and w.role == "विधेय":
            continue
        if t.text.lower() in _NO_ARTICLE or t.text.lower().endswith(("ness", "hood", "ship")):
            continue
        j = _qualifier_start(toks, i, t, reading)
        if _no_article_context(toks, i, j, w, reading):
            continue
        first = toks[j].text.lstrip("[").lower()
        ins[j] = ("an" if first[:1] in "aeiou" else "a") if w.role == "विधेय" else "the"
    out: list[Tok] = []
    for i, t in enumerate(toks):
        if i in ins:
            out.append(Tok(ins[i]))
        out.append(t)
    return out


def tidy(toks, reading):
    """No dangling conjunctions or prepositions, no doubled commas, final punctuation, capitals."""
    ts = [t for t in toks if t.text]
    ends = {".", "?", "!"}
    close = bool(ts) and ts[-1].text == "”"
    if close:
        ts.pop()
    asks = bool(ts) and ts[-1].text == "?"
    while ts and ts[-1].text in ends | {",", ";"}:
        ts.pop()
    while ts and ts[-1].word is None and ts[-1].text.lower() in _DANGLING | {"O"}:
        ts.pop()
    while ts and ts[0].word is None and ts[0].text.lower() in {"and", "or", "but", ",", ";"}:
        ts.pop(0)
    out: list[Tok] = []
    for t in ts:
        if t.text in {",", ";"} and out and out[-1].text in {",", ";"}:
            continue
        out.append(t)
    if out:
        out.append(Tok("?" if asks else "."))
        out += [Tok("”")] if close else []
    cap = True
    for i, t in enumerate(out):
        if cap and t.text[:1].isalpha():
            out[i] = replace(t, text=t.text[0].upper() + t.text[1:])
        cap = t.text in ends if t.text in PUNCT else (cap and not t.text[:1].isalpha())
    return out


RULES: tuple[Rule, ...] = (unbracket, unglossed, drop_particles, instrument_with, smooth_compounds, possessive_names, verb_agreement, relative_clauses,
                           vocatives, apposition, coordination, questions, articles, tidy)


# ---------------------------------------------------------------- driver

def _renderings(toks: list[Tok]) -> list[Rendering]:
    return [Rendering(t.word, t.text) for t in toks if t.word is not None]


def _failures(reading: Reading, text: str, toks: list[Tok], exact=None) -> list[Failure]:
    return run_checks(reading, text, _renderings(toks), {}, exact)[1]


def rewrite(reading: Reading) -> tuple[Reading, list[Alignment]]:
    """A copy of ``reading`` with ``reworded`` filled, and the exact spans of the aligned words in it.

    ``translation`` and ``alignment`` are untouched. If a check fails that the template itself passes,
    ``reworded`` stays empty and ``reworded_note`` names the check.
    """
    if not reading.translation or not reading.alignment:
        return reading, []
    unmarked = check_supplied(reading)
    if unmarked:
        return replace(reading, reworded="", reworded_note=f"rule-based; check failed: {unmarked[0]}"), []
    base = tokenize(reading)
    toks = base
    for rule in RULES:
        toks = rule(toks, reading)
    text, spans = render(toks)
    aligned = sorted(t.word for t in toks if t.word is not None)
    if aligned != sorted(a.word for a in reading.alignment if not unrendered(reading, a.word)):
        return replace(reading, reworded="", reworded_note="rule-based; check failed: alignment: an aligned word was lost"), []
    template = [Rendering(a.word, reading.translation[a.start:a.end]) for a in reading.alignment]
    already = {str(f) for f in run_checks(reading, reading.translation, template, {}, reading.alignment)[1]}
    new = [f for f in _failures(reading, text, toks, spans) if str(f) not in already]
    if new:
        return replace(reading, reworded="", reworded_note=f"rule-based; check failed: {new[0]}"), []
    return replace(reading, reworded=text, reworded_note=NOTE_OK), spans
