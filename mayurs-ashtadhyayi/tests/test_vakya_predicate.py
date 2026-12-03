"""Predicate (विधेय) against attribute (विशेषण) and subject (कर्ता): mayur/vakya_predicate.py.

Short hand-built sentences, one or more per rule, and for each rule a sentence it must leave alone."""

from dataclasses import replace

from syntax_fixtures import hand, nom, verb

from mayur import compounds, shabdabodha
from mayur.model import Morph
from mayur.vakya_predicate import expressed_by, is_copula

NOM, ACC, INS, DAT = "प्रथमा", "द्वितीया", "तृतीया", "चतुर्थी"
F, N, PL = "स्त्रीलिङ्ग", "नपुंसकलिङ्ग", "बहुवचन"


def _resolve(r):
    return shabdabodha.resolve(compounds.annotate(r))


def _r(r, form):
    w = next(w for w in r.words if w.form == form)
    return w.role, (r.words[w.head].form if w.head is not None else None)


def _krt(form, lemma, krt, root, case=NOM, linga="पुंलिङ्ग", vacana="एकवचन"):
    return replace(nom(form, lemma, case, linga, vacana, krt=krt), root=root)


def _v(form, root, lakara="लट्", prayoga="कर्तरि", vacana="एकवचन", prefixes=()):
    return replace(verb(form, root, lakara, prayoga), vacana=vacana, prefixes=prefixes)


# participle_predicate: a present participle carries the action of a clause with no finite verb

def test_present_participle_is_the_predicate_of_a_verbless_clause():
    r = _resolve(hand([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("जलम्", False, [nom("जलम्", "जल", ACC, N)]),
                       ("पिबन्", False, [_krt("पिबन्", "पा", "शतृ", "पा")])]))
    assert _r(r, "पिबन्") == ("क्रिया", None)
    assert _r(r, "बालकस्") == ("कर्ता", "पिबन्")  # 3.4.67 कर्तरि कृत्
    assert _r(r, "जलम्") == ("कर्म", "पिबन्")


def test_participle_beside_a_finite_verb_stays_a_qualifier():
    r = _resolve(hand([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("जलम्", False, [nom("जलम्", "जल", ACC, N)]),
                       ("पिबन्", False, [_krt("पिबन्", "पा", "शतृ", "पा")]),
                       ("हसति", False, [_v("हसति", "हस्")])]))
    assert _r(r, "हसति") == ("क्रिया", None)
    assert _r(r, "पिबन्")[0] != "क्रिया"


def test_two_participles_choose_neither():
    r = _resolve(hand([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
                       ("पिबन्", False, [_krt("पिबन्", "पा", "शतृ", "पा")]),
                       ("हसन्", False, [_krt("हसन्", "हस्", "शतृ", "हस्")])]))
    assert not any(w.role == "क्रिया" for w in r.words)


# is_copula: अस् / भू without an upasarga

def test_copula_is_the_bare_root_only():
    assert is_copula(_v("भवति", "भू")) and is_copula(_v("अस्ति", "अस्"))
    assert not is_copula(_v("संभवति", "भू", prefixes=("सम्",)))
    assert not is_copula(_v("गच्छति", "गम्")) and not is_copula(None)


def test_prefixed_bhu_has_an_agent_and_a_qualifier():
    r = _resolve(hand([("पुत्रस्", False, [nom("पुत्रस्", "पुत्र", NOM)]),
                       ("सुन्दरस्", False, [nom("सुन्दरस्", "सुन्दर", NOM)]),
                       ("समभवत्", False, [_v("समभवत्", "भू", "लङ्", prefixes=("सम्",))])]))
    assert _r(r, "पुत्रस्") == ("कर्ता", "समभवत्")
    assert _r(r, "सुन्दरस्") == ("विशेषण", "पुत्रस्")  # "a handsome son was born"


def test_bare_bhu_keeps_its_predicate():
    r = _resolve(hand([("पुत्रस्", False, [nom("पुत्रस्", "पुत्र", NOM)]),
                       ("सुन्दरस्", False, [nom("सुन्दरस्", "सुन्दर", NOM)]),
                       ("अभवत्", False, [_v("अभवत्", "भू", "लङ्")])]))
    assert _r(r, "पुत्रस्") == ("कर्ता", "अभवत्")
    assert _r(r, "सुन्दरस्") == ("विधेय", "पुत्रस्")  # "the son became handsome"


# pronoun_subject_of_copula: with the copula the pronoun is the subject, the noun its predicate

def _relative(verb_form, root):
    return hand([("शिष्यास्", False, [nom("शिष्यास्", "शिष्य", NOM, vacana=PL)]),
                 ("ये", False, [nom("ये", "यद्", NOM, vacana=PL)]),
                 (verb_form, False, [_v(verb_form, root, "लङ्", vacana=PL)]),
                 ("तान्", False, [nom("तान्", "तद्", ACC, vacana=PL)]),
                 ("गुरुस्", False, [nom("गुरुस्", "गुरु", NOM)]),
                 ("अपश्यत्", False, [_v("अपश्यत्", "दृश्", "लङ्")])])


