"""Noun phrases for the template renderer (a mixin of ``translate_core._Renderer``).

A phrase is: possessive pronoun, demonstrative, adjectives, a title noun (before a name), the head,
then what trails: a one-word name in apposition, genitives, case phrases, and a participle (or any
qualifier) that has dependents of its own, set off by commas ("that king Daśaratha, bound by the noose of
dharma, ...")."""

from __future__ import annotations

from typing import Optional

from . import english
from .translate_det import postpositive
from .translate_words import FINAL as _FINAL, PERSON_NOUNS, TITLE_NOUNS, WITH_LEMMAS, WITH_WORDS

Piece = tuple[str, Optional[int], str]
_PAIRED = {"arm", "eye", "hand", "shoulder", "ear", "foot", "tooth", "leg", "thigh", "cheek"}
_LIKE = {"सदृश", "सम", "तुल्य"}
_TO = {"सम", "तुल्य"}
_JOINERS = {"and", "or", "but"}


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


def possessive(pieces: list[Piece]) -> list[Piece]:
    """The same pieces with 's on the last one: [Daśaratha] -> [Daśaratha's]."""
    if not pieces:
        return pieces
    t, idx, sep = pieces[-1]
    return pieces[:-1] + [(t + ("'" if t.endswith("s") else "'s"), idx, sep)]


