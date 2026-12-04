"""Genitive owners decided by position (part of mayur.vakya; षष्ठी शेषे 2.3.50 licenses the link).

* ते, मे, नः, वः — the enclitic forms of युष्मद्/अस्मद् (8.1.20–22) never open a pāda (8.1.18
  अनुदात्तं सर्वमपादादौ) and lean on the word before them: अधिकारः ते 'your right'. Directly after a
  noun they belong to it.
* a pronoun in the षष्ठी right before another genitive noun is that noun's owner: मम मित्रस्य पुत्रः.
* else the nearest nominal; a pronoun and a participle qualifying a noun are passed over (attach_genitives).
* शराणां धनुषश्च: genitives joined by च/वा share their owner (joined_genitive).
* सुकृतेनापि ते शपे: an enclitic that is the dative as well (8.1.21–22) is the सम्प्रदान of a verb that wants
  one (dative_enclitic).

Taking the neighbouring word is a choice among the readings 2.3.50 allows, not a rule.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Callable, Optional

from mayur.karaka import NO_GENITIVE
from mayur.model import Morph, Word
from mayur.shabdabodha import (FEAR, FIRST_PERSON, PRATHAMA, PRONOUNS, SAMBODHANA, SECOND_PERSON, SHASHTHI,
                               is_finite, lemma_class)

ENCLITIC_PRONOUN = {"ते", "मे", "नः", "वः", "नस्", "वस्"}


def _noun(words: list[Word], j: int) -> bool:
    m = words[j].morph
    return m is not None and not words[j].in_compound and m.kind == "subanta" and not m.krt \
        and lemma_class(m.lemma) == "noun"


def enclitic_owner(words: list[Word], g: int) -> Optional[int]:
    """The noun right before an enclitic ते/मे of the षष्ठी (no particle between)."""
    if words[g].form not in ENCLITIC_PRONOUN or g == 0 or words[g - 1].line != words[g].line:
        return None
    m = words[g - 1].morph
    return g - 1 if _noun(words, g - 1) and m.vibhakti not in (SHASHTHI, SAMBODHANA) else None


def genitive_after(words: list[Word], g: int, group: list[int]) -> Optional[int]:
    """मम मित्रस्य: the genitive noun right after a genitive pronoun, outside its own phrase."""
    m = words[g].morph
    j = g + 1
    if not (m.lemma in FIRST_PERSON | SECOND_PERSON | PRONOUNS) or j >= len(words) or j in group \
            or words[j].line != words[g].line:
        return None
    return j if _noun(words, j) and words[j].morph.vibhakti == SHASHTHI else None


# मतिबुद्धिपूजार्थेभ्यश्च (3.2.188): the क्त of roots of thinking, wishing, knowing and honouring has present sense
# (राज्ञां मतः, इष्टः, बुद्धः, ज्ञातः, विदितः, पूजितः, अर्चितः), and its agent stands in the genitive (2.3.67)
PRESENT_KTA_ROOTS = frozenset({"मन्", "इष्", "बुध्", "ज्ञा", "विद्", "पूज्", "पूजि", "अर्च्", "अर्चि"})  # (पूजि, अर्चि: चुरादि)


def _passed_over(words: list[Word], j: int, over_verb: bool, g: int) -> bool:
    """Words a genitive reaches across to its owner: particles, compound members (a compound is reached at
    its final member), an address (it stands outside the clause, 2.3.47 / 8.1.19: नाघम् प्रजेश बालानाम्; not
    the word of selection of the genitive ``g``, see ``_address``), with
    ``over_verb`` a finite verb, and the words that do not own it (see attach_genitives): a pronoun (तस्य सा
    प्रिया, धनुषः अहम् अनृणः) and a participle qualifying a noun (अस्य सम्भूतं नेत्रम्): 2.3.69 denies such a kṛt
    the genitive of its agent and object (2.3.65), and the owner the reference sets give is the noun. Not a क्त
    of present sense (3.2.188), which takes the genitive of its agent (2.3.67: राज्ञां पूजितः ब्राह्मणः)."""
    w = words[j]
    m = w.morph
    return m.kind == "avyaya" or (over_verb and is_finite(m)) or w.in_compound or _address(words, j, g) \
        or m.lemma in PRONOUNS or (m.krt in NO_GENITIVE and w.role in ("विशेषण", "विधेय") and w.head is not None
                                   and words[w.head].morph is not None and words[w.head].morph.kind == "subanta"
                                   and not (m.krt == "क्त" and (m.root or "") in PRESENT_KTA_ROOTS))


# Words that single one out of a class (निर्धारण): the class stands in the genitive (2.3.41 यतश्च निर्धारणम्),
# also when the word is an address: शिल्पवतां वर "best of craftsmen", वदतां वर
SELECTION = frozenset({"वर", "श्रेष्ठ", "उत्तम", "सत्तम", "प्रवर", "वरिष्ठ", "श्रेष्ठतम", "अग्र्य"})


def _address(words: list[Word], j: int, g: int) -> bool:
    """Word ``j`` is a vocative that stands outside the clause, which the genitive ``g`` passes over; not when
    ``j`` is the word of selection of ``g`` (``_selects``)."""
    return words[j].morph.vibhakti == SAMBODHANA and not _selects(words, j, g)


def _selects(words: list[Word], j: int, g: int) -> bool:
    """2.3.41 यतश्च निर्धारणम्: the vocative ``j`` singles one out of the class that the genitive ``g`` names
    (शिल्पवताम् वर). The class is a group (the Kāśikā: समुदायादेकदेशस्य पृथक्करणं निर्धारणम्), so ``g`` is plural; a
    singular genitive beside the vocative is taken as an owner (तस्य … पुत्रम्: a choice). And ``j`` is a word of
    SELECTION standing by itself: at the end of a compound (राज-श्रेष्ठ, नृप-उत्तम) the compound names its class
    already, and a genitive beside it is no class."""
    m = words[j].morph
    return m.vibhakti == SAMBODHANA and bool({m.lemma, m.stem or m.lemma} & SELECTION) \
        and not (j > 0 and words[j - 1].in_compound) and words[g].morph is not None \
        and words[g].morph.vacana == "बहुवचन"


def _adjacent_nominal(words: list[Word], g: int, over_verb: bool = False,
                      span: Optional[tuple[int, int]] = None) -> Optional[int]:
    """Non-genitive nominal next to the genitive phrase (skipping particles), following first; with
    ``over_verb`` an oblique noun standing after the verb counts too (सिंहस्य प्रविशन्ति मुखे). ``span``:
    first and last word of the genitive phrase (मम भोक्तुकामस्य विघ्नम्: the noun after the whole phrase)."""
    first, last = span or (g, g)
    for step in (1, -1):
        j = (last if step == 1 else first) + step
        crossed = False
        while 0 <= j < len(words) and words[j].line == words[g].line and words[j].morph is not None \
                and _passed_over(words, j, over_verb, g):
            crossed = crossed or is_finite(words[j].morph)
            j += step
        if crossed and step == 1 and 0 <= j < len(words) and words[j].morph is not None \
                and words[j].morph.vibhakti == PRATHAMA:
            continue  # कस्य बिभ्यति देवास्: the nominative after the verb is its subject, not the genitive's noun
        # (कालः गच्छति धीमताम्: with nothing after it, a verse-final genitive reaches back over the verb)
        if 0 <= j < len(words) and words[j].line == words[g].line and not words[j].in_compound \
                and words[j].morph is not None and words[j].morph.kind == "subanta" \
                and words[j].morph.vibhakti != SHASHTHI and not _address(words, j, g):
            return j
    return None


def _solid(words: list[Word], group: list[int]) -> bool:
    """One unbroken phrase (compound members and particles apart)."""
    return all(j in group or words[j].in_compound or (words[j].morph is not None and words[j].morph.kind == "avyaya")
               for j in range(min(group), max(group) + 1))


def _apart(words: list[Word], genitives: list[list[int]]) -> list[list[int]]:
    """ते … ते: two personal pronouns are never one phrase (neither qualifies the other)."""
    out = []
    for g in genitives:
        personal = [j for j in g if words[j].morph.lemma in FIRST_PERSON | SECOND_PERSON]
        rest = [j for j in g if j not in personal]
        out += [g] if len(personal) < 2 else [[j] for j in personal] + ([rest] if rest else [])
    return out


# Roots whose action is directed at a सम्प्रदान (a list by the rules' meaning classes, not a rule): giving and
# telling (1.4.32), रुच्यर्थ (1.4.33), श्लाघ्/ह्नु/शप् (1.4.34), स्पृह (1.4.36: the चुरादि root, स्पृहि in the
# lexicon), क्रुध् … (1.4.37); and the causative of धृ, धारि 'owe' (1.4.35 धारेरुत्तमर्णः), matched on
# bridge.base_root (धृ) with bridge.is_causative
DATIVE_ROOTS = frozenset({"दा", "यम्", "कथ्", "कथि", "वच्", "ब्रू", "शंस्", "ख्या", "शप्", "श्लाघ्", "ह्नु",
                          "स्पृह्", "स्पृहि", "रुच्", "क्रुध्", "द्रुह्", "ईर्ष्य्", "असूय्"})
CAUSATIVE_DATIVE_ROOTS = frozenset({"धृ"})


def takes_dative(m: Morph) -> bool:
    """The verb ``m`` is of a root that DATIVE_ROOTS lists (its base root; for धारि the causative of धृ)."""
    from mayur import bridge

    root = bridge.base_root(m)
    return root in DATIVE_ROOTS or (root in CAUSATIVE_DATIVE_ROOTS and bridge.is_causative(m))


def dative_enclitic(words: list[Word], g: int, verb: Optional[int]) -> bool:
    """सुकृतेनापि ते शपे: ते/मे (8.1.22 तेमयावेकवचनस्य) and वः/नः (8.1.21) are the षष्ठी and the चतुर्थी alike.
    With no noun before it to own it, beside a verb of its half-verse that takes a सम्प्रदान (DATIVE_ROOTS) and
    has none yet, it is that verb's सम्प्रदान (1.4.32, 2.3.13)."""
    w = words[g]
    if w.form not in ENCLITIC_PRONOUN or verb is None or enclitic_owner(words, g) is not None:
        return False
    v = words[verb]
    if v.line != w.line or not is_finite(v.morph) or not takes_dative(v.morph) or _dative_analysis(w) is None:
        return False
    return not any(o.head == verb and o.role == "सम्प्रदान" for o in words)


