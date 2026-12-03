"""Verb forms, tense, voice and mood in the English layer, on made-up sentences (one test per rule, and the
forms a rule must leave alone)."""

from __future__ import annotations

from mayur import english, fluent, translate
from mayur.model import Morph, Reading, Word

SG, DU, PL = "एकवचन", "द्विवचन", "बहुवचन"
NOM, ACC, INS = "प्रथमा", "द्वितीया", "तृतीया"


def w(form, kind, gloss, role, head, lemma=None, **m):
    return Word(form=form, line=0, start=0, end=1, role=role, head=head, gloss=gloss,
                analyses=[Morph(form=form, lemma=lemma or form, kind=kind, **m)])


def fin(gloss, root, lakara="लट्", prayoga="कर्तरि", vac=SG, purusha="प्रथमपुरुष", head=None, **kw):
    return w("क्रिया", "tinanta", gloss, "क्रिया", head, lemma=root, root=root, lakara=lakara, prayoga=prayoga,
             vacana=vac, purusha=purusha, **kw)


def kta(gloss, root, vac=SG, role="क्रिया", head=None, stem="", **kw):
    return w("क्त", "subanta", gloss, role, head, lemma=root, root=root, krt="क्त", vibhakti=NOM, vacana=vac,
             stem=stem, **kw)


def noun(gloss, role, head, vac=SG, vib=NOM, lemma=None, **kw):
    return w(lemma or gloss, "subanta", gloss, role, head, lemma=lemma, vacana=vac, vibhakti=vib, **kw)


def say(words, anvaya=None):
    r = Reading(words=words, anvaya=anvaya if anvaya is not None else list(range(len(words))))
    lit = translate.render(r)
    return lit.translation, fluent.rewrite(lit)[0].reworded


# ---------------------------------------------------------------- english.py: the verb tables

def test_irregular_verbs_from_the_gloss_audit():
    assert english.past("blow") == "blew" and english.participle("blow") == "blown"
    assert english.past("leap") == "leapt" and english.past("hurt") == "hurt" and english.past("cling") == "clung"
    assert english.participle("withdraw") == "withdrawn" and english.past("strive") == "strove"
    assert english.past("kill") == "killed" and english.participle("go") == "gone"  # unchanged


def test_stressed_final_syllable_doubles_and_eed_verbs_take_ed():
    assert english.present_participle("beget") == "begetting" and english.present_participle("begin") == "beginning"
    assert english.participle("proceed") == "proceeded" and english.past("succeed") == "succeeded"
    assert english.past("open") == "opened" and english.past("visit") == "visited"  # not doubled
    assert english.participle("bewildered") == "bewildered" and english.past("comforted") == "comforted"


def test_the_verb_of_a_phrase_is_its_first_word():
    assert english.past("be angry") == "was angry" and english.third_singular("be able") == "is able"
    assert english.past("make known") == "made known" and english.third_singular("have fever") == "has fever"
    assert english.present_participle("laugh aloud") == "laughing aloud"
    assert english.participle("have carried off") == "had carried off"
    assert english.past("come to") == "came to" and english.plural("son of king") == "sons of king"  # unchanged


def test_a_participle_gloss_is_not_inflected_again():
    assert english.participle("done") == "done" and english.participle("born") == "born"
    assert english.past("born") == "born"


def test_be_and_become_glosses_name_a_state():
    assert english.participle("be angry") == "angry" and english.participle("become famous") == "famous"
    assert english.participle("be born") == "born"
    assert english.perfect("be angry") == "having been angry" and english.perfect("become famous") == "having become famous"
    assert english.perfect("go") == "having gone" and english.perfect("go", bare=True) == "gone"


def test_krt_forms_of_state_verbs_absolutives_and_infinitives():
    assert english.krt_form("क्त", "blaze") == "blazing" and english.krt_form("क्त", "fear") == "afraid"
    assert english.krt_form("क्त", "kill") == "killed"  # a transitive verb keeps its participle
    assert english.krt_form("क्त्वा", "give") == "having given" and english.krt_form("तुमुन्", "crush") == "to crush"
    assert english.krt_form("तव्य", "be able") == "to be able"


# ---------------------------------------------------------------- voice

def test_past_participle_of_an_intransitive_root_is_active():
    lit, _ = say([noun("son", "कर्ता", 1, vac=PL), kta("arise", "पद्", vac=PL, prefixes=("उद्",))])
    assert lit == "Sons arose."
    lit, _ = say([noun("bird", "कर्ता", 1), kta("fall", "पत्")])
    assert lit == "Bird fell."


def test_past_participle_with_an_agent_stays_passive():
    lit, _ = say([noun("Rāvaṇa", "कर्म", 2), noun("Rāma", "कर्ता", 2, vib=INS), kta("kill", "हन्")])
    assert lit == "Rāvaṇa was killed by Rāma."


def test_participle_gloss_of_a_birth_is_a_state():
    lit, _ = say([noun("girl", "कर्ता", 1), kta("born", "जन्")])
    assert lit == "Girl was born."
    lit, _ = say([noun("son", "कर्ता", 1, vac=DU), kta("be born", "जन्", vac=DU)])
    assert lit == "Two sons were born."


