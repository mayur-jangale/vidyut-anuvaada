"""Predicate (विधेय) against attribute (विशेषण) and subject (कर्ता): mayur/vakya_predicate.py.

Short hand-built sentences, one or more per rule, and for each rule a sentence it must leave alone."""

from dataclasses import replace

from syntax_fixtures import avyaya, hand, nom, verb

from mayur import compounds, shabdabodha
from mayur.model import Morph
from mayur.vakya_head import passive_karma
from mayur.vakya_predicate import is_copula, passive_participle, pronoun_subject_of_copula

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


# passive_karma (vakya_predicate.joins_next_verb): the nominative a passive verb expresses as its कर्म

def test_passive_karma():
    sita = nom("सीता", "सीता", NOM, F)
    assert passive_karma(sita, _v("श्रूयते", "श्रु", prayoga="कर्मणि"))
    assert not passive_karma(sita, _v("वदति", "वद्"))  # the active ending expresses the agent
    assert not passive_karma(sita, _v("श्रूयन्ते", "श्रु", prayoga="कर्मणि", vacana=PL))
    assert not passive_karma(Morph(form="च", lemma="च", kind="avyaya"), _v("श्रूयते", "श्रु", prayoga="कर्मणि"))
    aham = nom("अहम्", "अस्मद्", NOM, None)
    assert not passive_karma(aham, _v("श्रूयते", "श्रु", prayoga="कर्मणि"))  # 1.4.107: the passive is third person
    assert passive_karma(aham, replace(_v("दृश्ये", "दृश्", prayoga="कर्मणि"), purusha="उत्तमपुरुष"))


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


# joins_next_verb: the active verb keeps the one agent named beside it

def _speech(*items):
    words = {"उवाच": ("उवाच", False, [verb("उवाच", "वच्")]),
             "गोपालस्": ("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
             "बालकस्": ("बालकस्", False, [nom("बालकस्", "बालक", NOM)]),
             "कथा": ("कथा", False, [nom("कथा", "कथा", NOM, F)]),
             "गच्छति": ("गच्छति", False, [_v("गच्छति", "गम्")]),
             "श्रूयताम्": ("श्रूयताम्", False, [_v("श्रूयताम्", "श्रु", "लोट्", "कर्मणि")]),
             "क्रियताम्": ("क्रियताम्", False, [_v("क्रियताम्", "कृ", "लोट्", "कर्मणि")]),
             "यज्ञस्": ("यज्ञस्", False, [nom("यज्ञस्", "यज्ञ", NOM)]),
             "इति": ("इति", False, [Morph(form="इति", lemma="इति", kind="avyaya")])}
    return _resolve(hand([words[k] for k in items]))


def test_speaker_after_the_verb_of_saying_stays_its_agent():
    r = _speech("उवाच", "गोपालस्", "श्रूयताम्", "इति")
    assert _r(r, "गोपालस्") == ("कर्ता", "उवाच")  # not the कर्म of श्रूयताम्: उवाच has no other agent
    r = _speech("उवाच", "गोपालस्", "श्रूयताम्", "कथा")
    assert _r(r, "गोपालस्") == ("कर्ता", "उवाच") and _r(r, "कथा") == ("कर्म", "श्रूयताम्")


def test_second_nominative_is_the_karma_of_the_passive():
    r = _speech("गच्छति", "गोपालस्", "कथा", "श्रूयताम्")
    assert _r(r, "गोपालस्") == ("कर्ता", "गच्छति")
    assert _r(r, "कथा") == ("कर्म", "श्रूयताम्")  # गोपालस् already names the one who goes


def test_agent_named_in_the_half_verse_before_frees_the_nominative():
    r = hand([("वचनम्", False, [nom("वचनम्", "वचन", ACC, N)]),
              ("श्रुत्वा", False, [Morph(form="श्रुत्वा", lemma="श्रुत्वा", kind="avyaya", krt="क्त्वा", root="श्रु")]),
              ("बालकस्", False, [nom("बालकस्", "बालक", NOM)]), ("उवाच", False, [verb("उवाच", "वच्")]),
              ("गोपालस्", False, [nom("गोपालस्", "गोपाल", NOM)]),
              ("श्रूयताम्", False, [_v("श्रूयताम्", "श्रु", "लोट्", "कर्मणि")])])
    r = _resolve(replace(r, words=[replace(w, line=int(k > 2)) for k, w in enumerate(r.words)]))
    assert _r(r, "गोपालस्") == ("कर्म", "श्रूयताम्")  # बालकस्, with no finite verb between, is the speaker


def _two_lines(first, *rest):
    """Half-verse one is ``first`` (hand-built items), half-verse two the words ``rest`` of _speech."""
    second = [(w.form, w.in_compound, w.analyses) for w in _speech(*rest).words]
    r = hand(first + second)
    return _resolve(replace(r, words=[replace(w, line=int(k >= len(first))) for k, w in enumerate(r.words)]))


def test_subject_of_an_earlier_kta_clause_is_not_the_speaker():
    gatas = replace(nom("गतस्", "गम्", NOM, krt="क्त", stem="गत"), root="गम्")
    r = _two_lines([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]), ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                    ("गतस्", False, [gatas])], "उवाच", "गोपालस्", "श्रूयताम्")
    assert _r(r, "गोपालस्") == ("कर्ता", "उवाच")  # बालकस् has its own predicate गतस्; गोपालस् is the speaker


