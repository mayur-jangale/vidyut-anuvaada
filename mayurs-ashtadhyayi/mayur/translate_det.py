"""Number, determiners and pronoun forms inside a noun phrase (a mixin of ``translate_core._Renderer``).

* Number that English marks otherwise than by "-s": a cardinal is never pluralised ("by two", not "by two
  twos"); the dual of a pair of body parts is a plain plural ("feet"); a dual द्वन्द्व counts its two members
  ("desire and anger", not "desire and two angers"); पितरौ is "parents" (1.2.70 पिता मात्रा, एकशेष); बहु in the
  plural is "many".
* कश्चित् / किंचित् as a determiner: "some men", and "any" where the clause is negated.
* A noun said twice in a row means "each one in turn" (8.1.4 नित्यवीप्सयोः): मासि मासि "month after month".
* An adjective or बहुव्रीहि that stands for a noun gets a bracketed head: "[those] eager to fight", "[those]
  of great chariots", "great-armed [one]".
  A lemma glossed as an adjective that has a noun sense in the glossary takes it there: वरान् "boons".
* A pronoun as the first member of a genitive तत्पुरुष is the possessive: मत्कोप "my anger"; the qualifier of a
  possessive pronoun follows the noun: "my anger, [of me] hungry".
* A possessive with a demonstrative follows the noun: "this worry of mine", "that wife of Rāma".
* A demonstrative pronoun whose qualifier (or agreeing neighbour with the same role) is a common noun is that
  noun's determiner: स ... वानरर्षभः "that monkey-bull", स शब्दः "that sound".
* An unglossed qualifier of a title noun is its name: "vulture Jaṭāyuṣa"; an adjective with a complement
  follows its noun: "demons furnished with harness"."""

from __future__ import annotations

from typing import Optional

from . import english
from .gloss import _draft as draft_glosses
from .translate_words import ADJ_FIRST, PAIRED, PERSON_NOUNS, TITLE_NOUNS

Piece = tuple[str, Optional[int], str]
CARDINALS = frozenset("""two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen both""".split())
EKASESHA_DUAL = {"पितृ": "parents", "श्वशुर": "parents-in-law"}  # 1.2.70 पिता मात्रा, 1.2.71 श्वशुरः श्वश्र्वा
ABSOLUTE = {"my": "mine", "your": "yours", "his": "his", "her": "hers", "our": "ours", "their": "theirs"}
COMPOUND_PRONOUN = {"मद्": "my", "मत्": "my", "त्वद्": "your", "त्वत्": "your", "अस्मद्": "our", "अस्मत्": "our",
                    "युष्मद्": "your", "युष्मत्": "your"}
TIME_NOUNS = frozenset({"day", "month", "year", "night", "moment", "season", "morning", "evening", "hour",
                        "fortnight", "week"})
INDEFINITE = frozenset({"कश्चित्", "किंचित्", "किञ्चित्", "कश्चन", "किंचन"})
NEGATORS = frozenset({"न", "नहि", "नैव", "नो"})
DEMONSTRATIVES = frozenset({"तद्", "एतद्", "इदम्", "अदस्"})
NOMINAL_ROLES = frozenset({"कर्ता", "कर्म", "करण", "सम्प्रदान", "अपादान", "अधिकरण", "सम्बोधन", "सम्बन्ध"})
_ADJ_SUFFIX = ("ful", "ous", "ive", "less", "ish")
_COMPLEMENT = frozenset({"with", "to", "of", "in", "by", "for", "from", "at", "on"})
QUANTIFIERS = frozenset({"all", "both", "many", "some", "any"})
CONNECTIVES = frozenset({"and", "but", "or", "then", "now", "thus", "if", "when", "so", "as", "also"})
_PARTICIPLES = frozenset({"क्त", "क्तवतु", "शतृ", "शानच्"})
_PLURAL = ("बहुवचन", "द्विवचन")


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


def draft_kind(lemma: str) -> str:
    """The word class the glossary gives a lemma ('noun', 'adj', 'num', ...), or ''."""
    hit = draft_glosses().get(lemma)
    return hit[1] if hit and len(hit) > 1 else ""


