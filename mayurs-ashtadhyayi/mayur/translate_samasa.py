"""Compounds read off their type and the relation of their members (a mixin of ``translate_core._Renderer``).

The type is ``Compound.samasa``; the relation of a तत्पुरुष is the case of the member before the final in the
vigraha (``mayur.translate_relation``, 2.1.24-48); the members' classes come from their analyses:

* तत्पुरुष, षष्ठी   "Y of X"; a pronoun first "my Y"; an adjective final "Y to X" (जनप्रिय "dear to people")
* तत्पुरुष, तृतीया  a participle final "Y by X" (रावणपालित "guarded by Rāvaṇa"), else "Y with X"
* तत्पुरुष, सप्तमी  "Y in X" (धर्मनिपुण "skilled in dharma"); पञ्चमी "Y from X"; चतुर्थी "Y for X"; द्वितीया
  "Y X" ("Y to X" after a verb of motion)
* उपपद-तत्पुरुष    the same; an agent noun takes its object with "of" (आत्मज्ञ "knower of self")
* कर्मधारय        adjective + noun ("great forest"); two participles joined by च "X and Y"; an adjective before
  a participle as an adverb ("supremely pleased"); numerals before a numeral ("ten thousand years")
* द्विगु           numeral + noun ("ten yojanas")
* द्वन्द्व          "X, Y and Z", each member in the number the vigraha (or the final's number) gives
* बहुव्रीहि        a quality + noun as a predicate or qualifier the BV rules leave: "with eternal water"

A member the vigraha puts in the plural is plural in English (वानराणां राजा "king of monkeys"). The members
before the final are read as segments of the vigraha (``translate_relation.segments``): a segment of several
members is a list (द्वन्द्व) or a qualified noun (कर्मधारय); agreeing segments are coordinated (with च) or
qualify the next; otherwise each hangs on the next by its own case ("blows of nails of cock"). Nothing here
marks words used: the caller does, so a phrase can be planned before it is placed. Empty when the type, the
relation or a member's analysis is missing: the caller keeps its own rendering (the hyphen form)."""

from __future__ import annotations

from typing import Optional

from . import english, samasa_type
from . import translate_relation as rel
from .gloss import _draft as draft_glosses
from .model import Compound
from .samasa_tables import POSSESSED, PRADI
from .translate_words import ADJ_ENDINGS, ADJ_FIRST, adverb, is_motion, name_plural

Piece = tuple[str, Optional[int], str]
TATPURUSHA, UPAPADA, KARMADHARAYA, BAHUVRIHI = "तत्पुरुष", "उपपद-तत्पुरुष", "कर्मधारय", "बहुव्रीहि"
DVIGU, DVANDVA = "द्विगु", "द्वन्द्व"
_PREP = {rel.INS: "with", rel.LOC: "in", rel.ABL: "from", rel.DAT: "for", rel.GEN: "of"}
_PARTICIPLES = ("क्त", "क्तवतु", "शतृ", "शानच्")
_PERSONAL = frozenset({"अस्मद्", "युष्मद्", "मद्", "त्वद्", "तद्", "एतद्", "इदम्"})
NUMERALS = frozenset({"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
                      "twelve", "twenty", "thirty", "hundred", "thousand", "ten thousand", "ten million"})
_UNCOUNTED = frozenset({"all", "this", "that", "other", "much", "many", "own"}) | NUMERALS
# adjectives whose adverb is the same word ("long entered", "well established"), not "longly"
_FLAT_ADVERBS = frozenset({"long", "well", "very", "far", "fast", "hard", "high", "low", "near", "early", "late",
                           "much", "little", "ever", "together", "first", "last", "straight"})
_PARTICIPIAL = ("ed", "en", "one", "own", "ung", "unk", "ought", "aught")
_ING_NOUNS = frozenset({"king", "thing", "wing", "ring", "string", "spring", "offspring", "evening", "morning",
                        "being", "building", "clothing", "dwelling", "beginning", "feeling"})
