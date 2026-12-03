"""किम् as a question particle beside a finite verb (a mixin of ``translate_core._Renderer``).

Not an object of the verb (that is "what": किं करोषि "what do you do?"), किम् asks about the whole clause.
With न it asks for assent: किं न बिभेषि "do [you] not fear?", the auxiliary rendering the particle; without
न it asks for the reason: किं तुदसि "why do [you] strike?"."""

from __future__ import annotations

from typing import Optional

from . import english

Piece = tuple[str, Optional[int], str]
_ASKS = {"लट्": "", "लङ्": "did", "लिट्": "did", "लुङ्": "did", "लृट्": "will", "लुट्": "will"}


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


class QuestionMixin:
    def question_particle(self, v: int, k: int) -> bool:
        """True for किम् as a particle (role अव्यय) on an active finite verb that can be asked with do / did / will."""
        m, km = self.words[v].morph, self.words[k].morph
        head = self.words[v].head
        if head is not None and 0 <= head < len(self.words):
            return False  # a verb hung on another is rendered inside that clause
        return (km is not None and km.lemma in ("किम्", "क") and self.role(k) == "अव्यय" and m is not None
                and m.kind == "tinanta" and (m.prayoga or "कर्तरि") == "कर्तरि" and (m.lakara or "लट्") in _ASKS
                and self.text(v) not in ("be", "is", "are", "am"))

    def wh_question(self, v: int, wh: int, parts: tuple[list[Piece], ...]) -> list[Piece]:
        """"what did they do?", "having reached his feet, what will I say?": an absolutive leads, then the
        question word, the auxiliary, the subject and the bare verb; ``parts`` as for ``question``."""
        subj, adv, pre, post = parts
        m = self.words[v].morph
        sg3 = m.vacana not in ("बहुवचन", "द्विवचन") and m.purusha not in ("उत्तमपुरुष", "मध्यमपुरुष")
        lak = m.lakara or "लट्"
        aux = self.mood_word(v, lak) or _ASKS.get(lak, "") or ("does" if sg3 else "do")  # "what could he do?"
        base = english.base(self.text(v))
        base = "do" if base == "make" and self.text(wh) == "what" else base
        lead = pre + [_p(",", None, "")] if pre else []
        return lead + self.np(wh) + [_p(aux)] + subj + adv + [_p(base, v)] + post

    def question(self, v: int, q: int, neg: Optional[int], parts: tuple[list[Piece], ...]) -> list[Piece]:
        """"do [you] not fear ...?" (with न) or "why do [you] strike ...?"; ``parts`` = (subject, adverbs,
        absolutives, after the verb)."""
        subj, adv, pre, post = parts
        m = self.words[v].morph
        aux = _ASKS[m.lakara or "लट्"]
        if not aux:
            sg3 = m.vacana not in ("बहुवचन", "द्विवचन") and m.purusha not in ("उत्तमपुरुष", "मध्यमपुरुष")
            aux = "does" if sg3 else "do"
        self.used.add(q)
        lead = pre + [_p(",", None, "")] if pre else []
        ask = [_p(aux, q)] if neg is not None else [_p("why", q), _p(aux)]
        nots = [_p("not", neg)] if neg is not None else []
        return lead + ask + subj + nots + adv + [_p(english.base(self.text(v)), v)] + post
