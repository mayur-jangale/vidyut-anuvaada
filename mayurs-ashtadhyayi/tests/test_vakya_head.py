"""Head of an agreeing nominal group (mayur.vakya_head): one test per rule, and the cases each rule must
leave alone. Hand-built readings of short sentences; the usage class reads the corpus tables."""

from dataclasses import replace

from syntax_fixtures import avyaya, hand, nom, stem, verb

from mayur import compounds, shabdabodha
from mayur.model import Word
from mayur.vakya_head import following, substantive

NOM, ACC, LOC = "प्रथमा", "द्वितीया", "सप्तमी"
M, F, N, PL = "पुंलिङ्ग", "स्त्रीलिङ्ग", "नपुंसकलिङ्ग", "बहुवचन"


def _resolve(r):
    return shabdabodha.resolve(compounds.annotate(r))


def _r(r, form):
    w = next(w for w in r.words if w.form == form)
    return w.role, (r.words[w.head].form if w.head is not None else None)


def _v(form, root, vacana="एकवचन", prayoga="कर्तरि"):
    return replace(verb(form, root, "लट्", prayoga), vacana=vacana)


def _lines(r, *cuts):
    """Half-verse number of each word: a new half-verse begins at each index in ``cuts``."""
    return replace(r, words=[replace(w, line=sum(k >= c for c in cuts)) for k, w in enumerate(r.words)])


# a passive verb's कर्म is in the nominative (3.4.69, 2.3.46)

def test_nominative_before_a_passive_verb_is_its_karma():
    r = _resolve(hand([("देवदत्तस्", False, [nom("देवदत्तस्", "देवदत्त", NOM)]),
                       ("आह", False, [_v("आह", "आह्")]),
                       ("ग्रन्थस्", False, [nom("ग्रन्थस्", "ग्रन्थ", NOM)]),
                       ("पठ्यताम्", False, [_v("पठ्यताम्", "पठ्", prayoga="कर्मणि")])]))
    assert _r(r, "ग्रन्थस्") == ("कर्म", "पठ्यताम्")  # not a second agent of आह
    assert _r(r, "देवदत्तस्") == ("कर्ता", "आह")


def test_nominative_not_agreeing_with_the_passive_verb_stays_with_the_verb_before():
    r = _resolve(hand([("आह", False, [_v("आह", "आह्")]),
                       ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("ग्रन्थास्", False, [nom("ग्रन्थास्", "ग्रन्थ", NOM, vacana=PL)]),
                       ("पठ्यन्ताम्", False, [_v("पठ्यन्ताम्", "पठ्", PL, "कर्मणि")])]))
    assert _r(r, "रामस्") == ("कर्ता", "आह")  # वक्ष्यामि अहम्: the subject after its verb
    assert _r(r, "ग्रन्थास्") == ("कर्म", "पठ्यन्ताम्")


# the class a form has in use, read from the corpus

def test_krt_form_used_as_a_noun_heads_its_group():
    r = _resolve(hand([("अन्यानि", False, [nom("अन्यानि", "अन्य", ACC, N, PL)]),
                       ("भूतानि", False, [nom("भूतानि", "भू", ACC, N, PL, krt="क्त")]),
                       ("पश्यति", False, [_v("पश्यति", "दृश्")])]))
    assert _r(r, "भूतानि") == ("कर्म", "पश्यति")  # "beings", not "having become"
    assert _r(r, "अन्यानि") == ("विशेषण", "भूतानि")


def test_usage_class_of_forms():
    def word(form, lemma, krt=None):
        return Word(form=form, line=0, start=0, end=1, analyses=[nom(form, lemma, NOM, krt=krt)])
    assert substantive(word("भूतानि", "भू", "क्त")) == "noun"
    assert substantive(word("गतस्", "गम्", "क्त")) is None  # used as a participle: the lemma's class stands
    assert substantive(word("सस्", "तद्")) is None  # the closed class keeps its own rules


# a compound is one word: the demonstrative before it points at its final member

