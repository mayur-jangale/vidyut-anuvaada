"""Which member of an agreeing nominal group is its head (part of mayur.vakya; all strings Devanagari).

The words of an agreement group (same case, number and gender: समानाधिकरण) name one referent; one of
them takes the kāraka role and the others are its विशेषण (2.1.57 विशेषणं विशेष्येण बहुलम् names the
relation). vakya._head_priority ranks the members by class (noun over pronoun over adjective, a participle
below a demonstrative); the rules here refine that ranking and the membership:

* ``passive_karma``: a passive verb's कर्म stands in the nominative (3.4.69, 2.3.46), so a nominative
  before a कर्मणि verb that agrees with it belongs to that verb, not to an earlier active verb.
* ``substantive``: a form's class as used (भूतानि "beings", a kṛt form used as a noun), from the corpus.
* ``following``: a compound is one word, so a demonstrative before it points at its final member.
* ``head_bonus``: the word before नाम, a proper name, and a तद् that resumes the one spoken of head the
  group (conventions of the reference files, each said so where it is defined).
* ``pointer_stays``: a demonstrative right after a locative noun stays with it when the group is parted.
"""

from __future__ import annotations

from typing import Optional

from mayur.model import Morph, Word
from mayur.shabdabodha import PRATHAMA, PRONOUNS, is_case, is_finite, lemma_class, nominal_person

USAGE = {"NOUN": "noun", "ADJ": "adjective", "PRON": "pronoun", "VERB": ""}  # corpus tag -> class
DEMONSTRATIVE = {"तद्", "एतद्", "इदम्", "अदस्"}
ANAPHORIC = {"तद्"}  # the pronoun of the one already spoken of (not the deictic इदम्, एतद्, अदस्)
PARTICLES = {"च", "वा", "तु", "हि", "अपि", "एव", "इव", "नु", "वै", "ह", "स्म"}  # they part no phrase
TOP = 2.5  # above any noun (2.0, a proper name 2.3), below अस्मद्/युष्मद् (4.0)


def substantive(word: Word) -> Optional[str]:
    """The class of a nominal as this very form is used — "noun" (names a thing), "adjective", "pronoun" —
    read from the corpus's tags for the form by majority; None when the corpus lacks the form or reads it
    mainly as a participle (VERB): the lemma's class then stands. A kṛt form may be a nominal of its own
    (1.2.46 कृत्तद्धितसमासाश्च: a kṛdanta is a प्रातिपदिक): भूतानि "beings", वित्तम् "wealth"; a stem may be
    noun and adjective alike (वर "boon" / "best"). Statistics choose between the uses grammar allows; this
    is not a rule. The pronouns of the closed class (PRONOUNS) keep their own rules."""
    m = word.morph
    if m is None or m.kind != "subanta" or m.lemma in PRONOUNS:
        return None
    from mayur import freq

    counts = dict.fromkeys(USAGE, 0)
    for _, upos, _, n in freq._parsed(word.form):
        if upos in counts:
            counts[upos] += n
    best = max(counts, key=lambda k: (counts[k], k == "VERB"))  # a tie keeps the participle reading
    return (USAGE[best] or None) if counts[best] else None


def following(words: list[Word], i: int) -> Optional[int]:
    """Index of the word after word ``i``, a compound counted as one word: its members are skipped and its
    final member, which carries the ending, stands for it (1.2.46 a समास is one प्रातिपदिक; 2.4.71
    सुपो धातुप्रातिपदिकयोः drops the members' endings). सस् महा-कपिस्: the word after सस् is कपिस्."""
    j = i + 1
    while j < len(words) and words[j].in_compound:
        j += 1
    return j if j < len(words) else None


def head_bonus(words: list[Word], i: int, cls: str, score: float, verbal: bool) -> float:
    """``score`` (vakya._head_priority) raised for a member that heads by the rules below: the word before
    नाम and a resumed तद् to TOP; a proper name above the plain nouns, except in choosing the subject of a
    nominal clause (no verb), where what is named first is spoken of (रामस् वीरस्)."""
    m = words[i].morph
    if named(words, i) or resumes(words, i):
        return TOP
    if m is not None and cls == "noun" and proper_name(words, i) and (verbal or m.vibhakti != PRATHAMA):
        return score + 0.3
    return score


def named(words: list[Word], i: int) -> bool:
    """लवणस् नाम दानवस्: the nominal right before the particle नाम ("by name", a निपात 1.4.57 चादयोऽसत्त्वे)
    is the name of the one the group speaks of; the other words say what he is. Taking the name as the head
    follows the reference files' convention (as रामस् … राजा), not a rule of the grammar. After a pronoun
    नाम is the particle "pray, indeed" (को नाम राजा …, किम् नाम कार्यम्): it names no one, and the rule is
    silent."""
    k = following(words, i)
    after = words[k] if k is not None and words[k].line == words[i].line else None
    m = after.morph if after is not None else None
    own = words[i].morph
    if own is None or own.lemma in PRONOUNS or lemma_class(own.lemma) == "pronoun":
        return False
    return after is not None and m is not None and m.kind == "avyaya" and after.form == "नाम"


