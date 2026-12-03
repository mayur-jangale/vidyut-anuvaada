"""Verbless clauses beside a verbal one (a mixin of ``translate_core._Renderer``).

A nominative that the analysis leaves without a head is the subject of a sentence of its own when it has
a predicate (विधेय) or a negation of its own, and is not the missing subject of a verb: the copula is
supplied. शराणाम् अनृणो ऽस्मि ... न संशयः "I am debt-free ...; [there is] no doubt"; नातः पुण्यतरं दानम्
"gift [is] not holier than this"."""

from __future__ import annotations

from typing import Optional

Piece = tuple[str, Optional[int], str]
_CONNECTIVES = {"and", "but", "or", "then", "now", "thus", "if", "when", "so", "as"}


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


class NominalClauseMixin:
    def own_clause(self, i: int, verbs: list[int]) -> bool:
        """True for a headless nominative that heads a verbless clause beside the verbs."""
        w = self.words[i]
        m = w.morph
        if m is None or w.in_compound or self.role(i) != "कर्ता" or m.kind != "subanta" or m.vibhakti != "प्रथमा":
            return False
        if w.head is not None and 0 <= w.head < len(self.words):
            return False
        kids = self.children.get(i, [])
        if any(self.role(k) == "विधेय" for k in kids):
            return True
        return any(self.is_negation(k) for k in kids) and not any(self.lacks_subject(v, i) for v in verbs)

    def lacks_subject(self, v: int, s: int) -> bool:
        """True when verb ``v`` has no subject of its own and agrees with the third-person nominative ``s``."""
        vm, sm = self.words[v].morph, self.words[s].morph
        if vm is None or any(self.role(k) == "कर्ता" for k in self.children.get(v, [])):
            return False
        if vm.kind != "tinanta":
            return True
        plural = (sm.vacana or "एकवचन") != "एकवचन"
        return vm.purusha in (None, "प्रथमपुरुष") and plural == ((vm.vacana or "एकवचन") != "एकवचन")

    def copula(self, s: int) -> str:
        m = self.words[s].morph
        if m.lemma == "अस्मद्" and m.vacana == "एकवचन":
            return "[am]"
        plural = m.vacana in ("बहुवचन", "द्विवचन") or m.lemma == "युष्मद्"
        return "[are]" if plural else "[is]"

    def predicate_copula(self, v: int) -> str:
        """The supplied copula of a noun or adjective that stands as the verb, in the tense of the verse's
        verbs: "[was]" in a past narrative, else "[is]"; plural "[were]" / "[are]"."""
        m = self.words[v].morph
        past = any(w.morph is not None and w.morph.kind == "tinanta" and w.morph.lakara in ("लिट्", "लङ्", "लुङ्")
                   for w in self.words)
        plural = m.vacana in ("बहुवचन", "द्विवचन")
        return ("[were]" if plural else "[was]") if past else ("[are]" if plural else "[is]")

    def nominal_clause(self, s: int, keep_conn: bool) -> list[Piece]:
        """Subject, supplied copula, negation, predicates; or "[there is] no X" with no predicate."""
        kids = [k for k in self.children.get(s, []) if k not in self.used]
        preds = [k for k in kids if self.role(k) == "विधेय"]
        neg = next((k for k in kids if self.is_negation(k)), None)
        conns = [k for k in kids if self.role(k) == "अव्यय" and self.text(k) in _CONNECTIVES]
        self.used.update(conns + ([neg] if neg is not None else []))
        out: list[Piece] = [_p(self.text(k), k) for k in conns] if keep_conn else []
        mods = [k for k in kids if k not in preds and k != neg and k not in conns]
        if not preds and neg is None:
            return out + self.np(s, mods)
        if not preds:
            m = self.words[s].morph
            if self.indefinite(s):
                self.npi[s] = (self._indefinite_head(s), "head")
            for c in mods:
                if self.role(c) == "विशेषण" and self.indefinite(c):
                    self.npi[c] = ("at all", "post")
            there = "[there are]" if m.vacana in ("बहुवचन", "द्विवचन") else "[there is]"
            return out + [_p(there)] + self.no_phrase(neg, self.np(s, mods))
        out += self.np(s, mods) + [_p(self.copula(s))] + ([_p("not", neg)] if neg is not None else [])
        for n, k in enumerate(preds):
            piece = self.np(k)
            if piece and n:
                piece[0] = (piece[0][0], piece[0][1], ", ")
            out += piece
        return out