def _dative_analysis(word: Word) -> Optional[Morph]:
    """The lexicon's चतुर्थी analysis of the enclitic (same lemma and number): among the word's analyses, else
    from the lexicon (a reading built from other sources may hold the षष्ठी alone). None when there is none."""
    m = word.morph

    def fits(a: Morph) -> bool:
        return a.vibhakti == "चतुर्थी" and a.lemma == m.lemma and a.vacana == m.vacana
    found = next((a for a in word.analyses if fits(a)), None)
    if found is None:
        from mayur import lexicon

        found = next((a for a in lexicon.padas(word.form) if fits(a)), None)
    return found


def _as_dative(word: Word, verb: int) -> Word:
    """The enclitic read as the चतुर्थी (its lexicon analysis, ``_dative_analysis``), सम्प्रदान of ``verb``. A proof
    made for the षष्ठी is dropped, so that the gate proves the analysis now chosen."""
    a = _dative_analysis(word)
    k = word.analyses.index(a) if a in word.analyses else len(word.analyses)
    analyses = word.analyses if k < len(word.analyses) else word.analyses + [a]
    return replace(word, analyses=analyses, chosen=k, role="सम्प्रदान", head=verb, proof=None)


def attach_genitives(words_in: list[Word], genitives: list[list[int]],
                     verb_of: Callable[[int], Optional[int]]) -> list[Word]:
    """Each genitive phrase: सम्बन्ध of the adjacent nominal (2.3.50), else an argument of its clause's verb
    (``verb_of``); returns a new list. Taken over by a genitive's owner: a pronoun
    (it stands for one already named: the speaker, the one addressed, one pointed at) and a participle
    qualifying a noun (2.3.69 न लोकाव्ययनिष्ठाखलर्थतृनाम् denies it a genitive): the reference sets never give
    a genitive either as owner."""
    from mayur import vakya

    words = list(words_in)
    for group in _apart(words, genitives):
        head = max(group, key=lambda i: vakya._head_priority(words, i, []))
        verb = verb_of(head)
        if len(group) == 1 and dative_enclitic(words, head, verb):  # (नः … पृच्छताम्: an agreeing genitive
            # beside it shows the enclitic is the genitive)
            words[head] = _as_dative(words[head], verb)
            continue
        target = enclitic_owner(words, head)  # अधिकारः ते; मम मित्रस्य
        target = target if target is not None else genitive_after(words, head, group)
        target = target if target is not None else \
            _adjacent_nominal(words, head, span=(min(group), max(group)) if _solid(words, group) else None)
        fear = verb is not None and words[verb].morph.root in FEAR
        if target is None and not fear:
            target = _adjacent_nominal(words, head, over_verb=True)
        role = "अपादान" if target is None and fear else "सम्बन्ध"
        words[head] = replace(words[head], role=role, head=verb if target is None else target)
        for j in group:
            if j != head:
                words[j] = replace(words[j], role="विशेषण", head=head)
    for a in sorted((i for group in genitives for i in group if words[i].role == "सम्बन्ध"), reverse=True):
        b = joined_genitive(words, a)
        if b is not None and words[a].head != b:
            words[a] = replace(words[a], head=words[b].head)
    return words


CONJUNCTION = {"च", "वा"}


def joined_genitive(words: list[Word], a: int) -> Optional[int]:
    """शराणां धनुषश्च … अनृणः: the genitive right after ``a`` when च/वा joins the two (A B च, A च B च); conjuncts
    share one governor (as रामस् लक्ष्मणस् च share their verb), so ``a`` takes that genitive's owner."""
    b = a + 1
    marked = b < len(words) and words[b].form in CONJUNCTION
    b += marked
    if b + 1 >= len(words) or words[b].line != words[a].line or words[b].in_compound or words[b].role != "सम्बन्ध" \
            or words[b].morph is None or words[b].morph.vibhakti != SHASHTHI or words[b].head is None:
        return None
    return b if words[b + 1].form in CONJUNCTION else None