def test_subject_of_an_earlier_nominal_clause_is_not_the_speaker():
    for pred in (replace(nom("दुःखिता", "दुःखित", NOM, F, krt="क्त", stem="दुःखित"), root="दुःख"),
                 nom("सुन्दरी", "सुन्दर", NOM, F)):
        r = _two_lines([("कन्या", False, [nom("कन्या", "कन्या", NOM, F)]), (pred.form, False, [pred])],
                       "उवाच", "गोपालस्", "क्रियताम्", "यज्ञस्")
        assert _r(r, "गोपालस्") == ("कर्ता", "उवाच"), pred.form  # "the girl (is) sad/fair. The cowherd said …"
        assert _r(r, "यज्ञस्") == ("कर्म", "क्रियताम्")


# can_be_subject: the सर्वनाम list in its pronominal sense only

def test_sama_and_para_are_not_subjects():
    for form, lemma in (("समस्", "सम"), ("परस्", "पर"), ("पूर्वस्", "पूर्व")):
        r = _resolve(hand([(form, False, [nom(form, lemma, NOM)]),
                           ("शत्रौ", False, [nom("शत्रौ", "शत्रु", "सप्तमी")]),
                           ("सुखी", False, [nom("सुखी", "सुखिन्", NOM)])]))
        assert _r(r, form)[0] != "कर्ता", form  # "equal towards the enemy": a predicate, the subject unnamed


def test_name_the_meaning_table_does_not_class_is_the_subject():
    r = _resolve(hand([("नटानाम्", False, [nom("नटानाम्", "नट", "षष्ठी", vacana=PL)]),
                       ("श्रेष्ठस्", False, [nom("श्रेष्ठस्", "श्रेष्ठ", NOM)]),
                       ("भवभूतिस्", False, [nom("भवभूतिस्", "भवभूति", NOM)])]))
    assert _r(r, "भवभूतिस्") == ("कर्ता", None)  # a rare name has no class; it names its referent like a noun
    assert _r(r, "श्रेष्ठस्") == ("विधेय", "भवभूतिस्")


def test_correlative_adverbs_make_two_nominal_clauses():
    loc = "सप्तमी"
    r = _resolve(hand([("यदा", False, [avyaya("यदा")]),
                       ("नृपस्", False, [nom("नृपस्", "नृप", NOM)]),
                       ("पुरे", False, [nom("पुरे", "पुर", loc, N)]),
                       ("तदा", False, [avyaya("तदा")]),
                       ("प्रजा", False, [nom("प्रजा", "प्रजा", NOM, F)]),
                       ("सुखे", False, [nom("सुखे", "सुख", loc, N)])]))
    assert _r(r, "नृपस्") == ("कर्ता", None)  # "when the king is in the city, then the people are at ease"
    assert _r(r, "प्रजा") == ("कर्ता", None)  # its own clause, not a predicate of नृपस्
    assert _r(r, "सुखे")[1] == "प्रजा"


# participle_predicate: a passive participle expresses the कर्म

def test_passive_present_participle():
    def ptc(form, stem, root):
        return replace(nom(form, root, NOM, krt="शानच्", stem=stem), root=root)
    assert passive_participle(ptc("हन्यमानस्", "हन्यमान", "हन्"))
    assert not passive_participle(ptc("वर्धमानस्", "वर्धमान", "वृध्"))
    assert not passive_participle(ptc("युध्यमानस्", "युध्यमान", "युध्"))  # युध्यते is also active: "fighting"


def test_passive_participle_is_not_the_predicate():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("शत्रुभिस्", False, [nom("शत्रुभिस्", "शत्रु", INS, vacana=PL)]),
                       ("हन्यमानस्", False, [replace(nom("हन्यमानस्", "हन्", NOM, krt="शानच्", stem="हन्यमान"),
                                                     root="हन्")])]))
    assert _r(r, "रामस्")[0] != "कर्ता" or _r(r, "रामस्")[1] != "हन्यमानस्"  # रामस् is the one killed


def test_pronoun_subject_of_copula_returns_a_new_list():
    words = [replace(w, role={"शिष्यास्": "कर्ता", "ये": "विशेषण"}.get(w.form), head={"शिष्यास्": 2, "ये": 0}.get(w.form))
             for w in _relative("आसन्", "अस्").words]
    before = list(words)
    out = pronoun_subject_of_copula(words, [])
    assert words == before  # the input is not changed
    assert (out[1].role, out[1].head) == ("कर्ता", 2) and (out[0].role, out[0].head) == ("विधेय", 1)
