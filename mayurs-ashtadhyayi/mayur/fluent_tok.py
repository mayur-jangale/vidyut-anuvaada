"""Tokens of the rule-based fluent layer and the small predicates its rules share."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from . import english
from .model import Reading, Word

PUNCT = {",", ";", ".", "?", "!", ":"}


@dataclass(frozen=True)
class Tok:
    text: str
    word: Optional[int] = None
    glue: bool = False  # written against the previous token with no space ("great" + "ness")




def _w(reading: Reading, t: Tok) -> Optional[Word]:
    return reading.words[t.word] if t.word is not None else None


def _is_name(w: Optional[Word]) -> bool:
    return bool(w and w.gloss and w.gloss[0].isupper())


def _pronoun(w: Optional[Word]) -> bool:
    return bool(w and w.morph and english.is_pronoun(w.morph.lemma))


def _sentence_start(toks: list[Tok], i: int) -> int:
    k = i
    while k > 0 and toks[k - 1].text not in (".", "?", "!", ";"):
        k -= 1
    return k


def _asked_with_do(toks, i: int, reading) -> bool:
    """True when do / does / did stands before the verb at ``i`` in its own clause (no finite verb between):
    "why does Rāma go?", "what does he do?" keep the bare verb."""
    for x in reversed(toks[_sentence_start(toks, i):i]):
        xm = reading.words[x.word].morph if x.word is not None else None
        if xm is not None and xm.kind == "tinanta":
            return False
        if x.text.lower() in ("does", "do", "did"):
            return True
    return False