def proper_name(words: list[Word], i: int) -> bool:
    """Word ``i`` names one person or place (व्यक्तिवाचक: सुग्रीव, लङ्का), as against a noun of a kind (पुरी,
    हरिवर). In पुरीम् लङ्काम्, हरिवरस् सुग्रीवस् the name heads and the common noun says what it is: the
    reference files' convention, not a rule of the grammar. The meaning table must class the lemma as a name,
    the form must not be plural (a name names one: हरयस्, दानवास् name a kind), and where the corpus gives the
    lemma common senses too (हरि "monkey", कृष्ण "black", भीम "terrible") the sense chosen in context
    (mayur.senses) must be a name (a capitalised label)."""
    from mayur import gloss, senses

    m = words[i].morph
    entry = gloss._draft().get(m.lemma) or []
    if len(entry) < 2 or entry[1] != "name" or m.vacana == "बहुवचन":
        return False
    line = [k for k, w in enumerate(words) if w.line == words[i].line and w.morph is not None]
    slots = [senses.slot_of_morph(words[k].morph, words[k].in_compound) for k in line]
    label, _ = senses.choose(m.lemma, senses.context_at(slots, line.index(i)))
    return not label or label[:1].isupper()


def resumes(words: list[Word], i: int) -> bool:
    """सस् च सर्वान् समानीय वानरान् वानरर्षभस्: तद् standing before the words that agree with it in its
    half-verse, and next to none of them (particles apart), resumes the one already spoken of (a सर्वनाम,
    1.1.27, standing for him); the nominals after it say what he is. That the pronoun is then the head
    follows the reference files' convention. Right before its noun it points at it instead (सस् कपिस्)."""
    m = words[i].morph
    if m is None or m.kind != "subanta" or m.lemma not in ANAPHORIC:
        return False
    agreeing = [j for j, w in enumerate(words) if j != i and not w.in_compound and w.morph is not None
                and w.morph.kind == "subanta" and _same(m, w.morph)]
    partners = [j for j in agreeing if words[j].line == words[i].line]
    if _named_before(words, i, agreeing):
        return False
    k = following(words, i)
    while k is not None and words[k].form in PARTICLES:
        k = following(words, k)
    return bool(partners) and min(partners) > i and k not in partners


def _named_before(words: list[Word], i: int, agreeing: list[int]) -> bool:
    """रामस् वीरस् । सस् च … आगच्छत्: an agreeing noun in the half-verse before, which has no finite verb of its own
    and so belongs to the clause of तद्'s half-verse, names the one तद् resumes; that noun, not the pronoun, is
    spoken of. (TOP is given over the members of तद्'s own half-verse only.)"""
    before = words[i].line - 1
    if any(w.line == before and is_finite(w.morph) for w in words):
        return False
    return any(words[j].line == before and not words[j].morph.krt and lemma_class(words[j].morph.lemma) == "noun"
               for j in agreeing)


def _same(a: Morph, b: Morph) -> bool:
    return (a.vibhakti, a.vacana, a.linga) == (b.vibhakti, b.vacana, b.linga)


def pointer_stays(words: list[Word], parts: list[list[int]]) -> list[list[int]]:
    """लोके ऽस्मिन् स्वे स्वे धर्मे: when an agreement group is parted at its nouns, a demonstrative standing
    right after a noun stays with that noun (it points at the one just named: पुत्रम् तम्, लोके ऽस्मिन्);
    it does not open the next phrase."""
    out = [list(p) for p in parts]
    for k in range(1, len(out)):
        first, prev = out[k][0], out[k - 1][-1]
        m = words[first].morph
        if len(out[k]) > 1 and m is not None and m.lemma in DEMONSTRATIVE and following(words, prev) == first:
            out[k - 1].append(out[k].pop(0))
    return out


def passive_karma(n: Optional[Morph], v: Optional[Morph]) -> bool:
    """``n`` can be the कर्म expressed by the passive verb ``v``: a nominative agreeing with it in person
    and number, as the agent agrees with an active verb (3.4.69 लः कर्मणि च भावे चाकर्मकेभ्यः: the ending
    expresses the कर्म; 2.3.46 its case is प्रथमा)."""
    if n is None or v is None or not (is_case(n, PRATHAMA) and is_finite(v)):
        return False
    return v.prayoga == "कर्मणि" and n.vacana == v.vacana and nominal_person(n) == (v.purusha or "प्रथमपुरुष")