def test_passive_form_with_a_nominative_doer_is_active():
    lit, _ = say([noun("son", "कर्ता", 1, vac=PL), fin("arise", "पद्", "लङ्", "कर्मणि", vac=PL)])
    assert lit == "Sons arose."
    ws = [noun("book", "कर्म", 2), noun("he", "कर्ता", 2, vib=INS, lemma="तद्", linga="पुंलिङ्ग"),
          fin("read", "पठ्", prayoga="कर्मणि")]
    assert say(ws)[0] == "Book is read by him."  # a real passive stays passive


# ---------------------------------------------------------------- "be X" glosses and the copula

def test_be_x_gloss_as_a_finite_verb():
    assert say([noun("king", "कर्ता", 1), fin("be angry", "क्रुध्")])[0] == "King is angry."
    assert say([noun("king", "कर्ता", 1, vac=PL), fin("be angry", "क्रुध्", "लङ्", vac=PL)])[0] == "Kings were angry."
    assert say([noun("king", "कर्ता", 1), fin("be angry", "क्रुध्", "लृट्")])[0] == "King will be angry."


def test_be_x_gloss_with_negation():
    ws = [noun("king", "कर्ता", 2), w("न", "avyaya", "not", "अव्यय", 2), fin("be angry", "क्रुध्")]
    assert say(ws)[0] == "King is not angry."


def test_bhu_in_the_past_with_an_adjective_predicate_is_become():
    ws = [noun("king", "कर्ता", 2), kta("be angry", "क्रुध्", role="विधेय", head=2), fin("be", "भू", "लङ्")]
    assert say(ws)[0] == "King became angry."


def test_bhu_with_a_noun_predicate_or_in_the_present_stays_be():
    ws = [noun("he", "कर्ता", 2, lemma="तद्", linga="पुंलिङ्ग"), noun("king", "विधेय", 2), fin("be", "भू", "लङ्")]
    assert "became" not in say(ws)[0]
    ws = [noun("king", "कर्ता", 2), kta("be angry", "क्रुध्", role="विधेय", head=2), fin("be", "भू")]
    assert "became" not in say(ws)[0] and "becomes" not in say(ws)[0]


# ---------------------------------------------------------------- mood

def test_optative_of_a_relative_clause_and_its_consequence_is_would():
    ws = [noun("which", "कर्ता", 2, lemma="यद्"), noun("wealth", "कर्म", 2, vib=ACC),
          fin("give", "दा", "विधिलिङ्", head=3), noun("that", "कर्ता", 5, lemma="तद्", linga="पुंलिङ्ग"),
          noun("happy", "विधेय", 5), fin("be", "भू", "विधिलिङ्")]
    lit, _ = say(ws)
    assert "would give" in lit and "would be happy" in lit and "should" not in lit


def test_optative_of_a_condition_keeps_should_and_its_consequence_is_would():
    ws = [w("यदि", "avyaya", "if", "अव्यय", 2), noun("he", "कर्ता", 2, lemma="तद्", linga="पुंलिङ्ग"),
          fin("come", "गम्", "विधिलिङ्", head=4), noun("I", "कर्ता", 4, lemma="अस्मद्"),
          fin("go", "गम्", "विधिलिङ्", purusha="उत्तमपुरुष")]
    lit, _ = say(ws)
    assert "should come" in lit and "would go" in lit


def test_optative_alone_is_should():
    lit, _ = say([noun("man", "कर्ता", 2), noun("truth", "कर्म", 2, vib=ACC), fin("speak", "वद्", "विधिलिङ्")])
    assert lit == "Man should speak truth."


def test_optative_question_about_a_third_person_is_could():
    ws = [noun("what", "कर्ता", 1, lemma="किम्"), fin("be", "अस्", "विधिलिङ्")]
    assert say(ws)[0] == "What could be?"


def test_question_with_a_future_or_optative_takes_its_modal():
    he = noun("he", "कर्ता", 2, lemma="तद्", linga="पुंलिङ्ग")
    what = noun("what", "कर्म", 2, vib=ACC, lemma="किम्")
    assert say([what, he, fin("make", "कृ", "विधिलिङ्")])[0] == "What could he do?"
    assert say([what, noun("I", "कर्ता", 2, lemma="अस्मद्"),
                fin("say", "वद्", "लृट्", purusha="उत्तमपुरुष")])[0] == "What will I say?"
    assert say([what, he, fin("make", "कृ", "लङ्")])[0] == "What did he do?"  # unchanged


# ---------------------------------------------------------------- participles that are words

def test_a_participle_glossed_by_its_own_noun_is_not_inflected():
    ws = [noun("he", "कर्ता", 2, lemma="तद्", linga="पुंलिङ्ग"),
          w("वित्तम्", "subanta", "wealth", "कर्म", 2, lemma="विद्", root="विद्", krt="क्त", stem="वित्त",
            vibhakti=ACC, vacana=SG),
          fin("give", "दा", "लिट्")]
    lit, _ = say(ws)
    assert "wealth" in lit and "wealthed" not in lit


def test_an_absolutive_as_the_head_of_a_clause():
    lit, _ = say([noun("cow", "कर्म", 1, vib=ACC), w("दत्त्वा", "avyaya", "give", "क्रिया", None, lemma="दा",
                                                  root="दा", krt="क्त्वा")])
    assert lit == "Having given cow."