RELATIONAL_PREPS = frozenset({"of", "by", "in", "to", "from", "for", "like", "with"})
_QUALIFIER_WORDS = frozenset({"other", "all", "this", "that", "much", "many"})


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


def _agent_noun(text: str) -> bool:
    """"knower", "knowers": an agent noun takes its object with "of"."""
    return text.endswith(("er", "or", "ist", "ers", "ors", "ists")) and " " not in text


def _doing(text: str) -> bool:
    """An English -ing form of a verb ("destroying"), not a noun that ends so ("king", "dwelling")."""
    return text.endswith("ing") and " " not in text and len(text) > 5 and text not in _ING_NOUNS


def as_adverb(text: str) -> str:
    """The adverb of an adjective gloss: "supreme" -> "supremely", "long" -> "long"."""
    return text if text in _FLAT_ADVERBS or " " in text else adverb(text)


class SamasaMixin:
    def compound_of(self, i: int) -> Optional[Compound]:
        if self.words[i].in_compound:
            return None
        return next((c for c in self.reading.compounds if c.members and c.members[-1] == i), None)

    def member_text(self, j: int, number: str = "", qualifier: bool = False) -> str:
        """A non-final member in English, plural when ``number`` says so; as a ``qualifier`` a participle member
        is a participle ("freed serpent")."""
        w, m = self.words[j], self.words[j].morph
        t = self.text(j)
        if qualifier and m is not None and m.krt in ("क्त", "क्तवतु") and w.gloss_source != "own" \
                and t[:1].islower() and not t.endswith(_PARTICIPIAL):
            t = english.krt_form(m.krt, t)
        if number in (rel.PL, rel.DU) and t[:1].islower() and t not in _UNCOUNTED and not self.quality(j):
            return english.plural(t)
        if number == rel.PL and t[:1].isupper() and " " not in t:
            return name_plural(t)
        return t

    def quality(self, i: int) -> bool:
        """The word names a quality (प्रिय "dear", निपुण "skilled"), not a thing, a number or an action."""
        m, g = self.words[i].morph, (self.words[i].gloss or "").lower()
        if m is None or m.krt or not g or " " in g or g in NUMERALS or self.gloss_kind(i) == "noun":
            return False  # वेग "speed" is a noun, though it ends like a participle
        return g in ADJ_FIRST or g.endswith(ADJ_ENDINGS) or self.gloss_kind(i) == "adj"

    def gloss_kind(self, i: int) -> str:
        """The word class the glossary gives the gloss in use ("adj", "noun", ...), or ''."""
        m = self.words[i].morph
        hit = draft_glosses().get((m.stem or m.lemma) if m else "")
        return hit[1] if hit and hit[0].lower() == (self.words[i].gloss or "").lower() else ""

    def final_text(self, i: int) -> str:
        """The final member in English; a noun in apposition keeps its number."""
        m = self.words[i].morph
        text = self.noun_text(i)
        if self.role(i) == "विशेषण" and m.vacana in (rel.PL, rel.DU) and not m.krt and not self.quality(i) \
                and text[:1].islower() and " " not in text and not _doing(text):
            return english.plural(text)  # a noun in apposition keeps its number: "Pāṇḍavas, sons of a hero"
        return text

    def typed_pieces(self, i: int, mem: list[int], ctype: str, inner=None) -> list[Piece]:
        """The compound ending in ``i`` by its type and relation, or [] (the caller keeps its own form)."""
        comp = self.compound_of(i)
        if comp is None or not mem or any(self.words[j].morph is None for j in mem + [i]):
            return []
        if ctype in (TATPURUSHA, UPAPADA):
            return self.tatpurusha_typed(i, mem, comp, ctype, inner or [])
        if ctype == KARMADHARAYA:
            return self.karmadharaya_typed(i, mem, comp)
        if ctype == DVIGU:
            return self.dvigu_typed(i, mem)
        if ctype == DVANDVA:
            return self.dvandva_typed(i, mem, comp)
        if ctype == BAHUVRIHI and len(mem) == 1:
            return self.bahuvrihi_typed(i, mem[0])
        return []

    def bahuvrihi_typed(self, i: int, j: int) -> list[Piece]:
        """A बहुव्रीहि of a quality and a noun standing on its own (a predicate, or for its owner): "of other
        mind" for a part or quality of the owner (POSSESSED), else "with eternal water"."""
        m = self.words[i].morph
        noun, qual = self.text(i), self.member_text(j)
        if self.role(i) not in ("विधेय", "विशेषण") or m.krt or not noun[:1].islower() or self.quality(i):
            return []
        if not (self.quality(j) or qual in _QUALIFIER_WORDS):
            return []
        prep = "of" if (m.stem or m.lemma) in POSSESSED else "with"
        return [_p(prep), _p(qual, j), _p(noun, i)]

    def trails(self, k: int) -> bool:
        """True when compound ``k`` reads as a phrase with a preposition ("son of Daśaratha"): it then
        follows the noun it qualifies, set off by commas."""
        mem = self.members(k)
        made = self.typed_pieces(k, mem, self.samasa(k)) if mem else []
        heads = [n for n, (_, idx, _) in enumerate(made) if idx == k]
        if any(t in RELATIONAL_PREPS and idx is None for t, idx, _ in made):
            return True  # "guarded by Rāvaṇa", "with eternal water"
        return bool(heads) and any(idx in mem for _, idx, _ in made[heads[0] + 1:])  # "spread hundred yojanas"

    def misfit(self, i: int) -> bool:
        """A qualifying compound whose final is a noun in a gender its stem does not have (धर्मनिष्ठाः पाण्डवाः):
        it names something the noun has, not the noun itself, so "Y of X" in apposition would misread it."""
        w, m = self.words[i], self.words[i].morph
        if self.role(i) != "विशेषण" or m is None or not m.linga:
            return False
        own = samasa_type.own_genders(samasa_type.stem_of(w))
        return bool(own) and m.linga not in own and samasa_type.word_class(w)[0] == "noun"

    def relation_prep(self, i: int, case: str, ctype: str, head: str) -> Optional[str]:
        """The English preposition for the तत्पुरुष relation ``case``; '' for a bare object; None if unknown."""
        m = self.words[i].morph
        participle = m is not None and m.krt in _PARTICIPLES
        if case == rel.GEN:
            if _doing(head) and self.role(i) in ("विशेषण", "विधेय"):
                return ""  # शत्रुसूदन as a qualifier: "destroying enemies"
            return "to" if self.quality(i) else "of"
        if case == rel.INS:
            return "by" if participle else "with"
        if case == rel.ACC:
            if is_motion(self.text(i)):
                return "to"
            return "of" if ctype == UPAPADA and _agent_noun(head) else ""
        return _PREP.get(case)

    def tatpurusha_typed(self, i: int, mem: list[int], comp: Compound, ctype: str, inner: list) -> list[Piece]:
        head = self.final_text(i)
        if len(mem) == 1 and self.prefix_member(mem[0]) and head[:1].islower():
            return [_p(self.text(mem[0]), mem[0]), _p(head, i)]  # अतिदारुण "very dreadful"
        case = rel.relation(self.words, comp)
        if not case or not head or (head[:1].isupper() and case != rel.GEN):
            return []
        segs = rel.segments(self.words, comp)
        first = self.words[mem[0]].morph
        if self.misfit(i):
            return []  # a noun in a gender not its own qualifies something else: no apposition to read
        if case == rel.GEN and self.words[i].morph.krt in ("क्त", "क्तवतु") \
                and samasa_type.stem_of(self.words[i]) not in samasa_type.KTA_NOUNS:
            return []  # रामचरित: a participle as an action noun has no English of its own here
        if case == rel.ACC and self.quality(mem[-1]):  # चिरप्रविष्ट: an adverbial accusative, "long entered"
            left = self.left_group(comp, segs)
            return left[:-1] + [(as_adverb(left[-1][0]),) + left[-1][1:], _p(head, i)] if left else []
        if len(mem) == 1 and self.text(mem[0]) == "own":
            return [_p("own", mem[0]), _p(head, i)]  # स्वदेह "own body"
        if len(mem) == 1 and case == rel.GEN and first.lemma in _PERSONAL and not inner:
            number = segs[0].hit[1] if segs[0].hit else first.vacana
            poss = english.pronoun(first.lemma, first.linga, number, rel.GEN)
            return [_p(poss, mem[0]), _p(head, i)] if poss else []  # मत्कोप "my anger"
        prep = self.relation_prep(i, case, ctype, head)
        left = self.left_group(comp, segs)
        if prep is None or not left:
            return []
        return [_p(head, i)] + ([_p(prep)] if prep else []) + inner + left

    def segment_text(self, seg: rel.Segment, comp: Compound) -> list[Piece]:
        """One vigraha pada: a member in its number; members joined in it as a list or a qualified noun."""
        number = seg.hit[1] if seg.hit else ""
        mem = list(seg.members)
        if len(mem) == 1:
            return [_p(self.member_text(mem[0], number), mem[0])]
        kind = seg.note
        if kind in ("avy", "bv"):
            return []  # an indeclinable or possessive compound inside: no reading here
        if kind == "dv":
            each = rel.PL if number == rel.PL else rel.SG
            return self.list_of(mem, [each] * len(mem))
        last = [_p(self.member_text(mem[-1], number), mem[-1])]
        if kind == "kd" or all(self.prefix_member(j) for j in mem[:-1]):
            return [_p(self.member_text(j, qualifier=True), j) for j in mem[:-1]] + last
        for j in reversed(mem[:-1]):  # a genitive chain inside the pada ("end of age")
            last += [_p("of"), _p(self.member_text(j), j)]
        return last

    def prefix_member(self, j: int) -> bool:
        """An indeclinable first member that qualifies what follows (अति "very", सु "well"), not नञ् or स/सह."""
        m = self.words[j].morph
        t = self.text(j)
        return bool(m and (m.kind == "avyaya" or m.lemma in PRADI) and m.lemma not in ("अ", "अन्", "न", "नञ्", "स", "सह")
                    and t[:1].islower() and " " not in t and t not in ("not", "with", "without"))

    def runs(self, segs: list[rel.Segment], comp: Compound) -> list[list[rel.Segment]]:
        """Neighbouring segments that agree (same case and number, or a numeral before a noun) go together."""
        out: list[list[rel.Segment]] = []
        for seg in segs:
            prev = out[-1][-1] if out else None
            numeral = prev is not None and self.member_text(prev.members[-1]) in NUMERALS
            if prev is not None and (numeral or (seg.hit and prev.hit == seg.hit)):
                out[-1].append(seg)
            else:
                out.append([seg])
        return out

    def run_text(self, run: list[rel.Segment], comp: Compound) -> list[Piece]:
        """Agreeing segments: coordinated when the vigraha joins them with च, else all but the last qualify
        the last ("harsh nails", "eleven armies")."""
        if len(run) > 1 and rel.has_pada(comp.vigraha, "च"):
            parts = [self.segment_text(s, comp) for s in run]
            if not all(parts):
                return []
            out = list(parts[0])
            for n, part in enumerate(parts[1:], 1):
                out += [(part[0][0], part[0][1], " and " if n == len(parts) - 1 else ", ")] + part[1:]
            return out
        quals = [_p(self.member_text(j, qualifier=True), j) for s in run[:-1] for j in s.members]
        last = self.segment_text(run[-1], comp)
        return quals + last if last else []

    def left_group(self, comp: Compound, segs: list[rel.Segment]) -> list[Piece]:
        """The members before the final as one phrase: the last run, then each earlier run by its case."""
        runs = self.runs(segs, comp)
        out = self.run_text(runs[-1], comp)
        for run in reversed(runs[:-1]):
            hit = run[-1].hit
            text = self.run_text(run, comp)
            if not out or not text:
                return []
            if (hit is None or hit[0] == rel.GEN) and len(text) == 1 and text[0][0] == "own":
                out = text + out  # स्वदेह "own body"
                continue
            prep = _PREP.get(hit[0] if hit else rel.GEN)
            if prep is None:
                return []
            out = out + [_p(prep)] + text
        return out

    def list_of(self, idxs: list[int], numbers: list[str], last_text: str = "") -> list[Piece]:
        """"X, Y and Z": each member in its number."""
        out: list[Piece] = []
        for n, (j, num) in enumerate(zip(idxs, numbers)):
            text = last_text if last_text and n == len(idxs) - 1 else self.member_text(j, num)
            sep = " " if n == 0 else " and " if n == len(idxs) - 1 else ", "
            out.append(_p(text, j, sep))
        return out

    def dvandva_typed(self, i: int, mem: list[int], comp: Compound) -> list[Piece]:
        """द्वन्द्व: a dual final names two single things; otherwise each member takes the number of its own
        pada in the vigraha, and without one: plural for two members in the plural, else singular."""
        fm = self.words[i].morph
        idxs = mem + [i]
        if fm.vacana == rel.DU:
            numbers = [rel.SG] * len(idxs)
        else:
            default = rel.PL if fm.vacana == rel.PL and len(idxs) == 2 else rel.SG
            found = [rel.own_pada(self.words[j], comp.vigraha) for j in idxs]
            numbers = [h[1] if h else default for h in found]
        last = self.text(i)
        last = english.plural(last) if numbers[-1] in (rel.PL, rel.DU) and last[:1].islower() else last
        return self.list_of(idxs, numbers, last)

    def karmadharaya_typed(self, i: int, mem: list[int], comp: Compound) -> list[Piece]:
        head = self.noun_text(i)
        fm, pm = self.words[i].morph, self.words[mem[-1]].morph
        first = self.member_text(mem[-1], qualifier=True)
        if not head or any(t[:1].isupper() and " " in t for t in (head, first)) or rel.has_pada(comp.vigraha, "एव"):
            return []
        if self.role(i) == "विशेषण" and pm.krt == "क्त" and not fm.krt and not self.quality(i):
            return []  # क्त + noun qualifying another noun is what 2.2.36 makes a बहुव्रीहि: not read as one here
        if rel.has_pada(comp.vigraha, "इव"):
            return []  # उपमान (हेमपिङ्गल): a standard of comparison, kept as the hyphen form
        if len(mem) == 1 and pm.krt == "क्त" and fm.krt == "क्त" and rel.has_pada(comp.vigraha, "च"):
            return [_p(first, mem[0]), _p(head, i, " and ")]  # प्रहृष्टमुदित "delighted and glad"
        if self.text(i) in NUMERALS and len(mem) > 1 and self.text(mem[-1]) not in NUMERALS:
            nums = [_p(self.member_text(j), j) for j in mem[:-1]]  # दशवर्षसहस्र "ten thousand years"
            return nums + [_p(self.text(i), i), _p(english.plural(self.text(mem[-1])), mem[-1])]
        if len(mem) == 1 and fm.krt == "क्त" and not pm.krt and first[:1].islower() and " " not in first:
            return [_p(as_adverb(first), mem[0]), _p(head, i)]  # परमसंतुष्ट "supremely pleased"
        return [_p(self.member_text(j, qualifier=True), j) for j in mem] + [_p(head, i)]

    def dvigu_typed(self, i: int, mem: list[int]) -> list[Piece]:
        """numeral + noun: "ten yojanas" (a समाहार singular is still many things in English)."""
        nums = [self.member_text(j) for j in mem]
        if any(n not in NUMERALS for n in nums):
            return []
        noun = self.text(i)
        noun = noun if nums == ["one"] or not noun[:1].islower() else english.plural(noun)
        return [_p(n, j) for n, j in zip(nums, mem)] + [_p(noun, i)]