def adjective_gloss(gloss: str, lemma: str) -> bool:
    """True when the English gloss is an adjective: by the glossary's class, else by its form."""
    first = gloss.split(" ")[0].lower() if gloss else ""
    if not first or gloss[:1].isupper():
        return False
    kind = draft_kind(lemma)
    if kind:
        return kind == "adj"
    return first in ADJ_FIRST or first.endswith(_ADJ_SUFFIX)


def postpositive(gloss: str) -> bool:
    """True for an adjective gloss with a complement ("furnished with harness", "eager to fight"), which
    English puts after its noun."""
    words = gloss.split()
    return len(words) > 2 and not gloss[:1].isupper() and words[1] in _COMPLEMENT


def supplied_head(vacana: Optional[str]) -> str:
    """The bracketed noun an adjective standing alone stands for: "[one]", "[the two]", "[those]"."""
    return "[those]" if vacana == "बहुवचन" else "[the two]" if vacana == "द्विवचन" else "[one]"


class DeterminerMixin:
    def number_text(self, i: int, g: str) -> str:
        """English for a noun whose number English marks otherwise than by "-s", else ''."""
        m = self.words[i].morph
        dual = m.vacana == "द्विवचन"
        if dual and (m.stem or m.lemma) in EKASESHA_DUAL:
            return EKASESHA_DUAL[m.stem or m.lemma]
        if g in CARDINALS:
            return g
        if g == "much" and m.vacana == "बहुवचन":
            return "many"
        if dual and self.samasa(i) == "द्वन्द्व" and len(self.members(i)) == 1:
            return g  # the two members are the two: "desire and anger"
        counted = any(self.words[c].gloss in CARDINALS for c in self.children.get(i, []))
        if dual and g[:1].islower() and (g in PAIRED or counted):
            return english.plural(g)  # "feet", not "two feet"; "two sons", not "two two sons"
        return ""

    def negated(self, i: int) -> bool:
        """True when न (or नहि ...) hangs on word ``i`` or on a word above it in its clause."""
        seen: set[int] = set()
        while i is not None and 0 <= i < len(self.words) and i not in seen:
            seen.add(i)
            if any(self.words[c].morph is not None and self.words[c].morph.lemma in NEGATORS
                   for c in self.children.get(i, [])):
                return True
            if self.role(i) == "क्रिया":
                return False
            i = self.words[i].head
        return False

    def indefinite_text(self, i: int) -> str:
        """कश्चित् / किंचित्: "some" before a noun ("any" when negated), "someone" / "something" alone."""
        m = self.words[i].morph
        if m is None or m.lemma not in INDEFINITE:
            return ""
        neg = self.negated(i)
        if (self.role(i) == "विशेषण" and not self.pronoun_head(i)) or m.vacana == "बहुवचन":
            return "any" if neg else "some"  # "some men"; with a pronoun for its head it stands alone: यत् किंचित्
        thing = m.linga == "नपुंसकलिङ्ग"
        return ("anything" if thing else "anyone") if neg else ("something" if thing else "someone")

    def pronoun_head(self, i: int) -> bool:
        """True when the head of word ``i`` is a pronoun (यद्, तद्, किम्), before which no determiner stands."""
        h = self.words[i].head
        hm = self.words[h].morph if h is not None and 0 <= h < len(self.words) else None
        return hm is not None and english.is_pronoun(hm.lemma)

    def vipsa_partner(self, i: int) -> Optional[int]:
        """The word that repeats noun ``i`` next to it (मासि मासि), or None (8.1.4 नित्यवीप्सयोः)."""
        w = self.words[i]
        m = w.morph
        if m is None or m.kind != "subanta" or w.in_compound or w.compound is not None \
                or self.role(i) in ("विशेषण", "विधेय") or english.is_pronoun(m.lemma):
            return None
        for j in (i - 1, i + 1):
            if 0 <= j < len(self.words):
                o = self.words[j]
                if o.form == w.form and o.gloss == w.gloss and o.morph is not None and o.morph.lemma == m.lemma \
                        and o.morph.vibhakti == m.vibhakti and not o.in_compound and o.compound is None:
                    return None if self.has_dependents(i) or self.has_dependents(j) else j
        return None

    def has_dependents(self, i: int) -> bool:
        """True when word ``i`` has a dependent not yet said: महति गृहे गृहे keeps "in great house in house", not
        "in house after house great"."""
        return any(c not in self.used for c in self.children.get(i, []))

    def vipsa_pieces(self, i: int, j: int) -> list[Piece]:
        """"month after month": the repeated noun, each word aligned to its own rendering."""
        a, b = sorted((i, j))
        self.used.update((a, b))
        return [_p(self.noun_text(a), a), _p("after"), _p(self.noun_text(b), b)]

    def time_repeat(self, i: int) -> bool:
        """A repeated noun of time takes no preposition: "month after month", not "in month after month". Only when
        that rendering is used: the pair is still unsaid (शुभे दिने दिने keeps "in auspicious day in day", never
        "in auspicious day day")."""
        if i in self.used or self.words[i].gloss not in TIME_NOUNS:
            return False
        twin = self.vipsa_partner(i)
        return twin is not None and twin not in self.used

    def stands_alone(self, i: int) -> bool:
        """An adjective, participle or बहुव्रीहि that is itself the noun of its phrase (it has a case role)."""
        w = self.words[i]
        m = w.morph
        if m is None or m.kind != "subanta" or w.in_compound or self.role(i) not in NOMINAL_ROLES:
            return False
        if english.is_pronoun(m.lemma) or not w.gloss or w.gloss[:1].isupper() or self.possessed_noun(i):
            return False
        return True

    def noun_sense(self, i: int) -> str:
        """The glossary's noun sense of a lemma glossed as an adjective, where the word is itself the noun of
        its phrase: वरान् प्राप्य "having obtained boons", not "bests"; else ''."""
        w = self.words[i]
        m = w.morph
        if m is None or m.krt or not w.gloss or self.members(i) or not self.stands_alone(i) \
                or self.role(i) == "सम्बोधन" or self.partitive(i):
            return ""  # "O best of weapon-bearers" keeps the adjective
        first = w.gloss.split()[0].lower()
        if not (first in ADJ_FIRST or first.endswith(_ADJ_SUFFIX)):
            return ""
        hit = draft_glosses().get(m.lemma)
        return hit[0] if hit and len(hit) > 1 and hit[1] == "noun" and hit[0] != w.gloss else ""

    def partitive(self, i: int) -> bool:
        """True when a plural genitive picks word ``i`` out of a group (2.3.41 यतश्च निर्धारणम्): "best of men"."""
        return any(self.role(c) == "सम्बन्ध" and self.words[c].morph is not None
                   and self.words[c].morph.vacana == "बहुवचन" for c in self.children.get(i, []))

    def group_of(self, k: int) -> bool:
        """True for a plural genitive of a common noun of persons, which English gives with "of": "best of men",
        "lord of men" (a name keeps "'s": "Pāṇḍavas' army")."""
        w = self.words[k]
        return bool(w.morph and w.morph.vacana == "बहुवचन" and w.gloss[:1].islower())

    def adjective_head(self, i: int) -> str:
        """The supplied head of a plural adjective or participle used as a noun ("[those] learned"), else ''."""
        w = self.words[i]
        m = w.morph
        if not self.stands_alone(i) or m.vacana not in _PLURAL or self.members(i) or self.krt_noun(i) \
                or self.own_noun(i):
            return ""
        verbal = bool(m.krt) and w.gloss_source != "own"  # the gloss is the root's: "bewildered", not "son"
        if (verbal and m.krt in _PARTICIPLES) or (not verbal and adjective_gloss(w.gloss, m.lemma)):
            return supplied_head(m.vacana)
        return ""

    def said_of_noun(self, i: int) -> bool:
        """An adjective or participle with its own noun hanging on it (योधेषु विमुखेषु): its number is the
        noun's, so it is not made plural ("averse", not "averses")."""
        w = self.words[i]
        m = w.morph
        if m is None or not w.gloss or not self.own_noun(i):
            return False
        return m.krt in _PARTICIPLES or adjective_gloss(w.gloss, m.lemma)

    def own_noun(self, i: int) -> bool:
        """True when a nominal in the same case hangs on word ``i`` (अमात्येषु भिन्नेषु, an absolute construction):
        the adjective is said of that noun and stands for no other."""
        m = self.words[i].morph
        return any(self.role(c) not in ("विशेषण", "अव्यय") and self.words[c].morph is not None
                   and self.words[c].morph.kind == "subanta" and self.words[c].morph.vibhakti == m.vibhakti
                   for c in self.children.get(i, []))

    def compound_owner(self, i: int, mem: list[int]) -> list[Piece]:
        """[('my', member)] when the one member before ``i`` in a तत्पुरुष is अस्मद् / युष्मद् (मत्कोप "my anger")."""
        if len(mem) != 1 or self.samasa(i) != "तत्पुरुष":
            return []
        w = self.words[mem[0]]
        if w.morph is None or w.morph.lemma not in ("अस्मद्", "युष्मद्"):
            return []
        owner = COMPOUND_PRONOUN.get(w.form) or COMPOUND_PRONOUN.get(w.morph.stem or "")
        if not owner:
            return []
        self.used.add(mem[0])
        return [_p(owner, mem[0])]

    def owner_after(self, poss: list[Piece], dems: list[Piece]) -> tuple[list[Piece], list[Piece]]:
        """(possessives that stay in front, what follows the noun): with a demonstrative a possessive pronoun
        follows its noun, "this worry of mine", never "my this worry"; so does a name, "that wife of Rāma"."""
        if not dems or not poss:
            return poss, []
        out: list[Piece] = [_p("of")]
        for text, idx, sep in poss:
            pm = self.words[idx].morph if idx is not None else None
            if text.lower() in ABSOLUTE and pm is not None and english.is_pronoun(pm.lemma):
                out += [_p(ABSOLUTE[text.lower()], idx), _p("and")]
            elif text.endswith(("'s", "s'")):
                out += [(text[:-2] if text.endswith("'s") else text[:-1], idx, sep), _p("and")]
            else:
                out.append((text, idx, sep))
        if out[-1][0] != "and":
            return poss, []  # a possessive phrase that does not end in a possessor: left as it was
        return [], out[:-1]

    def owner_qualifiers(self, k: int) -> list[Piece]:
        """The qualifiers of a possessive pronoun ``k``, after the noun it owns, with the owner supplied:
        मम भोक्तुकामस्य कोपम् "my anger, [of me] wishing to eat,"; [] when it has none."""
        quals = [q for q in self.children.get(k, []) if q not in self.used and self.role(q) == "विशेषण"]
        if not quals:
            return []
        m = self.words[k].morph
        out: list[Piece] = [_p(",", None, ""), _p(f"[of {english.pronoun(m.lemma, m.linga, m.vacana, None, force_acc=True)}]")]
        for q in quals:
            out += self.np(q)
        return out + [_p(",", None, "")]

    def common_noun(self, k: int) -> bool:
        """A qualifier that is an ordinary noun ("bull", "sound"), not an adjective, participle or name."""
        w = self.words[k]
        m = w.morph
        if m is None or m.kind != "subanta" or m.krt or not w.gloss or w.gloss[:1].isupper():
            return False
        if english.is_pronoun(m.lemma) or self.bahu_compound(k) is not None:
            return False
        last = w.gloss.lower().split()[-1]
        return draft_kind(m.lemma) == "noun" or last in TITLE_NOUNS or last in PERSON_NOUNS

    def demonstrative_noun(self, i: int, kids: list[int]) -> Optional[int]:
        """The one common noun that qualifies the demonstrative pronoun ``i`` (स ... वानरर्षभः), else None."""
        m = self.words[i].morph
        if m is None or m.lemma not in DEMONSTRATIVES or self.role(i) in ("विशेषण", "सम्बन्ध", "विधेय"):
            return None
        nouns = [k for k in kids if k not in self.used and self.role(k) == "विशेषण" and self.common_noun(k)
                 and self.words[k].morph.vibhakti == m.vibhakti]
        return nouns[0] if len(nouns) == 1 else self.agreeing_neighbour(i)

    def agreeing_neighbour(self, i: int) -> Optional[int]:
        """A common noun next to the demonstrative subject ``i`` with the same head, case, number and gender (स
        शब्दः, both subjects of one verb): the two name one thing, "that sound"; else None. Only the nominative
        subject: two objects of one verb are two things (1.4.51 अकथितं च: तं ग्रामं नयति "leads him to the village")."""
        m = self.words[i].morph
        h = self.words[i].head
        if h is None or not 0 <= h < len(self.words) or self.role(i) != "कर्ता" or m.vibhakti != "प्रथमा":
            return None
        for k in (i - 1, i + 1):
            if not 0 <= k < len(self.words) or k in self.used or self.words[k].head != h:
                continue
            km = self.words[k].morph
            if self.role(k) == self.role(i) and self.common_noun(k) and \
                    (km.vibhakti, km.vacana, km.linga) == (m.vibhakti, m.vacana, m.linga):
                return k
        return None

    def demonstrative_phrase(self, i: int, k: int, kids: list[int]) -> list[Piece]:
        """"and that monkey-bull, wishing to see Sītā,": the pronoun is the determiner of its noun."""
        m = self.words[i].morph
        dem = english.pronoun(m.lemma, m.linga, m.vacana, m.vibhakti, demonstrative=True) or "that"
        conn: list[Piece] = []
        rest: list[Piece] = []
        for x in kids:
            if x in self.used or x == k:
                continue
            if self.role(x) == "अव्यय" and not self.children.get(x):
                conn += self.np(x)
                continue
            body = self.np(x) if self.role(x) == "विशेषण" else self.case_phrase(x)
            rest += ([_p(",", None, "")] + body) if body else []
        self.dem_of[k] = _p(dem, i)  # np_body of the noun puts it first and a possessive after: "that son of his"
        body = self.np(k)
        return conn + body + (rest + [_p(",", None, "")] if rest else [])

    def unglossed_name(self, k: int, i: int) -> list[Piece]:
        """An unglossed qualifier of a title noun is its name, after it and capitalised ("vulture Jaṭāyuṣa",
        not "jaṭāyuṣa vulture"); [] when ``k`` is not one."""
        w = self.words[k]
        m = w.morph
        head = (self.words[i].gloss or "").lower().split()
        if w.gloss or m is None or m.kind != "subanta" or m.krt or self.members(k) or self.heavy(k) \
                or not head or head[-1] not in TITLE_NOUNS or english.is_pronoun(m.lemma):
            return []
        out = self.np(k)
        return [(t[:1].upper() + t[1:], idx, sep) if idx == k else (t, idx, sep) for t, idx, sep in out]

    def bahu_head(self, i: int, bv: bool, ed: bool) -> tuple[list[Piece], list[Piece]]:
        """(before, after): the bracketed head of a बहुव्रीहि that stands for a noun: "[one] of great
        strength", "great-armed [one]"."""
        if not (bv and self.stands_alone(i)):
            return [], []
        head = [_p(supplied_head(self.words[i].morph.vacana))]
        return ([], head) if ed else (head, [])

    def with_adjective_head(self, i: int, dems: list[Piece], adjs: list[Piece], poss=()) -> list[Piece]:
        """The qualifiers of a plural adjective used as a noun with its bracketed head before them, after a
        quantifier: "[those] wicked", "all [those] learned"; unchanged when a demonstrative heads it, or a
        possessive (the head then follows: ``owned_head``)."""
        made = "" if dems or poss else self.adjective_head(i)
        if not made:
            return adjs
        k = 0
        while k < len(adjs) and (adjs[k][0] in QUANTIFIERS or adjs[k][0] in CONNECTIVES):
            k += 1  # "and all [those] learned"
        return adjs[:k] + [_p(made)] + adjs[k:]

    def owned_head(self, i: int, dems: list[Piece], poss: list[Piece]) -> list[Piece]:
        """The bracketed head after a plural adjective used as a noun that a possessive owns: मम प्रियाः "my dear
        [ones]", never "my [those] dear"; [] otherwise."""
        if dems or not poss or not self.adjective_head(i):
            return []
        return [_p("[ones]" if self.words[i].morph.vacana == "बहुवचन" else "[two]")]
