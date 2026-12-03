"""Governors of the oblique कारक (करण, सम्प्रदान, अपादान, अधिकरण) once every phrase has its first link
(part of mayur.vakya; ``oblique_governors`` is run by assign_roles after the nominal clauses are built).

1. ``own_line_verbal``: सुग्रीवाय … शंसन् — an oblique कारक followed in its half-verse by a verbal form that
   takes कारक (absolutive, infinitive, participle: 3.4.67 कर्तरि कृत्) stays with it.
2. ``attach_unlinked``: a कारक is named only with respect to an action (1.4.23 कारके), so one left without a
   governor because its half-verse has no verbal belongs to an action of the verse: दशमे अहनि … ।
   अवर्तत … — the nearest verbal form.
3. ``kta_agents``: the तृतीया governed by a क्त is its agent (2.3.18 कर्तृकरणयोस्तृतीया): the क्त expresses
   the कर्म (3.4.70 तयोरेव कृत्यक्तखलर्थाः), so the agent is not expressed (2.3.1 अनभिहिते) — युद्धशौण्डेन … हतः.
   Not with the क्त of a root of motion or an intransitive root, which may express the agent itself (3.4.72
   गत्यर्थाकर्मक…: कर्मणा तुष्टम्, सुग्रीवेण समागतः), nor with a क्त of being furnished or parted (युक्त, हीन:
   vakya.FURNISHED), whose तृतीया is the means.
4. ``copula_obliques``: सुग्रीवः शङ्कितः आसीत् … राघवे — with अस् / भू as copula and a कृत् predicate the action
   is the कृत्'s (शङ्क्); the copula states only being (सत्ता), so the oblique कारक of the clause are the कृत्'s.
5. ``salutation``: नमस्, स्वस्ति … (2.3.16) with a dative अस्मद् / युष्मद् — see that function.

``nearer_verbal`` is used by vakya.assign_roles for the तृतीया. Where several governors are allowed, taking
the nearest is a choice, not a rule.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from mayur.model import Word
from mayur.shabdabodha import COPULA, PRATHAMA, is_case, is_finite

OBLIQUE_KARAKA = ("करण", "सम्प्रदान", "अपादान", "अधिकरण")
VERBAL_ROLES = ("क्रिया", "पूर्वकालक्रिया", "तुमर्थ")
PREDICATE_KRT = {"क्त", "क्तवतु", "शतृ", "शानच्", "तव्य", "अनीयर्", "यत्", "ण्यत्", "क्यप्"}
OWN_KARAKA_KRT = {"क्त्वा", "ल्यप्", "तुमुन्", "शतृ", "शानच्", "चानश्", "क्तवतु", "क्वसु", "कानच्", "तृच्", "णिनि"}
SALUTATION = {"नमस्", "स्वस्ति", "स्वाहा", "स्वधा", "वषट्"}  # 2.3.16 (closed list; अलम् 'enough' names no one)
PERSONAL = {"अस्मद्", "युष्मद्"}


def oblique_governors(words: list[Word], notes: list[str]) -> None:
    """The steps of the module doc, in order (in place)."""
    own_line_verbal(words, notes)
    attach_unlinked(words, notes)
    kta_agents(words, notes)
    copula_obliques(words, notes)  # (after 3: वीर्येण शङ्कितः आसीत्, a state of the subject, keeps its करण)
    salutation(words, notes)


def nearer_verbal(words: list[Word], i: int, near: Optional[int], kta: Optional[int]) -> bool:
    """पादाङ्गुष्ठेन चिक्षेप सम्पूर्णम्, चञ्चुप्रहारेण विभिद्य व्यापादितः: the तृतीया goes with the verbal form standing
    nearer to it in its half-verse (finite verb, absolutive, infinitive, participle) rather than with a क्त two
    words away, which then qualifies another word or closes the clause."""
    return kta is not None and near is not None and words[near].line == words[i].line and abs(near - i) < abs(kta - i)


def own_line_verbal(words: list[Word], notes: list[str]) -> None:
    """सुग्रीवाय च तत्सर्वं शंसन्: an oblique कारक followed in its half-verse by a verbal form of its own stays with
    the nearest such form, as the clause rules chose it (vakya._line_verbal); it is not handed to the predicate
    of the verbless clause or to a verb of another half-verse. Only a form after the word counts (कुक्कुटेन
    आगत्य … शरीरे … कृतः: the कारक stands before its governor, the order of prose). In place."""
    for i, w in enumerate(words):
        h = w.head
        if w.role not in OBLIQUE_KARAKA or h is None or w.in_compound or words[h].morph is None:
            continue
        own = [j for j, o in enumerate(words) if j > i and o.line == w.line and not o.in_compound
               and o.morph is not None and o.morph.krt in OWN_KARAKA_KRT and o.head != i]
        v = min(own) if own else None
        if v is not None and v != h and (words[h].line != w.line or abs(v - i) < abs(h - i)) \
                and not is_finite(words[h].morph):
            words[i] = replace(w, head=v)
            notes.append(f"{w.form}: {w.role} of {words[v].form}, the nearest verbal form of its half-verse")


def attach_unlinked(words: list[Word], notes: list[str]) -> None:
    """Oblique कारक with no governor: the nearest verbal form of the verse (1.4.23; in place)."""
    verbals = [j for j, w in enumerate(words) if not w.in_compound and w.morph is not None and w.role in VERBAL_ROLES
               and (is_finite(w.morph) or w.morph.krt is not None)]
    for i, w in enumerate(words):
        if w.role not in OBLIQUE_KARAKA or w.head is not None or w.in_compound or not verbals:
            continue
        v = min(verbals, key=lambda j: (abs(j - i), j < i))
        words[i] = replace(w, head=v)
        notes.append(f"{w.form}: {w.role} of {words[v].form}, the nearest action of the verse (1.4.23 कारके)")


def kta_agents(words: list[Word], notes: list[str]) -> None:
    """A तृतीया governed by a क्त is its agent (2.3.18, 3.4.70), save the exceptions of the module doc."""
    from mayur.karaka_rules import GATI_AKARMAKA
    from mayur.vakya import FURNISHED
    from mayur.vakya_clause import AKARMAKA

    for i, w in enumerate(words):
        h = w.head
        if w.role != "करण" or h is None or w.in_compound or w.morph is None or w.morph.vibhakti != "तृतीया":
            continue
        m = words[h].morph
        if m is None or m.kind != "subanta" or m.krt != "क्त" or (m.root or "") in GATI_AKARMAKA | AKARMAKA \
                or (m.stem or words[h].form).startswith(FURNISHED):
            continue
        words[i] = replace(w, role="कर्ता")
        notes.append(f"{w.form}: कर्ता of the क्त {words[h].form}, which expresses the कर्म (3.4.70, 2.3.18)")


def _krt_predicate(words: list[Word], v: int) -> Optional[int]:
    """The nominative कृत् predicate of the copula ``v``: विधेय of its कर्ता, in the half-verse of ``v``."""
    subjects = [k for k, w in enumerate(words) if w.head == v and w.role == "कर्ता"]
    preds = [p for p, w in enumerate(words) if w.head in subjects and w.role == "विधेय" and not w.in_compound
             and w.line == words[v].line and w.morph is not None and is_case(w.morph, PRATHAMA)
             and w.morph.krt in PREDICATE_KRT]
    return min(preds, key=lambda p: abs(p - v)) if preds else None


def copula_obliques(words: list[Word], notes: list[str]) -> None:
    """शङ्कितः आसीत् … राघवे: the oblique कारक of a copula with a कृत् predicate go to the कृत् (in place)."""
    for v, w in enumerate(words):
        if w.role != "क्रिया" or not is_finite(w.morph) or (w.morph.root or "") not in COPULA:
            continue
        p = _krt_predicate(words, v)
        if p is None:
            continue
        for i, o in enumerate(words):
            if o.head == v and o.role in OBLIQUE_KARAKA:
                words[i] = replace(o, head=p)
                notes.append(f"{o.form}: {o.role} of {words[p].form}, the action; {w.form} is the copula")


def salutation(words: list[Word], notes: list[str]) -> None:
    """तुभ्यं सर्वात्मने नमः: with नमस्, स्वस्ति … (2.3.16) the one saluted is one person; when a dative अस्मद् /
    युष्मद् names him, it is the सम्प्रदान of the salutation (karaka.UPAPADA_ROLE) and the other datives of its
    number in the verse are his epithets (समानाधिकरण: विशेषण of the pronoun, which has no gender of its own).
    The reading of the datives as one person follows the reference sets' convention. In place."""
    said = [k for k, w in enumerate(words) if not w.in_compound and w.morph is not None
            and {w.morph.lemma, w.form, w.morph.stem} & SALUTATION]
    pron = [k for k, w in enumerate(words) if not w.in_compound and w.morph is not None and w.morph.lemma in PERSONAL
            and w.morph.vibhakti == "चतुर्थी"]
    if not said or len(pron) != 1:
        return
    p = pron[0]
    words[p] = replace(words[p], role="सम्प्रदान", head=min(said, key=lambda k: abs(k - p)))
    for j, w in enumerate(words):
        m = w.morph
        if j != p and not w.in_compound and m is not None and m.kind == "subanta" and m.vibhakti == "चतुर्थी" \
                and m.vacana == words[p].morph.vacana:
            words[j] = replace(w, role="विशेषण", head=p)
            notes.append(f"{w.form}: epithet of {words[p].form}, the one saluted (2.3.16)")
