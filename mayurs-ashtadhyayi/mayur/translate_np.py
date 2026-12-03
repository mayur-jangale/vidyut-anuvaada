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
        if self.heavy(k) or self.final_pattern(k) is not None:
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
        twin = self.vipsa_partner(i)
        if twin is not None and twin not in self.used:
            return self.vipsa_pieces(i, twin)  # मासि मासि "month after month"
        mem = self.members(i)
        poss: list[Piece] = []
        dems: list[Piece] = []
        adjs: list[Piece] = []
        titles: list[Piece] = []
        after: list[Piece] = []
        trail: list[Piece] = []
        im = self.words[i].morph
        pron_head = im is not None and english.is_pronoun(im.lemma)
        head_name = self.words[i].gloss[:1].isupper() and not mem
        participle = im is not None and im.krt in ("क्त", "क्तवतु")
        std: list[Piece] = []
        kidlist = self.children.get(i, []) if kids is None else kids
        noun_kid = self.demonstrative_noun(i, kidlist)
        if noun_kid is not None:
            return self.demonstrative_phrase(i, noun_kid, kidlist)  # स ... वानरर्षभः "that monkey-bull"
        alone_bv = self.bahuvrihi(i) and self.stands_alone(i)
        quals = [k for k in kidlist if self.role(k) == "विशेषण" and k not in self.used]
        plain = [k for k in quals if self.qual_slot(k, head_name) in ("adj", "title")]
        appose = len(plain) > 2 and head_name and not pron_head
        inner: list[Piece] = []
        for k in kidlist:
            r = self.role(k)
            km = self.words[k].morph
            if k in self.used:
                continue
            if r == "विशेषण" and im is not None and im.lemma == "यद्" and km is not None and km.lemma == "तद्":
                self.used.add(k)  # "he who": the correlative stands before the relative pronoun
                dems.append(_p(english.pronoun("तद्", km.linga, km.vacana, "प्रथमा") or "he", k))
                continue
            if r == "विशेषण" and self.is_without(k):
                group = [x for x in kidlist if x not in self.used and self.is_without(x)]
                after += self.without_group(group, pron_head or head_name)  # "me, without resistance and without weapon,"
                continue
            made = self.bahu_qualifier(k, i) if r == "विशेषण" else None
            if made is not None:  # बहुव्रीहि by its type: "with son", ", [his] mind agitated by grief,"
                (adjs if made[0] == "adj" else after).extend(made[1])
                continue
            if r == "विशेषण" and (appose or pron_head):
                after += [_p(",", None, "")] + self.np(k)
                continue
            if km is not None and km.lemma == "नाम" and r == "अव्यय":
                self.used.add(k)
                after.append(_p("by name", k))
                continue
            if r == "विशेषण" and self.bahuvrihi(k):
                (adjs if self.noun_text(k) in _PAIRED else after).extend(self.np(k))
                continue
            named = self.unglossed_name(k, i) if r == "विशेषण" else []
            if named:
                after += named  # "vulture Jaṭāyuṣa"
                continue
            if r == "विशेषण" and self.words[k].gloss[:1].isupper() and not head_name and not self.heavy(k) \
                    and not self.members(k):
                after += ([_p(",", None, "")] if alone_bv else []) + self.np(k)  # "king Daśaratha"
                continue
            if r == "विशेषण" and self.words[k].gloss[:1].isupper() and any(
                    self.role(c) == "अव्यय" and self.text(c) == "and" for c in self.children.get(k, [])):
                after += self.np(k)  # "X and Y": a coordinated name follows its partner
                continue
            if r == "अव्यय" and km is not None and km.lemma == "एव":
                self.used.add(k)
                after.append(_p("very" if pron_head and self.role(i) == "विशेषण" else "indeed", k))  # "that very grief"
                continue
            if im is not None and im.lemma in WITH_LEMMAS and r in ("सम्बन्ध", "करण", "कर्म"):
                std += self.np(k)  # "with Sītā": the dependent of सह / विना takes no preposition of its own
                continue
            if im is not None and im.lemma in _LIKE and r in ("करण", "सम्बन्ध", "सम्प्रदान", "कर्म"):
                if self.members(i):
                    std += [_p("in")] + self.np(k)
                else:
                    std += ([_p("to")] if im.lemma in _TO else []) + self.np(k)
                continue
            if r == "कर्ता" and participle:
                after += [_p("by")] + self.np(k)
                continue
            if r == "सम्बन्ध" and km is not None and english.is_pronoun(km.lemma):
                self.used.add(k)
                poss.append(_p(english.pronoun(km.lemma, km.linga, km.vacana, "षष्ठी") or self.text(k), k))
                trail += self.owner_qualifiers(k)  # "my anger, [of me] wishing to eat,"
            elif r == "सम्बन्ध" and self.is_person(k) and not self.heavy(k) and not self.children.get(k) \
                    and not self.group_of(k):  # "best of men", not "men's best"
                if mem and self.samasa(i) == "तत्पुरुष" and len(mem) == 1:
                    inner += possessive(self.np(k))  # "command of father's word"
                else:
                    poss += possessive(self.np(k))  # "Rāma's wife"
            elif r == "विशेषण" and km is not None and km.lemma == "यद्" and not pron_head and not self.members(i) \
                    and not self.children.get(k):
                who = self.np(k)  # "which man" -> "man who": the relative pronoun follows its noun
                if self.is_person(i) and who and who[0][0] == "which":
                    who[0] = ("who", who[0][1], who[0][2])
                after += who
            elif r == "विशेषण" and self.when_participle(k, i):
                trail += [_p(",", None, ""), _p("when")] + self.np(k) + [_p(",", None, "")]  # "Dharma, when protected, protects"
            elif r == "विशेषण":
                slot = self.qual_slot(k, head_name)
                piece = self.np(k)
                if slot == "adj":
                    piece = self.own_prefix(k) + piece  # स्व "own": "[his] own"
                if slot == "trail":
                    trail += [_p(",", None, "")] + piece + [_p(",", None, "")]
                elif slot == "post":
                    after += piece
                elif slot == "dem":
                    dems += piece
                elif slot == "title":
                    titles += piece
                else:
                    adjs += piece
            elif r == "अव्यय":
                adjs += self.np(k)
            else:
                after += self.case_phrase(k)
        poss, owned = self.owner_after(poss, dems)  # "this worry of mine"
        after = owned + after + trail
        owner = self.supplied_possessive(i)
        if owner and not poss:
            poss.append(_p(f"[{owner}]"))  # "with [his] hand": the hand of the one who acts
        front = poss + dems + self.with_adjective_head(i, dems, adjs) + titles  # "[those] learned"
        core: list[Piece] = []
        pat = self.final_pattern(i)
        if pat is not None:
            head_text, joiner, plur = pat
            core.append(_p(head_text, i))
            core += self.left_pieces(i, mem, "dv" if joiner == " and " else "det")
            if plur and core and core[-1][0][:1].islower():
                core[-1] = (english.plural(core[-1][0]), core[-1][1], core[-1][2])
            return front + core + std + after
        if self.adi(i):
            return front + self.adi_pieces(i, mem) + std + after
        bv = self.bahuvrihi(i)
        if bv and mem and self.words[mem[0]].morph and self.words[mem[0]].morph.lemma in ("स", "सह") \
                and self.text(mem[0]) == "with":
            self.used.add(mem[0])  # "together with X": the first member is a preposition
            core.append(_p("with", mem[0]))
            for j in mem[1:]:
                self.used.add(j)
                core.append(_p(self.text(j), j))
            core.append(_p(self.noun_text(i), i))
            return front + core + std + after
        ctype = self.samasa(i)
        own = self.compound_owner(i, mem)
        if own:
            return front + own + [_p(self.noun_text(i), i)] + std + after  # मत्कोप "my anger"
        if mem and not bv and ctype in ("तत्पुरुष", "कर्मधारय", "द्वन्द्व", "तद्धित") and (self.nominal(i) or ctype == "तद्धित"):
            made = self.compound_pieces(i, mem, ctype, inner)
            if made:
                return front + made + std + after
        glue = " " if bv else "-"
        ed = bv and self.noun_text(i) in _PAIRED
        pre_head, post_head = self.bahu_head(i, bv, ed)
        if bv and not ed:
            core.append(_p("of"))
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
        return inner + front + pre_head + core + post_head + std + after