class NounPhraseMixin:
    def is_person(self, k: int) -> bool:
        w = self.words[k]
        g = (w.gloss or "").lower()
        return bool(w.gloss) and (w.gloss[:1].isupper() or g in PERSON_NOUNS) and not w.in_compound

    def heavy(self, k: int) -> bool:
        """A qualifier with dependents of its own (an object, an instrument, a genitive...)."""
        return any(self.role(c) not in ("विशेषण", "अव्यय") and c not in self.used for c in self.children.get(k, []))

    def qual_slot(self, k: int, head_name: bool) -> str:
        km = self.words[k].morph
        g = (self.words[k].gloss or "").lower()
        if self.heavy(k) or self.final_pattern(k) is not None or self.trails(k):
            return "trail"
        if head_name and km is not None and km.krt in ("शतृ", "शानच्", "क्त", "क्तवतु"):
            return "trail"
        if km is not None and english.is_pronoun(km.lemma):
            return "dem"
        if head_name and g in TITLE_NOUNS and not (km and km.krt):
            return "title"
        if postpositive(g) and not self.members(k):
            return "post"  # "demons furnished with harness": an adjective with a complement follows its noun
        return "adj"

    def np(self, i: int, kids: Optional[list[int]] = None) -> list[Piece]:
        """The phrase of word ``i`` with the particles placed by it: च and a postposition lead it ("and the
        birds", तया समम् "together with her"); a comparative's standard ("holier than this") and an indefinite
        under negation ("no fear at all") follow the head; अपि, on it or on a qualifier of it, follows the whole
        phrase ("I too", महान् अपि वृक्षः "great tree too"). A participle's object comes first ("producing joy")."""
        if i in self.used:
            return []
        kidlist = self.children.get(i, []) if kids is None else kids
        im = self.words[i].morph
        if im is not None and im.krt in ("शतृ", "शानच्"):
            kidlist = sorted(kidlist, key=lambda k: self.role(k) != "कर्म")
        quals = [k for k in kidlist if self.role(k) == "विशेषण" and k not in self.used]
        too = [k for k in kidlist + [c for q in quals for c in self.children.get(q, [])] if self.is_too(k)]
        self.used.update(too)
        lead = [x for k in kidlist if self.leads(k) for x in self.lead_piece(k)]
        tails = [x for k in kidlist for x in self.trailing(i, k)]
        body = self.np_body(i, [k for k in kidlist if k not in self.used])
        return lead + body + tails + [_p("also" if self.text(i) == "and" else "too", k) for k in too]  # चापि

    def is_too(self, k: int) -> bool:
        m = self.words[k].morph
        return (k not in self.used and self.role(k) == "अव्यय" and m is not None and m.lemma == "अपि"
                and not self.children.get(k))

    def leads(self, k: int) -> bool:
        """च (or वा), or a postposition such as समम् with nothing of its own, stands before the phrase."""
        m = self.words[k].morph
        return (k not in self.used and self.role(k) == "अव्यय" and m is not None
                and (self.text(k) in _JOINERS or (m.lemma in WITH_LEMMAS and not self.children.get(k))))

    def lead_piece(self, k: int) -> list[Piece]:
        g = self.text(k)
        if g in _JOINERS:
            return self.np(k)
        self.used.add(k)  # तया समम् "together with her": the case is the postposition's "with"
        return [_p(g if g in WITH_WORDS else g + " with", k)]

    def np_body(self, i: int, kids: Optional[list[int]] = None) -> list[Piece]:
        if i in self.used:
            return []
        self.used.add(i)
        dems: list[Piece] = [self.dem_of.pop(i)] if i in self.dem_of else []  # स ... पुत्रः "that son"
        twin = self.vipsa_partner(i)
        if twin is not None and twin not in self.used:
            return dems + self.vipsa_pieces(i, twin)  # मासि मासि "month after month"
        kidlist = self.children.get(i, []) if kids is None else kids
        noun_kid = self.demonstrative_noun(i, kidlist)
        if noun_kid is not None:
            return self.demonstrative_phrase(i, noun_kid, kidlist)  # स ... वानरर्षभः "that monkey-bull"
        d = {"poss": [], "dems": dems, "adjs": [], "titles": [], "after": [], "trail": [], "std": [], "inner": []}
        ctx = self.np_context(i, kidlist)
        for k in kidlist:
            if k not in self.used and not self.np_special(i, k, d, ctx):
                self.np_kid(i, k, d, ctx)
        return self.np_assemble(i, d)

    def np_context(self, i: int, kidlist: list[int]) -> dict:
        """What the qualifiers of head ``i`` are placed by: its members, a pronoun or name head, a participle head,
        whether three or more plain qualifiers of a name stand in apposition, a बहुव्रीहि standing alone."""
        mem = self.members(i)
        im = self.words[i].morph
        head_name = self.words[i].gloss[:1].isupper() and not mem
        pron_head = im is not None and english.is_pronoun(im.lemma)
        quals = [k for k in kidlist if self.role(k) == "विशेषण" and k not in self.used]
        plain = [k for k in quals if self.qual_slot(k, head_name) in ("adj", "title") or self.trails(k)]
        return {"mem": mem, "im": im, "kids": kidlist, "head_name": head_name, "pron_head": pron_head,
                "participle": im is not None and im.krt in ("क्त", "क्तवतु"),
                "appose": len(plain) > 2 and head_name and not pron_head,
                "alone_bv": self.bahuvrihi(i) and self.stands_alone(i)}

    def np_special(self, i: int, k: int, d: dict, ctx: dict) -> bool:
        """Dependents with a place of their own (a correlative, "without X", a बहुव्रीहि, a qualifier of a pronoun
        or of a name in apposition, नाम); True when ``k`` was placed."""
        r, km, im = self.role(k), self.words[k].morph, ctx["im"]
        if r == "विशेषण" and im is not None and im.lemma == "यद्" and km is not None and km.lemma == "तद्":
            self.used.add(k)  # "he who": the correlative stands before the relative pronoun
            d["dems"].append(_p(english.pronoun("तद्", km.linga, km.vacana, "प्रथमा") or "he", k))
            return True
        if r == "विशेषण" and self.is_without(k):
            group = [x for x in ctx["kids"] if x not in self.used and self.is_without(x)]
            d["after"] += self.without_group(group, ctx["pron_head"] or ctx["head_name"])  # "me, without weapon,"
            return True
        made = self.bahu_qualifier(k, i) if r == "विशेषण" else None
        if made is not None:  # बहुव्रीहि by its type: "with son", ", [his] mind agitated by grief,"
            (d["adjs"] if made[0] == "adj" else d["after"]).extend(made[1])
            return True
        if r == "विशेषण" and (ctx["appose"] or ctx["pron_head"]):
            d["after"] += [_p(",", None, "")] + self.np(k)
            return True
        if km is not None and km.lemma == "नाम" and r == "अव्यय":
            self.used.add(k)
            d["after"].append(_p("by name", k))
            return True
        if r == "विशेषण" and self.bahuvrihi(k):
            (d["adjs"] if self.noun_text(k) in _PAIRED else d["after"]).extend(self.np(k))
            return True
        return self.np_named(i, k, d, ctx)

    def np_named(self, i: int, k: int, d: dict, ctx: dict) -> bool:
        """A name or an unglossed name after its noun ("vulture Jaṭāyuṣa", "king Daśaratha"); एव ("that very
        grief"); True when ``k`` was placed."""
        r, km = self.role(k), self.words[k].morph
        named = self.unglossed_name(k, i) if r == "विशेषण" else []
        if named:
            d["after"] += named  # "vulture Jaṭāyuṣa"
            return True
        cap = r == "विशेषण" and self.words[k].gloss[:1].isupper()
        if cap and not ctx["head_name"] and not self.heavy(k) and not self.members(k):
            d["after"] += ([_p(",", None, "")] if ctx["alone_bv"] else []) + self.np(k)  # "king Daśaratha"
            return True
        if cap and any(self.role(c) == "अव्यय" and self.text(c) == "and" for c in self.children.get(k, [])):
            d["after"] += self.np(k)  # "X and Y": a coordinated name follows its partner
            return True
        if r == "अव्यय" and km is not None and km.lemma == "एव":
            self.used.add(k)
            d["after"].append(_p("very" if ctx["pron_head"] and self.role(i) == "विशेषण" else "indeed", k))
            return True
        return False

    def np_kid(self, i: int, k: int, d: dict, ctx: dict) -> None:
        """Any other dependent: the standard of सह / सदृश, an agent of a participle, a genitive, a qualifier, a
        particle, a case phrase."""
        r, km, im = self.role(k), self.words[k].morph, ctx["im"]
        if im is not None and im.lemma in WITH_LEMMAS and r in ("सम्बन्ध", "करण", "कर्म"):
            d["std"] += self.np(k)  # "with Sītā": the dependent of सह / विना takes no preposition of its own
        elif im is not None and im.lemma in _LIKE and r in ("करण", "सम्बन्ध", "सम्प्रदान", "कर्म"):
            lead = [_p("in")] if ctx["mem"] else [_p("to")] if im.lemma in _TO else []
            d["std"] += lead + self.np(k)
        elif r == "कर्ता" and ctx["participle"]:
            d["after"] += [_p("by")] + self.np(k)
        elif r == "सम्बन्ध" and km is not None and english.is_pronoun(km.lemma):
            self.used.add(k)
            d["poss"].append(_p(english.pronoun(km.lemma, km.linga, km.vacana, "षष्ठी") or self.text(k), k))
            d["trail"] += self.owner_qualifiers(k)  # "my anger, [of me] wishing to eat,"
        elif r == "सम्बन्ध" and self.is_person(k) and not self.heavy(k) and not self.children.get(k) \
                and not self.group_of(k):  # "best of men", not "men's best"
            own_member = ctx["mem"] and self.samasa(i) == "तत्पुरुष" and len(ctx["mem"]) == 1
            d["inner" if own_member else "poss"].extend(possessive(self.np(k)))  # "command of father's word"
        elif r == "विशेषण":
            self.np_qualifier(i, k, d, ctx)
        elif r == "अव्यय":
            d["adjs"] += self.np(k)
        else:
            d["after"] += self.case_phrase(k)

    def np_qualifier(self, i: int, k: int, d: dict, ctx: dict) -> None:
        """A qualifier in its slot: a relative pronoun after its noun ("man who"), a participle of time ("when
        protected"), else by ``qual_slot``."""
        km = self.words[k].morph
        if km is not None and km.lemma == "यद्" and not ctx["pron_head"] and not ctx["mem"] and not self.children.get(k):
            who = self.np(k)  # "which man" -> "man who": the relative pronoun follows its noun
            if self.is_person(i) and who and who[0][0] == "which":
                who[0] = ("who", who[0][1], who[0][2])
            d["after"] += who
            return
        if self.when_participle(k, i):
            d["trail"] += [_p(",", None, ""), _p("when")] + self.np(k) + [_p(",", None, "")]  # "Dharma, when protected"
            return
        slot = self.qual_slot(k, ctx["head_name"])
        piece = self.np(k)
        if slot == "adj":
            piece = self.own_prefix(k) + piece  # स्व "own": "[his] own"
        if slot == "trail":
            d["trail"] += [_p(",", None, "")] + piece + [_p(",", None, "")]
        else:
            d[{"post": "after", "dem": "dems", "title": "titles"}.get(slot, "adjs")] += piece

    def np_assemble(self, i: int, d: dict) -> list[Piece]:
        """Possessives, demonstratives, adjectives and titles before the head; the head (a compound by its type);
        what trails after it."""
        poss, owned = self.owner_after(d["poss"], d["dems"])  # "this worry of mine"
        after = d["std"] + owned + d["after"] + d["trail"]
        owner = self.supplied_possessive(i)
        if owner and not poss:
            poss.append(_p(f"[{owner}]"))  # "with [his] hand": the hand of the one who acts
        front = poss + d["dems"] + self.with_adjective_head(i, d["dems"], d["adjs"], poss) + d["titles"]
        core = self.compound_core(i, d["inner"])
        if core is not None:
            return front + core + after
        return self.plain_core(i, front, after, d["inner"], self.owned_head(i, d["dems"], poss))

    def compound_core(self, i: int, inner: list[Piece]) -> Optional[list[Piece]]:
        """The head when it is a compound read by a pattern or its type, else None."""
        mem = self.members(i)
        pat = self.final_pattern(i)
        if pat is not None:
            head_text, joiner, plur = pat
            core = [_p(head_text, i)] + self.left_pieces(i, mem, "dv" if joiner == " and " else "det")
            if plur and core and core[-1][0][:1].islower():
                core[-1] = (english.plural(core[-1][0]), core[-1][1], core[-1][2])
            return core
        if self.adi(i):
            return self.adi_pieces(i, mem)
        bv = self.bahuvrihi(i)
        if bv and mem and self.words[mem[0]].morph and self.words[mem[0]].morph.lemma in ("स", "सह") \
                and self.text(mem[0]) == "with":
            self.used.update(mem)  # "together with X": the first member is a preposition
            return [_p("with", mem[0])] + [_p(self.text(j), j) for j in mem[1:]] + [_p(self.noun_text(i), i)]
        own = self.compound_owner(i, mem)
        if own:
            return own + [_p(self.noun_text(i), i)]  # मत्कोप "my anger"
        if mem and not bv:
            made = self.compound_pieces(i, mem, self.samasa(i), inner)
            if made:
                return made
        return None

    def plain_core(self, i: int, front: list[Piece], after: list[Piece], inner: list[Piece],
                   owned_head: list[Piece]) -> list[Piece]:
        """The head as its gloss, a hyphen form of its members, or "of A N" / "A-N-ed" for a बहुव्रीहि."""
        mem = self.members(i)
        bv = self.bahuvrihi(i)
        glue = " " if bv else "-"
        ed = bv and self.noun_text(i) in _PAIRED
        pre_head, post_head = self.bahu_head(i, bv, ed)
        core: list[Piece] = [_p("of")] if bv and not ed else []
        for j in mem:
            self.used.add(j)
            core.append(_p(self.text(j), j, glue if core and not (bv and len(core) == 1) else " "))
        last = self.noun_text(i)
        if ed:
            last = english.past(last)
            glue = "-"
        core.append(_p(last, i, glue if core and not (bv and not ed and len(core) == 1) else " "))
        stands_for = self.possessed_noun(i)
        if stands_for:
            core.append(_p(f"[{stands_for}]"))  # मामकाः "my [men]": the noun an adjective of possession leaves out
        return inner + front + pre_head + core + (post_head or owned_head) + after