def test_demonstrative_points_at_the_compound_after_it():
    r = _resolve(hand([("विश्वस्तस्", False, [replace(nom("विश्वस्तस्", "विश्वस्", NOM, krt="क्त"), root="श्वस्")]),
                       ("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("महा", True, [stem("महा")]),
                       ("कपिस्", False, [nom("कपिस्", "कपि", NOM)])]))
    assert _r(r, "सस्") == ("विशेषण", "कपिस्")  # not the subject of the nominal clause: it points at कपिस्
    assert following(r.words, 1) == 3 and following(r.words, 3) is None
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("महा", True, [stem("महा")]),
                       ("कपिस्", False, [nom("कपिस्", "कपि", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "सस्") == ("विशेषण", "कपिस्") and _r(r, "कपिस्") == ("कर्ता", "गच्छति")


def test_demonstrative_before_a_compound_in_another_case_is_its_own_phrase():
    r = _resolve(hand([("तम्", False, [nom("तम्", "तद्", ACC)]),
                       ("महा", True, [stem("महा")]),
                       ("कपिस्", False, [nom("कपिस्", "कपि", NOM)]),
                       ("पश्यति", False, [_v("पश्यति", "दृश्")])]))
    assert _r(r, "तम्") == ("कर्म", "पश्यति") and _r(r, "कपिस्") == ("कर्ता", "पश्यति")


# नाम marks the name

def test_the_word_before_nama_heads_its_group():
    r = _resolve(hand([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
                       ("नाम", False, [avyaya("नाम")]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "गोपालस्") == ("कर्ता", "गच्छति")
    r = _resolve(hand([("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
                       ("नाम", False, [avyaya("नाम")]),
                       ("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "गोपालस्") == ("कर्ता", "गच्छति") and _r(r, "बालकस्") == ("विशेषण", "गोपालस्")


def test_without_nama_the_noun_nearest_the_verb_heads():
    r = _resolve(hand([("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
                       ("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "बालकस्") == ("कर्ता", "गच्छति")


# तद् resuming the one spoken of

def _resumed(order):
    items = {"सस्": ("सस्", False, [nom("सस्", "तद्", NOM)]),
             "च": ("च", False, [avyaya("च")]),
             "वनम्": ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
             "गत्वा": ("गत्वा", False, [avyaya("गत्वा", krt="क्त्वा")]),
             "वानर": ("वानर", True, [stem("वानर")]),
             "ऋषभस्": ("ऋषभस्", False, [nom("ऋषभस्", "ऋषभ", NOM)]),
             "आगच्छत्": ("आगच्छत्", False, [_v("आगच्छत्", "गम्")])}
    return _resolve(hand([items[k] for k in order]))


def test_tad_apart_from_its_epithets_is_the_head():
    r = _resumed(["सस्", "च", "वनम्", "गत्वा", "वानर", "ऋषभस्", "आगच्छत्"])
    assert _r(r, "सस्") == ("कर्ता", "आगच्छत्")
    assert _r(r, "ऋषभस्") == ("विशेषण", "सस्")


def test_tad_next_to_its_noun_or_after_it_is_the_determiner():
    r = _resumed(["वनम्", "गत्वा", "सस्", "वानर", "ऋषभस्", "आगच्छत्"])
    assert _r(r, "सस्") == ("विशेषण", "ऋषभस्")
    r = _resumed(["वानर", "ऋषभस्", "वनम्", "गत्वा", "सस्", "आगच्छत्"])
    assert _r(r, "सस्") == ("विशेषण", "ऋषभस्")


# the proper name heads its apposition with a noun of a kind

def test_proper_name_heads_a_common_noun():
    r = _resolve(hand([("पुरीम्", False, [nom("पुरीम्", "पुरी", ACC, F)]),
                       ("लङ्काम्", False, [nom("लङ्काम्", "लङ्का", ACC, F)]),
                       ("पश्यति", False, [_v("पश्यति", "दृश्")])]))
    assert _r(r, "लङ्काम्") == ("कर्म", "पश्यति") and _r(r, "पुरीम्") == ("विशेषण", "लङ्काम्")
    r = _resolve(hand([("लङ्काम्", False, [nom("लङ्काम्", "लङ्का", ACC, F)]),
                       ("पुरीम्", False, [nom("पुरीम्", "पुरी", ACC, F)]),
                       ("पश्यति", False, [_v("पश्यति", "दृश्")])]))
    assert _r(r, "लङ्काम्") == ("कर्म", "पश्यति")


def test_name_does_not_choose_the_subject_of_a_nominal_clause():
    r = _resolve(hand([("देवस्", False, [nom("देवस्", "देव", NOM)]),
                       ("विष्णुस्", False, [nom("विष्णुस्", "विष्णु", NOM)])]))
    assert _r(r, "देवस्") == ("कर्ता", None)  # what is named first is spoken of


# a demonstrative right after a locative noun stays with it

def test_demonstrative_after_a_locative_noun_stays_with_it():
    r = _resolve(hand([("लोके", False, [nom("लोके", "लोक", LOC)]),
                       ("अस्मिन्", False, [nom("अस्मिन्", "इदम्", LOC)]),
                       ("स्वे", False, [nom("स्वे", "स्व", LOC)]),
                       ("धर्मे", False, [nom("धर्मे", "धर्म", LOC)]),
                       ("तिष्ठति", False, [_v("तिष्ठति", "स्था")])]))
    assert _r(r, "अस्मिन्") == ("विशेषण", "लोके") and _r(r, "स्वे") == ("विशेषण", "धर्मे")


def test_demonstrative_before_a_locative_noun_goes_with_that_noun():
    r = _resolve(hand([("लोके", False, [nom("लोके", "लोक", LOC)]),
                       ("स्वे", False, [nom("स्वे", "स्व", LOC)]),
                       ("अस्मिन्", False, [nom("अस्मिन्", "इदम्", LOC)]),
                       ("धर्मे", False, [nom("धर्मे", "धर्म", LOC)]),
                       ("तिष्ठति", False, [_v("तिष्ठति", "स्था")])]))
    assert _r(r, "अस्मिन्") == ("विशेषण", "धर्मे")


# what the rules must leave alone (review of the head rules)

def test_demonstrative_before_a_bahuvrihi_is_the_head():
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("महा", True, [stem("महा")]),
                       ("बाहुस्", False, [nom("बाहुस्", "बाहु", NOM)]),
                       ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert any("बहुव्रीहि" in c.samasa for c in r.compounds)
    assert _r(r, "सस्") == ("कर्ता", "गच्छति")  # 2.2.24: the बहुव्रीहि "great-armed" qualifies सस्
    assert _r(r, "बाहुस्") == ("विशेषण", "सस्")


def test_nama_after_an_interrogative_is_not_a_name():
    r = _resolve(hand([("कस्", False, [nom("कस्", "किम्", NOM)]),
                       ("नाम", False, [avyaya("नाम")]),
                       ("राजा", False, [nom("राजा", "राजन्", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "राजा") == ("कर्ता", "गच्छति")  # "which king, pray, goes?"
    assert _r(r, "कस्") == ("विशेषण", "राजा")


def test_tad_does_not_head_a_noun_named_in_the_verbless_half_verse_before():
    r = _resolve(_lines(hand([("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
                              ("वीरस्", False, [nom("वीरस्", "वीर", NOM)]),
                              ("सस्", False, [nom("सस्", "तद्", NOM)]), ("च", False, [avyaya("च")]),
                              ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                              ("गत्वा", False, [avyaya("गत्वा", krt="क्त्वा")]),
                              ("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                              ("आगच्छत्", False, [_v("आगच्छत्", "गम्")])]), 2))
    assert _r(r, "सस्")[0] == "विशेषण"  # the one named in the half-verse before is spoken of


def test_plural_of_a_name_names_a_kind():
    r = _resolve(hand([("हरयस्", False, [nom("हरयस्", "हरि", NOM, vacana=PL)]),
                       ("वानरास्", False, [nom("वानरास्", "वानर", NOM, vacana=PL)]),
                       ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                       ("गच्छन्ति", False, [_v("गच्छन्ति", "गम्", PL)])]))
    assert _r(r, "वानरास्") == ("कर्ता", "गच्छन्ति")  # हरयस् "monkeys", not the name Hari
    assert _r(r, "हरयस्") == ("विशेषण", "वानरास्")


def test_krt_adjective_ranks_below_the_demonstrative():
    r = _resolve(hand([("जानामि", False, [replace(_v("जानामि", "ज्ञा"), purusha="उत्तमपुरुष")]),
                       ("शक्यम्", False, [replace(nom("शक्यम्", "शक्य", NOM, N, krt="यत्"), root="शक्")]),
                       ("तत्", False, [nom("तत्", "तद्", NOM, N)])]))
    assert _r(r, "तत्")[0] != "विशेषण"  # शक्य, used as an adjective, says something of what तत् points at
    assert _r(r, "शक्यम्")[0] != "कर्ता"
