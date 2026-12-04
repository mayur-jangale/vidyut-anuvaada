"""Predicate (विधेय) against attribute (विशेषण) and subject (कर्ता) (part of mayur.vakya).

A clause says something of its subject (उद्देश्य) by a verb or, with the copula अस्/भू expressed or understood
(अध्याहार), by a nominative that agrees with the subject (2.3.46 प्रातिपदिकार्थलिङ्गपरिमाणवचनमात्रे प्रथमा).
The rules here decide which nominative carries the predication, by grammatical category only: kṛt suffix,
case, number, gender, upasarga, pronoun class. All strings Devanagari.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from mayur.model import Morph, Word
from mayur.shabdabodha import (COPULA, PRATHAMA, PRONOUNS, agrees, is_case, is_finite, karta_agrees)
from mayur.vakya_head import passive_karma

# Present participles: लटः शतृशानचावप्रथमासमानाधिकरणे (3.2.124) and ताच्छील्यवयोवचनशक्तिषु चानश् (3.2.129).
# In the active they express the agent (3.4.67 कर्तरि कृत्); a शानच् on the passive aṅga (यक्) expresses the कर्म
# (3.4.69), see ``passive_participle``.
PRESENT_PARTICIPLE = ("शतृ", "शानच्", "चानश्")
# third-person pronouns that point at or relate to a referent (a closed class; अस्मद्/युष्मद् are handled apart)
DEMONSTRATIVE_OR_RELATIVE = {"तद्", "एतद्", "इदम्", "अदस्", "यद्", "किम्"}
# सर्वादीनि सर्वनामानि (1.1.27): the members of the सर्वादि list that stand for a referent by themselves, as a noun
# does (सर्वम् निवेदितम् "all was told"; अन्ये वदन्ति). Not सम, a सर्वनाम only in the sense "all" and as a rule
# "same, equal"; not पूर्व, पर, अवर, दक्षिण, उत्तर, अपर, अधर, which are सर्वनाम only of relative position
# (1.1.34 व्यवस्थायामसंज्ञायाम्) and say where a thing is; not स्व (1.1.35) or अन्तर (1.1.36); and not the
# reciprocals and distributives the corpus also tags as pronouns (अन्योन्य, परस्पर, इतरेतर, एकैक, अनेक), which are
# not in the list. (तद्, यद्, किम् … are vakya's PRONOUNS.)
REFERENT_SARVANAMA = frozenset({"सर्व", "विश्व", "उभ", "उभय", "अन्य", "अन्यतर", "इतर", "कतर", "कतम", "एनद्", "त्य",
                                "क", "कश्चित्", "कश्चन"})


def is_copula(m: Optional[Morph]) -> bool:
    """अस्, भू 'to be' without an upasarga: the copula, whose second nominative is a predicate (विधेय). With an
    upasarga the root means something else (उपसर्गेण धात्वर्थो बलादन्यत्र नीयते, the traditional kārikā; 1.4.59
    उपसर्गाः क्रियायोगे names them: संभू 'arise', अनुभू 'experience', प्रभू 'have power'), and its nominatives are agent
    and qualifiers as with any other verb."""
    return m is not None and (m.root or "") in COPULA and not m.prefixes


def expressed_by(n: Optional[Morph], v: Optional[Morph]) -> bool:
    """The nominative ``n`` can be the kāraka the finite verb ``v`` expresses (3.4.69 लः कर्मणि च भावे
    चाकर्मकेभ्यः, 2.3.46): its कर्ता when the verb is active, its कर्म when the verb is passive; either way person
    (1.4.105–108) and number agree with the ending (वक्ष्यामि अहम् … श्रूयते keeps अहम् with वक्ष्यामि: the passive is
    in the third person)."""
    return n is not None and v is not None and (karta_agrees(n, v) or passive_karma(n, v))


def joins_next_verb(words: list[Word], i: int, prev: int, nxt: int) -> bool:
    """vakya._segment: the nominative ``i`` stands after the finite verb ``prev`` of its half-verse, which it agrees
    with as agent, and before the next one, ``nxt``. It belongs to the clause of ``nxt`` when ``nxt`` expresses it:
    as agent (else वक्ष्यामि अहम्: the subject stands after its verb), or as the कर्म of a passive verb (रामस् स्वपिति
    कथा श्रूयते) — but not when ``prev`` would then have no word for its own agent: the active ending expresses
    the कर्ता (3.4.69), and the one named beside it is that agent (उवाच रामस् श्रूयताम् इति: the speaker;
    गच्छति रामस् कथा श्रूयते: रामस् goes, कथा is heard)."""
    n, v = words[i].morph, words[nxt].morph
    if karta_agrees(n, v):
        return True
    return passive_karma(n, v) and _other_agent(words, i, prev)


def _names(words: list[Word], j: int) -> bool:
    from mayur.vakya_nominal import can_be_subject

    w = words[j]
    return not w.in_compound and w.morph is not None and is_case(w.morph, PRATHAMA) and can_be_subject(words, j, True)


def _other_agent(words: list[Word], i: int, prev: int) -> bool:
    """A nominative besides ``i``, not of its phrase, that names the agent of ``prev``: before ``prev`` in its
    clause, also in an earlier half-verse when no finite verb stands between (… यदुकुलोद्वहः । आमन्त्र्य दारुकं
    प्राह) and that half-verse says nothing of it (``_own_predicate``), or between ``prev`` and ``i``."""
    vm, m = words[prev].morph, words[i].morph
    for j in range(len(words)):
        if j == i or not _names(words, j) or not karta_agrees(words[j].morph, vm):
            continue
        if j < prev and not any(is_finite(words[k].morph) for k in range(j + 1, prev)) \
                and (words[j].line == words[prev].line or not _own_predicate(words, j)):
            return True
        if prev < j < i and not agrees(words[j].morph, m):
            return True
    return False


def _own_predicate(words: list[Word], j: int) -> bool:
    """The verbless half-verse of the nominative ``j`` is a clause of its own about it: it holds a kṛt predicate
    (vakya_clause.line_predicate: रामः वनम् गतः) or an adjective agreeing with ``j`` (सीता सुन्दरी: with the copula
    understood, 2.3.46). Then ``j`` is the subject of that clause, not the agent of a later verb."""
    from mayur.shabdabodha import lemma_class
    from mayur.vakya_clause import line_predicate

    if line_predicate(words, j) is not None:
        return True
    return any(k != j and words[k].line == words[j].line and _free_nominative(words, k)
               and agrees(words[k].morph, words[j].morph) and lemma_class(words[k].morph.lemma) == "adjective"
               and words[k].morph.lemma not in PRONOUNS for k in range(len(words)))


def _free_nominative(words: list[Word], i: int) -> bool:
    """A nominative word of its own: not a compound member and not the final of a compound."""
    w = words[i]
    return w.morph is not None and not w.in_compound and not (i > 0 and words[i - 1].in_compound) \
        and is_case(w.morph, PRATHAMA)


def participle_predicate(words: list[Word], idx: list[int], main: Optional[int]) -> list[int]:
    """बालकस् जलम् पिबन्: in a clause with no finite verb and no क्त / कृत्य predicate, the one present
    participle agreeing with the subject carries the action, and the subject is its कर्ता (3.4.67 कर्तरि कृत्).
    3.2.124 forms the participle where it does not agree with a nominative; its agreeing use, as here, goes beyond
    that condition, and taking it as the predicate (क्रिया) follows the convention of the reference sets ("no
    finite main verb; the participle is taken as predicate"). A passive participle (हन्यमान) is left alone: its
    subject is not its agent. With two or more such participles nothing is chosen."""
    subject = words[main].morph if main is not None else None
    if subject is None:
        return []
    found = [i for i in idx if i != main and _free_nominative(words, i) and _participle_of(words[i].morph, subject)]
    return found if len(found) == 1 else []


def _participle_of(m: Optional[Morph], subject: Morph) -> bool:
    return m is not None and m.krt in PRESENT_PARTICIPLE and agrees(m, subject) and not passive_participle(m)


def passive_participle(m: Morph) -> bool:
    """यक् + शानच् (हन्यमान 'being killed', श्रूयमाण): the participle stands for a कर्मणि लट् (3.4.69), so it
    expresses the कर्म, not the agent. Known by the passive लट् of the same root on the same aṅga; when the same
    aṅga is also the root's active present (युध्यमान 'fighting', मन्यमान: दिवादि roots have य in both) it is taken
    as active, as the agent reading is the common one."""
    if m.krt != "शानच्" or not m.stem or not m.stem.endswith(("मान", "माण")):
        return False
    from mayur import bridge

    finite = [e.morph for e in bridge.lookup(m.stem[: -len("मान")] + "ते") if e.entry == "tinanta"
              and e.morph.lakara == "लट्" and e.morph.purusha == "प्रथमपुरुष" and e.morph.vacana == "एकवचन"
              and e.morph.root == m.root]
    return any(f.prayoga in ("कर्मणि", "भावे") for f in finite) and not any(f.prayoga in (None, "कर्तरि")
                                                                          for f in finite)


def pronoun_subject_of_copula(words: list[Word], notes: list[str]) -> list[Word]:
    """शिष्यास् ये आसन्: with the copula, a demonstrative or relative pronoun (सर्वनाम, 1.1.27) agreeing with
    the noun taken as कर्ता names what is spoken of (उद्देश्य), and the noun is said of it (विधेय), as vakya already
    does inside one phrase (सस् राजा अस्ति "he is a king"). The pronoun becomes the कर्ता of the copula, the noun
    its विधेय. Returns a new list; ``notes`` gets one line per change."""
    out = list(words)
    for p, w in enumerate(out):
        k = w.head
        if w.role != "विशेषण" or k is None or w.morph is None or w.morph.lemma not in DEMONSTRATIVE_OR_RELATIVE \
                or not is_case(w.morph, PRATHAMA) or out[k].role != "कर्ता":
            continue
        v, km = out[k].head, out[k].morph
        if v is None or not is_copula(out[v].morph) or km is None or km.lemma in PRONOUNS or not agrees(w.morph, km):
            continue
        out[p] = replace(w, role="कर्ता", head=v)
        out[k] = replace(out[k], role="विधेय", head=p)
        notes.append(f"{w.form} {out[k].form} {out[v].form}: with the copula the pronoun is the subject and "
                     f"{out[k].form} is said of it (विधेय)")
    return out