def test_relative_pronoun_is_the_subject_of_the_copula():
    r = _resolve(_relative("आसन्", "अस्"))  # "the teacher saw those who were pupils"
    assert _r(r, "ये") == ("कर्ता", "आसन्")
    assert _r(r, "शिष्यास्") == ("विधेय", "ये")


def test_relative_pronoun_with_another_verb_is_left_alone():
    r = _resolve(_relative("पठन्ति", "पठ्"))  # "the teacher saw the pupils who read"
    assert _r(r, "शिष्यास्") == ("कर्ता", "पठन्ति")
    assert _r(r, "ये")[0] != "कर्ता"


# can_be_subject (vakya_nominal): a सर्वनाम can name the subject of a nominal clause

def test_pronoun_class_word_is_the_subject_of_a_kta():
    r = _resolve(hand([("सर्वम्", False, [nom("सर्वम्", "सर्व", NOM, N)]),
                       ("रामाय", False, [nom("रामाय", "राम", DAT)]),
                       ("निवेदितम्", False, [_krt("निवेदितम्", "निवेदि", "क्त", "विदि", linga=N)])]))
    assert _r(r, "निवेदितम्") == ("क्रिया", None)
    assert _r(r, "सर्वम्") == ("कर्म", "निवेदितम्")  # 3.4.70: the क्त expresses the कर्म
    assert _r(r, "रामाय") == ("सम्प्रदान", "निवेदितम्")


def test_noun_is_preferred_to_the_pronoun():
    r = _resolve(hand([("सर्वम्", False, [nom("सर्वम्", "सर्व", NOM, N)]),
                       ("वचनम्", False, [nom("वचनम्", "वचन", NOM, N)]),
                       ("रामाय", False, [nom("रामाय", "राम", DAT)]),
                       ("निवेदितम्", False, [_krt("निवेदितम्", "निवेदि", "क्त", "विदि", linga=N)])]))
    assert _r(r, "वचनम्") == ("कर्म", "निवेदितम्")
    assert _r(r, "सर्वम्") == ("विशेषण", "वचनम्")


# expressed_by (vakya._segment): a nominative before a passive verb belongs to that verb

def test_expressed_by():
    sita = nom("सीता", "सीता", NOM, F)
    assert expressed_by(sita, _v("वदति", "वद्"))
    assert expressed_by(sita, _v("श्रूयते", "श्रु", prayoga="कर्मणि"))
    assert not expressed_by(sita, _v("श्रूयन्ते", "श्रु", prayoga="कर्मणि", vacana=PL))
    assert not expressed_by(Morph(form="च", lemma="च", kind="avyaya"), _v("वदति", "वद्"))
    aham = nom("अहम्", "अस्मद्", NOM, None)
    assert not expressed_by(aham, _v("श्रूयते", "श्रु", prayoga="कर्मणि"))  # 1.4.107: the passive is third person
    assert expressed_by(aham, replace(_v("दृश्ये", "दृश्", prayoga="कर्मणि"), purusha="उत्तमपुरुष"))


def test_nominative_before_a_passive_verb_is_its_karma():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("स्वपिति", False, [_v("स्वपिति", "स्वप्")]),
                       ("कथा", False, [nom("कथा", "कथा", NOM, F)]),
                       ("श्रूयते", False, [_v("श्रूयते", "श्रु", prayoga="कर्मणि")])]))
    assert _r(r, "रामस्") == ("कर्ता", "स्वपिति")
    assert _r(r, "कथा") == ("कर्म", "श्रूयते")  # 3.4.69, 2.3.46


def test_subject_after_its_verb_before_an_active_verb_is_unchanged():
    r = _resolve(hand([("वक्ष्यामि", False, [replace(_v("वक्ष्यामि", "वच्", "लृट्"), purusha="उत्तमपुरुष")]),
                       ("अहम्", False, [nom("अहम्", "अस्मद्", NOM, None)]),
                       ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("पठति", False, [_v("पठति", "पठ्")])]))
    assert _r(r, "अहम्") == ("कर्ता", "वक्ष्यामि")  # वक्ष्यामि अहम्: the subject after its verb
    assert _r(r, "रामस्") == ("कर्ता", "पठति")


def test_first_person_after_its_verb_before_a_passive_verb_is_unchanged():
    r = _resolve(hand([("वक्ष्यामि", False, [replace(_v("वक्ष्यामि", "वच्", "लृट्"), purusha="उत्तमपुरुष")]),
                       ("अहम्", False, [nom("अहम्", "अस्मद्", NOM, None)]),
                       ("कथा", False, [nom("कथा", "कथा", NOM, F)]),
                       ("श्रूयते", False, [_v("श्रूयते", "श्रु", prayoga="कर्मणि")])]))
    assert _r(r, "अहम्") == ("कर्ता", "वक्ष्यामि")  # person decides: श्रूयते cannot express अहम्
    assert _r(r, "कथा") == ("कर्म", "श्रूयते")
