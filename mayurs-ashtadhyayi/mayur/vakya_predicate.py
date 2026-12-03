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
from mayur.shabdabodha import (COPULA, PRATHAMA, PRONOUNS, agrees, is_case, is_finite, karta_agrees,
                               nominal_person)

# लटः शतृशानचौ (3.2.124) and ताच्छील्यवयोवचनशक्तिषु चानश् (3.2.129): present participles, which express the
# agent (3.4.67 कर्तरि कृत्)
PRESENT_PARTICIPLE = ("शतृ", "शानच्", "चानश्")
# third-person pronouns that point at or relate to a referent (a closed class; अस्मद्/युष्मद् are handled apart)
DEMONSTRATIVE_OR_RELATIVE = {"तद्", "एतद्", "इदम्", "अदस्", "यद्", "किम्"}


def is_copula(m: Optional[Morph]) -> bool:
    """अस्, भू 'to be' without an upasarga: the copula, whose second nominative is a predicate (विधेय). With an
    upasarga the root means something else (1.4.59 उपसर्गाः क्रियायोगे: संभू 'arise', अनुभू 'experience', प्रभू 'have
    power'), and its nominatives are agent and qualifiers as with any other verb."""
    return m is not None and (m.root or "") in COPULA and not m.prefixes


def expressed_by(n: Optional[Morph], v: Optional[Morph]) -> bool:
    """The nominative ``n`` can be the kāraka the finite verb ``v`` expresses (3.4.69 लः कर्मणि च भावे
    चाकर्मकेभ्यः, 2.3.46): its कर्ता when the verb is active, its कर्म when the verb is passive; either way person
    (1.4.105–108) and number agree with the ending. Used by vakya._segment: in रामस् स्वपिति कथा श्रूयते the
    nominative before the passive verb belongs to its clause, not to the verb before it (वक्ष्यामि अहम् … श्रूयते
    keeps अहम् with वक्ष्यामि: the passive is in the third person)."""
    if n is None or v is None:
        return False
    if karta_agrees(n, v):
        return True
    return is_case(n, PRATHAMA) and is_finite(v) and v.prayoga == "कर्मणि" and n.vacana == v.vacana \
        and nominal_person(n) == (v.purusha or "प्रथमपुरुष")


def _free_nominative(words: list[Word], i: int) -> bool:
    """A nominative word of its own: not a compound member and not the final of a compound."""
    w = words[i]
    return w.morph is not None and not w.in_compound and not (i > 0 and words[i - 1].in_compound) \
        and is_case(w.morph, PRATHAMA)


def participle_predicate(words: list[Word], idx: list[int], main: Optional[int]) -> list[int]:
    """बालकस् जलम् पिबन्: in a clause with no finite verb and no क्त / कृत्य predicate, the one present
    participle agreeing with the subject (3.2.124, 3.4.67 कर्तरि कृत्) carries the action, and the subject is its
    कर्ता. (That the participle is then marked क्रिया follows the convention of the reference sets: "no finite
    main verb; the participle is taken as predicate".) With two or more such participles nothing is chosen."""
    subject = words[main].morph if main is not None else None
    if subject is None:
        return []
    found = [i for i in idx if i != main and _free_nominative(words, i) and _participle_of(words[i].morph, subject)]
    return found if len(found) == 1 else []


def _participle_of(m: Optional[Morph], subject: Morph) -> bool:
    return m is not None and m.krt in PRESENT_PARTICIPLE and agrees(m, subject)


def pronoun_subject_of_copula(words: list[Word], notes: list[str]) -> None:
    """शिष्यास् ये आसन्: with the copula, a demonstrative or relative pronoun (सर्वनाम, 1.1.27) agreeing with
    the noun taken as कर्ता names what is spoken of (उद्देश्य), and the noun is said of it (विधेय), as vakya already
    does inside one phrase (सस् राजा अस्ति "he is a king"). The pronoun becomes the कर्ता of the copula, the noun
    its विधेय. (In place, like the caller.)"""
    for p, w in enumerate(words):
        k = w.head
        if w.role != "विशेषण" or k is None or w.morph is None or w.morph.lemma not in DEMONSTRATIVE_OR_RELATIVE \
                or not is_case(w.morph, PRATHAMA) or words[k].role != "कर्ता":
            continue
        v, km = words[k].head, words[k].morph
        if v is None or not is_copula(words[v].morph) or km is None or km.lemma in PRONOUNS or not agrees(w.morph, km):
            continue
        words[p] = replace(w, role="कर्ता", head=v)
        words[k] = replace(words[k], role="विधेय", head=p)
        notes.append(f"{w.form} {words[k].form} {words[v].form}: with the copula the pronoun is the subject and "
                     f"{words[k].form} is said of it (विधेय)")

