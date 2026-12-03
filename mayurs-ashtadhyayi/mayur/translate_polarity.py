"""Negation and comparison for the template renderer (a mixin of ``translate_core._Renderer``).

- न with an indefinite (कश्चित्, कश्चन; the adverbs क्वचिद्, कदाचिद्, किंचिद्): English negates the noun
  phrase or takes the negative-polarity form: न कश्चिद् अतिवर्तते "no one surpasses", न किंचिद् पश्यति
  "does not see anything", न भयं किंचिद् "[there is] no fear at all", न क्वचिद् "not ... anywhere".
- A comparative (-तर, -ईयस्; अन्य, इतर) takes its standard in the ablative (2.3.42 पञ्चमी विभक्ते;
  अतस्, the ablative of इदम् by 5.3.7): पुण्यतरम् अतस् "holier than this", रामात् बलवत्तरः "stronger than Rāma".
"""

from __future__ import annotations

from typing import Optional

Piece = tuple[str, Optional[int], str]

INDEFINITES = frozenset({"कश्चित्", "कश्चन"})
# an indefinite adverb under negation -> its English negative-polarity form, and whether it ends the clause
NPI_ADVERBS = {"क्वचिद्": ("anywhere", True), "क्वचन": ("anywhere", True), "कुत्रचिद्": ("anywhere", True),
               "कदाचिद्": ("ever", False), "कदाचन": ("ever", False), "किंचिद्": ("at all", True),
               "किंचन": ("at all", True), "किञ्चिद्": ("at all", True)}
_COMPARATIVE_ENDS = ("तर", "ीयस्", "ेयस्", "ायस्", "ूयस्")
_OTHER_THAN = frozenset({"अन्य", "इतर"})
_COMPARATIVE_WORDS = frozenset({"more", "less", "better", "worse", "elder", "older", "younger", "superior",
                                "inferior", "higher", "lower", "greater"})
_NOT_COMPARATIVE = frozenset({"inner", "outer", "upper", "utter", "other", "under", "latter", "former"})  # आभ्यन्तर
NEGATIONS = frozenset({"not", "no"})


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


def is_comparative(lemma: str) -> bool:
    """A comparative stem (-तर, -ईयस्: 5.3.57) or अन्य / इतर, which take an ablative standard. A stem that only
    ends so is no comparative when the glossary gives it another sense (उत्तर "northern", अन्तर "interval",
    कातर "timid", दुस्तर "hard to cross"); one it does not gloss is a comparative when its stem without तर is a
    word the glossary knows as an adjective or a noun of quality (बलवत्तर: बलवत् "powerful"; सुखतर: सुख)."""
    if lemma in _OTHER_THAN:
        return True
    if not lemma.endswith(_COMPARATIVE_ENDS):
        return False
    from .gloss import _draft as draft_glosses
    table = draft_glosses()
    own = table.get(lemma)
    if own:  # अन्यतर "either" is a pronoun, भूयस् "more" an indeclinable: no standard in the ablative
        return _comparative_gloss(own[0]) and (len(own) < 2 or own[1] == "adj")
    base = table.get(lemma[:-2]) if lemma.endswith("तर") else None
    return base is None if not lemma.endswith("तर") else bool(base and len(base) > 1 and base[1] in ("adj", "noun"))


def _comparative_gloss(gloss: str) -> bool:
    first = gloss.lower().split()[0] if gloss.strip() else ""
    return first in _COMPARATIVE_WORDS or (first.endswith(("er", "ier")) and len(first) > 4
                                           and first not in _NOT_COMPARATIVE)


class PolarityMixin:
    def is_negation(self, k: int) -> bool:
        return self.role(k) == "अव्यय" and self.text(k) in NEGATIONS

    def indefinite(self, k: int) -> bool:
        m = self.words[k].morph
        return m is not None and m.kind == "subanta" and m.lemma in INDEFINITES

    def comparative(self, i: int) -> bool:
        m = self.words[i].morph
        return m is not None and m.kind == "subanta" and is_comparative(m.lemma)

    def standard(self, i: int, k: int) -> Optional[list[Piece]]:
        """'than X' for word ``k`` when it is the ablative standard of the comparative ``i``, else None."""
        if not self.comparative(i):
            return None
        km = self.words[k].morph
        if self.role(k) == "अव्यय" and km is not None and km.lemma == "अतस्":
            self.used.add(k)
            return [_p("than this", k)]
        if self.role(k) == "अपादान":
            return [_p("than")] + self.np(k)
        return None

    def trailing(self, i: int, k: int) -> list[Piece]:
        """What follows the head ``i`` for its dependent ``k``: the standard of a comparative ("than this"), an
        indefinite under negation ("at all"); else []."""
        if k in self.used:
            return []
        than = self.standard(i, k)
        if than is not None:
            return than
        if k in self.npi and self.npi[k][1] == "post":
            self.used.add(k)
            return [_p(self.npi[k][0], k)]
        return []

    def _indefinite_head(self, k: int) -> str:
        """"thing" / "one" after "no" ("nothing", "no one"); a plural is "none" ("no" + "ne"): न केचित् आगच्छन्ति
        "none come", never "no one come"."""
        m = self.words[k].morph
        return "thing" if m.linga == "नपुंसकलिङ्ग" else "ne" if m.vacana == "बहुवचन" else "one"

    def negative_subject(self, subj: list[int]) -> bool:
        """True when a negated clause's subject is or has an indefinite; the negation then goes on the subject
        ("no one", "no men at all") and the verb stays affirmative."""
        for s in subj:
            if self.indefinite(s):
                self.npi[s] = (self._indefinite_head(s), "head")
                return True
            mod = next((c for c in self.children.get(s, []) if self.role(c) == "विशेषण" and self.indefinite(c)), None)
            if mod is not None:
                self.npi[mod] = ("at all", "post")
                return True
        return False

    def negative_objects(self, objs: list[int]) -> None:
        """Indefinites among the objects of a negated verb: "anything", "anyone", "any"."""
        for k in objs:
            if self.indefinite(k):
                self.npi[k] = ("anything" if self._indefinite_head(k) == "thing" else "anyone", "head")
            for c in self.children.get(k, []):
                if self.role(c) == "विशेषण" and self.indefinite(c):
                    self.npi[c] = ("any", "pre")

    def no_phrase(self, neg: int, pieces: list[Piece]) -> list[Piece]:
        """'no' (the न) before a noun phrase; 'no' + 'thing' are written as one word."""
        if pieces and pieces[0][0] in ("thing", "ne"):
            pieces = [(pieces[0][0], pieces[0][1], "")] + pieces[1:]
        return [_p("no", neg)] + pieces

    def npi_adverb(self, k: int) -> Optional[tuple[str, bool]]:
        m = self.words[k].morph
        return NPI_ADVERBS.get(m.lemma) if m is not None else None
