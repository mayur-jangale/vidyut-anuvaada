"""Second pass over the समास type: rules that decide where the first pass (``samasa_type.decide``)
fell back to a default or chose among types the grammar leaves open.

Each rule reads the analysis (the members' classes, the final's gender, case and number, agreement
with a free word of the sentence, the genders of the kosha and the DCS dictionary), names the सूत्र
it applies, and replaces the first decision only when it fires; otherwise the first decision stands.
``DISABLED`` switches rules off by name (ablation, tests).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Optional, Sequence

from mayur import samasa_type as st
from mayur.model import Reading, Word
from mayur.samasa_tables import (AVYAYIBHAVA_FIRST, BEINGS, MEASURES, MULTIPLIERS, NUMERALS, POSSESSED, PRADI,
                                 RELATIONAL, SAHA, SVANGA, UPAPADA_FINALS)
from mayur.terms import PARTICIPLE_KRT

DISABLED: set[str] = set()


@dataclass(frozen=True)
class Ctx:
    reading: Reading
    members: tuple[int, ...]
    words: tuple[Word, ...]
    stems: tuple[str, ...]
    fcls: str
    pcls: str
    agrees: Optional[int]


def _ctx(reading: Reading, members: Sequence[int]) -> Ctx:
    words = tuple(reading.words[i] for i in members)
    return Ctx(reading, tuple(members), words, tuple(st.stem_of(w) for w in words), st.word_class(words[-1])[0],
               st.word_class(words[-2])[0], st.agreeing_word(reading, members))


def _default_tp(d: st.Decision) -> bool:
    """The first pass fell back to the षष्ठी default (no rule named the relation)."""
    return d.samasa == st.TATPURUSHA and d.rule == "षष्ठी"


@lru_cache(maxsize=50_000)
def dictionary_genders(stem: str) -> frozenset[str]:
    """The genders of the DCS dictionary's noun senses, leaving out senses that only name someone
    ("name of a merchant" makes धन no masculine noun)."""
    out: set[str] = set()
    for sense in st.dcs_senses(stem):
        items = str(sense.get("meanings", "")).split(";")
        if not all(i.strip().lower().startswith("name of") for i in items):
            out |= st.gender_letters(str(sense.get("grammar", "")))
    return frozenset(out)


def noun_genders(stem: str) -> frozenset[str]:
    """The genders of the stem as a common noun: the kosha's and the dictionary's noun senses."""
    return st.lexical_lingas(stem) | dictionary_genders(stem)


def _tap(stem: str, linga: str) -> str:
    """सलिला in पुण्यसलिला: an ā-stem the corpus never uses as a word, on a corpus noun that is not
    feminine in the dictionary, is the noun with टाप् as a qualifier (4.1.4)."""
    base = stem[:-1]
    if linga != st.F or not stem.endswith("ा") or st.corpus_class(stem) or st.corpus_class(base) != "noun":
        return ""
    own = dictionary_genders(base)
    return f"{base} ({'/'.join(sorted(own))}) takes टाप् as a qualifier: 4.1.4 अजाद्यतष्टाप्" \
        if own and st.F not in own else ""


def noun_gender_shift(word: Word) -> str:
    """Why the final pada is in a gender its noun stem does not have ("" if it is not), as
    ``samasa_type.gender_shift`` but with a कृत् noun's own gender (घञ्, ल्युट् ...: a participle has
    none), the genders of a name sense left out, ङीष् on a non-feminine body part (4.1.54), and a
    shortened feminine (1.2.48) whose short stem the corpus never uses as a word."""
    m = word.morph
    if m is None or not m.linga or m.krt in PARTICIPLE_KRT:
        return ""
    stem = st.stem_of(word)
    if stem.endswith("ी") and m.linga == st.F and not st.corpus_class(stem):  # not नदी, नारी, पुत्री: words
        base = stem[:-1]
        own = noun_genders(base)
        if base in SVANGA and own and st.F not in own:  # वटी, लोकी: no स्वाङ्ग, so no 4.1.54
            return f"{base} ({'/'.join(sorted(own))}) takes ङीष् as a qualifier: 4.1.54 स्वाङ्गाच्चोपसर्जनादसंयोगोपधात्"
    tap = _tap(stem, m.linga)
    if tap:
        return tap
    own = noun_genders(stem)
    if not own or not st.corpus_class(stem):
        return _shortened(stem, m.linga)
    if st.adjectival(stem) or m.linga in own:
        return ""
    return f"the compound is {m.linga}, {stem} is {'/'.join(sorted(own))}"


def _shortened(stem: str, linga: str) -> str:
    """महाप्रभ: प्रभा shortened (1.2.48); not a bound कृत् agent (वरप्रद "giving boons" is प्र + दा + क)."""
    long = stem + "ा"
    if stem in UPAPADA_FINALS:
        return ""
    if linga != st.F and st.lexical_lingas(long) == {st.F} and st.corpus_class(long):
        return f"{long} (स्त्रीलिङ्ग) shortened to {stem}: 1.2.48 गोस्त्रियोरुपसर्जनस्य"
    return ""


def _d(old: st.Decision, samasa: str, rule: str, note: str, **kw: str) -> st.Decision:
    classes = old.note.split("; classes:", 1)
    tail = f"; classes:{classes[1]}" if len(classes) == 2 else ""
    return st.Decision(samasa=samasa, rule=rule, note=note + tail, relation=kw.get("relation", ""),
                       inner=kw.get("inner", ""), bracket=old.bracket)


def _participle(word: Word, stem: str, cls: str) -> bool:
    """The member is used as a participle: its class says so, or its own analysis (the corpus tag, or the
    tagger's choice) is a participle, and it is no क्त form used as a noun (KTA_NOUNS: सुत, हित, भूत)."""
    m = word.morph
    return stem not in st.KTA_NOUNS and (cls == "participle" or (m is not None and m.krt in PARTICIPLE_KRT))


# णिनि: roots whose agent is where it acts (वर्तिन्, वासिन्: समीपे वर्तते) or lives by something (जीविन्: पापेन जीवति)
_LOCATIVE_ROOTS = {"वृत्", "वस्", "शी", "स्था", "आस्", "सद्", "चर्"}
_INSTRUMENT_ROOTS = {"जीव्"}
_POSSESSION = {"having", "possessing", "possessed", "wearing"}


def agent_sense(stem: str) -> bool:
    """The DCS dictionary's first adjective sense of the stem reads as an agent in one of its first two glosses
    ("piercing", "ifc. dwelling", "afraid of. fearing"), not as possession ("garlanded", "armed with a bow",
    "having a mark; wearing a mark", "possessing"): a णिनि of a root (3.2.78), not इनि on a noun (माला + इनि →
    मालिन्, 5.2.115 अत इनिठनौ)."""
    for sense in st.dcs_senses(stem):
        if str(sense.get("grammar", "")).startswith("adj"):
            text = re.sub(r"\([^)]*\)|\bifc\.", "", str(sense.get("meanings", "")))
            for gloss in [g.strip() for g in re.split(r"[;.]", text) if g.strip()][:2]:
                first = re.split(r"[\s,]", gloss, maxsplit=1)[0].lower()
                if first.endswith("ing") and first not in _POSSESSION:
                    return True
            return False
    return False


def _nini_relation(pcls: str, roots: Sequence[str]) -> tuple[str, str]:
    """The case of the first member of a णिनि उपपद, from what it is: an adverb (चिरजीवी: चिरं जीवति), the place
    of an intransitive root (समीपवर्ती: समीपे वर्तते), the means of living (पापजीवी: पापेन जीवति), else the object."""
    if pcls in ("adjective", "participle"):
        return "द्वितीया", "the first member is an adverb (क्रियाविशेषण, neuter accusative)"
    if pcls != "sarvadi" and any(r in _LOCATIVE_ROOTS for r in roots):
        return "सप्तमी", "the root is intransitive: the first member is the place, 2.3.36 सप्तम्यधिकरणे च"
    if pcls != "sarvadi" and any(r in _INSTRUMENT_ROOTS for r in roots):
        return "तृतीया", "the first member is the means, 2.3.18 कर्तृकरणयोस्तृतीया"
    return "द्वितीया", "the first member is the object, 2.3.2 कर्मणि द्वितीया"


def _upapada_nini(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """X-वेधिन्: a णिनि agent of a root, used as a qualifier (the corpus tags it an adjective, unlike the
    nouns पक्षिन्, मन्त्रिन्, and the dictionary glosses it as an agent, unlike मालिन्, धन्विन्, लिङ्गिन्, which
    are इनि on a noun), is bound to its upapada (3.2.78)."""
    fstem = c.stems[-1]
    if not fstem.endswith("िन्") or c.pcls in ("indeclinable", "numeral") or d.rule not in ("कर्मधारय", "षष्ठी") \
            or st.corpus_class(fstem) != "adjective" or not agent_sense(fstem):
        return None
    try:
        from mayur import lexicon
        roots = [m.root for m in lexicon.stems(fstem) if m.krt == "णिनि" and m.root]
    except Exception:  # noqa: BLE001 - lexicon unavailable
        return None
    if not any(not r.endswith("ि") for r in roots):  # अर्थिन् (अर्थि, a nominal verb) is a तद्धित, not a कृत्
        return None
    case, why = _nini_relation(c.pcls, roots)
    return _d(d, st.UPAPADA, "उपपद", f"{fstem} is a णिनि agent of a root (3.2.78 सुप्यजातौ णिनिस्ताच्छील्ये): "
              f"2.2.19 उपपदमतिङ्; {why}", relation=case)


def _dvigu_numerals(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """दश-सहस्र: a numeral that multiplies the numeral before it, 2.1.52 संख्यापूर्वो द्विगुः. Not a sum
    (पञ्च-पञ्चाशत् is 55) and not a repetition (एक-एक, वीप्सा)."""
    if len(c.words) == 2 and c.pcls == c.fcls == "numeral" and _default_tp(d) and c.stems[-1] in MULTIPLIERS \
            and c.stems[0] != c.stems[-1]:
        return _d(d, st.DVIGU, "द्विगु", "numeral first member before a multiplying numeral: "
                  "2.1.52 संख्यापूर्वो द्विगुः")
    return None


def _agreeing_noun(c: Ctx) -> Optional[int]:
    """A free noun (not a pronoun, adjective or participle) in the compound's case and number (and gender, when
    both have one) that is no noun of the final's own kind (सप्तर्षयः महर्षयः: apposition, not possession) and no
    measure (पञ्चपात्रम् त्रिमात्रम्: a list of quantities)."""
    m = c.words[-1].morph
    for j, other in enumerate(c.reading.words):
        om = other.morph
        if j in c.members or other.in_compound or om is None or om.kind != "subanta":
            continue
        if (om.vibhakti, om.vacana) != (m.vibhakti, m.vacana) or (om.linga and m.linga and om.linga != m.linga):
            continue
        ostem = st.stem_of(other)
        if st.word_class(other)[0] == "noun" and not ostem.endswith(c.stems[-1]) and not _measure(ostem):
            return j
    return None


def _measure(stem: str) -> bool:
    """A noun of measure or time (lexical class), also as the ā-stem a qualifier takes (शतयोजना ग्रीवा)."""
    return stem in MEASURES or st.base_stem(stem) in MEASURES or (stem.endswith("ा") and stem[:-1] in MEASURES)


def _numeral_name(c: Ctx) -> bool:
    """सप्तर्षि, पञ्चवटी: the joined compound is a corpus noun with only noun senses in the dictionary: a name
    (2.1.50 दिक्संख्ये संज्ञायाम्), whatever agrees with it."""
    from mayur import sandhi
    outs = sandhi.outcomes(c.words[0].form, c.stems[-1], samasa=True)
    joined = outs[0].text if outs else c.words[0].form + c.stems[-1]
    return st.corpus_class(joined) == "noun" and "adj" not in st.dcs_grammar(joined)


def _numeral_bahuvrihi(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """अष्ट-चक्रम् यानम्: a numeral + noun agreeing with a free noun is no aggregate (समाहार). Not एक (एकवीर
    "sole hero", 2.1.49), not a measure or a time (शतयोजनम्, त्रिकालम्), not a name (2.1.50, सप्तर्षयः)."""
    if d.samasa != st.DVIGU or len(c.words) != 2 or c.fcls != "noun" or c.stems[0] not in NUMERALS \
            or c.stems[0] == "एक" or _measure(c.stems[-1]) or c.words[-1].morph.vibhakti is None:
        return None
    j = _agreeing_noun(c)
    if j is None or _numeral_name(c):
        return None
    return _d(d, st.BAHUVRIHI, "बहुव्रीहि", f"numeral + noun agreeing with the noun {c.reading.words[j].form}: 2.2.24 "
              "अनेकमन्यपदार्थे; a द्विगु names an aggregate or a तद्धित sense (2.1.51 तद्धितार्थोत्तरपदसमाहारे च)")


def _gender_bahuvrihi(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """महा-धनः, शोण-रागाः, सुकुमाराङ्गीम्: the final is in a gender its noun does not have. A द्विगु in -ī
    (पञ्चवटी, त्रिलोकी) is a समाहार with ङीप् (4.1.21 द्विगोः), and one of a measure or an age (दशवर्षा) a द्विगु
    whose तद्धित is dropped: no gender shift."""
    if not (_default_tp(d) or d.rule in ("कर्मधारय", "प्रादि") or d.samasa == st.DVIGU):
        return None
    if d.samasa == st.DVIGU and (c.stems[-1].endswith("ी") or _measure(c.stems[-1])):
        return None
    shift = noun_gender_shift(c.words[-1])
    if not shift or not (c.fcls == "noun" or "4.1.54" in shift or "1.2.48" in shift):
        return None
    return _d(d, st.BAHUVRIHI, "बहुव्रीहि", f"gender shift ({shift}): the compound denotes another thing, "
              "2.2.24 अनेकमन्यपदार्थे")


def _participle_before(word: Word, stem: str, cls: str, final: str) -> bool:
    """The first member is a क्त participle governing the final: the lexicon derives it with क्त, it is used
    as a participle here (no KTA_NOUNS, no corpus noun: प्राण, युद्ध, सुत), and the final is an action noun
    (भावे घञ्, 3.3.18) or a part/quality noun (त्यक्त-शोक "who has given up grief")."""
    return "क्त" in st.stem_krts(stem) and _participle(word, stem, cls) \
        and ("घञ्" in st.stem_krts(final) or st.base_stem(final) in POSSESSED)


def _kta_bahuvrihi(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """त्यक्त-शोकाः मुनयः: a क्त participle + action noun, the whole agreeing with a free word (2.2.36)."""
    if len(c.words) != 2 or c.fcls != "noun" or c.agrees is None:
        return None
    if not (_default_tp(d) or (d.rule == "कर्मधारय" and c.pcls == "participle")) \
            or not _participle_before(c.words[0], c.stems[0], c.pcls, c.stems[1]):
        return None
    return _d(d, st.BAHUVRIHI, "बहुव्रीहि", f"क्त participle {c.stems[0]} + noun {c.stems[1]}, the whole agreeing "
              f"with {c.reading.words[c.agrees].form}: 2.2.24 अनेकमन्यपदार्थे, the participle first by 2.2.36 निष्ठा")


def _saha_noun_participle(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """स-सुता: स + a क्त form that is a noun in its own right (सुत "son"), 2.2.28."""
    if c.words[0].form in SAHA and len(c.words) == 2 and d.samasa == st.UNKNOWN and c.stems[-1] in st.KTA_NOUNS:
        return _d(d, st.BAHUVRIHI, "सह", f"स + {c.stems[-1]}, a क्त form used as a noun: 2.2.28 तेन सहेति तुल्ययोगे "
                  "(सह → स 6.3.82)")
    return None


def _avyayibhava(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """यथा-इष्टम्, यावत्-जीवम्: यथा/यावत् (not prefixes) before a neuter singular are adverbial (2.1.7, 2.1.8)."""
    first, fm = c.words[0].form, c.words[-1].morph
    if d.samasa != st.UNKNOWN or len(c.words) != 2 or first not in AVYAYIBHAVA_FIRST or first in PRADI \
            or fm is None or fm.vacana != st.SG or fm.linga not in (st.N, None) \
            or fm.vibhakti not in ("प्रथमा", "द्वितीया"):
        return None
    return _d(d, st.AVYAYIBHAVA, "अव्ययीभाव", f"{first} + neuter singular used adverbially: {AVYAYIBHAVA_FIRST[first]}")


def relational(stem: str) -> bool:
    """A relational noun (lexical class); माता, पिता: the nominative written as the stem of an ऋ-stem."""
    return stem in RELATIONAL or (stem.endswith("ा") and stem[:-1] + "ृ" in RELATIONAL)


def _relational_dvandva(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """माता-पित्रोः: two relational nouns in the dual name the pair, 2.2.29 चार्थे द्वन्द्वः."""
    fm = c.words[-1].morph
    if len(c.words) == 2 and fm is not None and fm.vacana == st.DU and _default_tp(d) and all(map(relational, c.stems)):
        return _d(d, st.DVANDVA, "द्वन्द्व", "two relational nouns, dual: 2.2.29 चार्थे द्वन्द्वः (2.2.34 for the order)")
    return None


def _part_final_over_dvandva(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """नर-नाग-अश्व-कायेषु: a body part after coordinated nouns for beings is theirs (षष्ठी over an inner
    द्वन्द्व). Qualities, possessions and weapons stay members of the list (बल-वीर्य-पराक्रमैः, गज-अश्व-रथाः),
    and so do body parts after body parts (हस्त-पाद-मुखानि)."""
    if d.samasa != st.DVANDVA or len(c.words) < 3 or st.base_stem(c.stems[-1]) not in SVANGA \
            or not all(st.base_stem(s) in BEINGS for s in c.stems[:-1]):
        return None
    return _d(d, st.TATPURUSHA, "षष्ठी", f"{c.stems[-1]} is a body part (lexical class) of the beings named before it "
              "(lexical class): 2.2.8 षष्ठी; they are coordinated (2.2.29 चार्थे द्वन्द्वः)", relation="षष्ठी",
              inner=st.DVANDVA)


def _part_noun_participle(c: Ctx, d: st.Decision) -> Optional[st.Decision]:
    """अध्यात्मगत-चित्तः: a part noun (lexical class) that is also a क्त form (चित्त) is the possessed noun,
    not a participle taking an agent (2.1.32) or qualified (2.1.57), when an adjective or participle qualifies
    it and the whole agrees with a free word (not राम-चरितम् "the story of Rāma")."""
    if d.rule not in ("तृतीया", "कर्मधारय") or c.fcls != "participle" or c.stems[-1] not in POSSESSED \
            or c.agrees is None or not (c.pcls == "adjective" or _participle(c.words[-2], c.stems[-2], c.pcls)):
        return None
    return _d(d, st.BAHUVRIHI, "बहुव्रीहि", f"{c.stems[-1]} is a part/quality noun (lexical class), the whole agreeing "
              f"with {c.reading.words[c.agrees].form}: the possessor is meant, 2.2.24 अनेकमन्यपदार्थे")


RULES: tuple[tuple[str, Callable[[Ctx, st.Decision], Optional[st.Decision]]], ...] = (
    ("णिनि-उपपद", _upapada_nini),
    ("संख्या-द्विगु", _dvigu_numerals),
    ("संख्या-बहुव्रीहि", _numeral_bahuvrihi),
    ("लिङ्ग-बहुव्रीहि", _gender_bahuvrihi),
    ("क्त-बहुव्रीहि", _kta_bahuvrihi),
    ("सह-क्त", _saha_noun_participle),
    ("अव्ययीभाव", _avyayibhava),
    ("सम्बन्धि-द्वन्द्व", _relational_dvandva),
    ("अङ्ग-षष्ठी", _part_final_over_dvandva),
    ("अङ्ग-क्त", _part_noun_participle),
)


def refine(reading: Reading, members: Sequence[int], d: st.Decision) -> st.Decision:
    """The decision of the first rule here that fires on the compound, else ``d`` unchanged."""
    if len(members) < 2 or reading.words[members[-1]].morph is None:
        return d
    c = _ctx(reading, members)
    for name, rule in RULES:
        if name not in DISABLED:
            new = rule(c, d)
            if new is not None:
                return new
    return d
