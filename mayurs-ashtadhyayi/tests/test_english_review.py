"""Fixes from the review of the English verb, noun-phrase and clause rules, on made-up sentences: one test per
wrong output the review found, and the output the rule must still give."""

from __future__ import annotations

from mayur import english, fluent, translate
from mayur.model import Morph, Reading, Word

SG, DU, PL = "एकवचन", "द्विवचन", "बहुवचन"
NOM, ACC, INS, ABL, GEN = "प्रथमा", "द्वितीया", "तृतीया", "पञ्चमी", "षष्ठी"
M, F, N = "पुंलिङ्ग", "स्त्रीलिङ्ग", "नपुंसकलिङ्ग"


def w(form, kind, gloss, role, head, lemma=None, **m):
    return Word(form=form, line=0, start=0, end=1, role=role, head=head, gloss=gloss,
                analyses=[Morph(form=form, lemma=lemma or form, kind=kind, **m)])


def fin(gloss, root, lakara="लट्", vac=SG, purusha="प्रथमपुरुष", head=None, **kw):
    return w("क्रिया", "tinanta", gloss, "क्रिया", head, lemma=root, root=root, lakara=lakara, prayoga="कर्तरि",
             vacana=vac, purusha=purusha, **kw)


def kta(gloss, root, role="विधेय", head=None, vac=SG):
    return w("क्त", "subanta", gloss, role, head, lemma=root, root=root, krt="क्त", vibhakti=NOM, vacana=vac)


def noun(gloss, role, head, vac=SG, vib=NOM, lemma=None, linga=M, form=None, **kw):
    return w(form or lemma or gloss, "subanta", gloss, role, head, lemma=lemma or gloss, vacana=vac, vibhakti=vib,
             linga=linga, **kw)


def ind(form, gloss, head, role="अव्यय"):
    return w(form, "avyaya", gloss, role, head, lemma=form)


def say(words, anvaya=None):
    r = Reading(words=words, anvaya=anvaya if anvaya is not None else list(range(len(words))))
    lit = translate.render(r)
    return lit.translation, fluent.rewrite(lit)[0].reworded


# ---------------------------------------------------------------- verbs

def test_found_ground_bound_are_verbs_of_their_own():
    assert english.past("found") == "founded" and not english.is_participle("ground")
    assert english.past("bind") == "bound" and english.participle("go") == "gone"  # unchanged


def test_verbs_in_ly_are_not_leading_adverbs():
    assert english.past("apply ointment") == "applied ointment" and english.third_singular("reply to") == "replies to"
    assert english.past("sally forth") == "sallied forth" and english.past("quickly go") == "quickly went"


def test_negated_or_indefinite_kim_with_the_optative_is_should():
    ws = [noun("what", "कर्म", 3, vib=ACC, lemma="किम्", linga=N), ind("अपि", "also", 0), ind("न", "not", 3),
          fin("make", "कृ", "विधिलिङ्")]
    lit = say(ws)[0]
    assert "should" in lit and "could" not in lit
    ws = [noun("what", "कर्ता", 1, lemma="किम्", linga=N, form="किम्"), fin("be", "अस्", "विधिलिङ्")]
    assert "could" in say(ws)[0]  # a real question about a third person


def test_relative_word_inside_a_main_clause_leaves_should():
    ws = [noun("which", "विशेषण", 2, lemma="यद्", linga=N), noun("truth", "विशेषण", 2, lemma="सत्य", linga=N),
          noun("that", "कर्म", 3, vib=ACC, lemma="तद्", linga=N), fin("speak", "वद्", "विधिलिङ्")]
    lit = say(ws)[0]
    assert "should speak" in lit and "would" not in lit


def test_bhu_in_the_past_with_another_participle_stays_was():
    ws = [noun("chariot", "कर्ता", 2), kta("break", "भञ्ज्", head=2), fin("be", "भू", "लङ्")]
    assert "became" not in say(ws)[0]
    ws = [noun("king", "कर्ता", 2), kta("be angry", "क्रुध्", head=2), fin("be", "भू", "लङ्")]
    assert say(ws)[0] == "King became angry."  # a verb of feeling: the state one comes into


# ---------------------------------------------------------------- noun phrases

def test_demonstrative_and_a_second_object_are_two_things():
    ws = [noun("that", "कर्म", 2, vib=ACC, lemma="तद्"), noun("village", "कर्म", 2, vib=ACC, lemma="ग्राम"),
          fin("lead", "नी")]
    assert "that village" not in say(ws)[0].lower()  # 1.4.51: leads him to the village
    ws = [noun("that", "कर्ता", 2, lemma="तद्"), noun("sound", "कर्ता", 2, lemma="शब्द"), fin("arise", "उद्भू")]
    assert say(ws)[0].startswith("That sound")  # the subject keeps its determiner


def test_possessive_with_an_adjective_standing_for_a_noun():
    ws = [noun("I", "सम्बन्ध", 1, vib=GEN, lemma="अस्मद्"), noun("dear", "कर्ता", 2, vac=PL, lemma="प्रिय"),
          fin("come", "आगम्", vac=PL)]
    assert say(ws) == ("My dear [ones] come.", "My dear ones come.")


def test_repeated_noun_with_a_qualifier_is_not_x_after_x():
    ws = [noun("great", "विशेषण", 1, vib="सप्तमी", lemma="महत्", linga=N),
          noun("house", "अधिकरण", 3, vib="सप्तमी", lemma="गृह", linga=N, form="गृहे"),
          noun("house", "अधिकरण", 3, vib="सप्तमी", lemma="गृह", linga=N, form="गृहे"), fin("dwell", "वस्")]
    lit = say(ws)[0]
    assert "great house" in lit and not lit.endswith("great.")


def test_indefinite_with_a_pronoun_head_stands_alone():
    ws = [noun("which", "कर्ता", 2, lemma="यद्", linga=N), noun("someone", "विशेषण", 0, lemma="कश्चित्", linga=N),
          fin("be", "अस्")]
    lit = say(ws)[0]
    assert "something" in lit and "some " not in lit


def test_participle_with_its_own_noun_takes_no_supplied_head():
    ws = [noun("minister", "अधिकरण", 1, vac=PL, vib="सप्तमी", lemma="अमात्य"),
          w("भिन्नेषु", "subanta", "split", "अधिकरण", 3, lemma="भिद्", krt="क्त", vibhakti="सप्तमी", vacana=PL),
          noun("deed", "कर्ता", 3, lemma="कर्मन्", linga=N), fin("be", "भू", "लृट्")]
    assert "[those]" not in say(ws)[0]


def test_demonstrative_with_a_possessive_noun_is_that_x_of_his():
    ws = [noun("that", "कर्ता", 3, lemma="तद्"), noun("he", "सम्बन्ध", 2, vib=GEN, lemma="तद्"),
          noun("son", "विशेषण", 0, lemma="पुत्र"), fin("go", "गम्")]
    assert say(ws)[0] == "That son of his goes."


def test_brahman_and_atman_keep_man_in_the_plural():
    assert english.plural("brahman") == "brahmans" and english.plural("ātman") == "ātmans"
    assert english.plural("karman") == "karmans" and english.plural("pāpātman") == "pāpātmans"  # transliterations
    assert english.plural("kinsman") == "kinsmen" and english.plural("horseman") == "horsemen"  # unchanged


def test_neuter_interrogative_after_a_preposition_is_what():
    assert english.pronoun("किम्", N, SG, "सप्तमी", force_acc=True) == "what"
    assert english.pronoun("किम्", M, SG, "सप्तमी", force_acc=True) == "whom"  # a person: unchanged


# ---------------------------------------------------------------- clauses

def _ever(lakara="लट्"):
    return [noun("he", "कर्ता", 3, lemma="तद्"), ind("न", "not", 3),
            w("कदाचिद्", "avyaya", "sometimes", "अव्यय", 3, lemma="कदाचिद्"), fin("go", "गम्", lakara)]


def test_na_kadacid_with_a_plain_subject_is_never():
    assert say(_ever()) == ("He never goes.", "He never goes.")
    assert say(_ever("लङ्"))[0] == "He never went."


def test_negated_plural_indefinite_subject_is_none():
    ws = [ind("न", "not", 2), noun("someone", "कर्ता", 2, vac=PL, lemma="कश्चित्"), fin("come", "आगम्", vac=PL)]
    assert say(ws) == ("None come.", "None come.")
    ws = [ind("न", "not", 2), noun("someone", "कर्ता", 2, lemma="कश्चित्"), fin("surpass", "अतिवृत्")]
    assert say(ws)[0] == "No one surpasses."  # unchanged


def test_lexicalised_tara_stem_is_no_comparative():
    ws = [noun("Himavat", "अपादान", 1, vib=ABL, lemma="हिमवत्"), noun("northern", "विधेय", 2, lemma="उत्तर"),
          noun("country", "कर्ता", None, lemma="देश")]
    assert "than" not in say(ws)[0]
    ws = [noun("forest", "अपादान", 1, vib=ABL, lemma="वन", linga=N), noun("holier", "विधेय", 2, lemma="पुण्यतर"),
          noun("hermitage", "कर्ता", None, lemma="आश्रम")]
    assert "holier than forest" in say(ws)[0]
    from mayur.translate_polarity import is_comparative
    assert not any(map(is_comparative, ("अन्तर", "कातर", "दुस्तर", "अन्यतर"))) and is_comparative("गुरुतर")


def test_why_question_keeps_the_bare_verb_in_the_fluent_line():
    ws = [w("किम्", "avyaya", "what", "अव्यय", 2, lemma="किम्"), noun("Rāma", "कर्ता", 2, lemma="राम"), fin("go", "गम्")]
    assert say(ws) == ("Why does Rāma go?", "Why does Rāma go?")
    alone = [w("किम्", "avyaya", "what", "अव्यय", 1, lemma="किम्"), fin("go", "गम्")]
    assert say(alone) == ("Why does [he] go?", "Why does he go?")


def test_negated_indefinite_determiner_takes_no_article():
    ws = [noun("he", "कर्ता", 4, lemma="तद्"), ind("न", "not", 4), noun("someone", "विशेषण", 3, vib=ACC, lemma="कश्चित्"),
          noun("man", "कर्म", 4, vib=ACC, lemma="नर"), fin("see", "दृश्")]
    assert say(ws) == ("He does not see any man.", "He does not see any man.")


def test_place_adverb_opens_only_a_clause_with_its_own_subject():
    assert say([ind("तत्र", "there", 1), fin("go", "गम्")])[0] == "[He] goes there."
    ws = [ind("तत्र", "there", 2), noun("Rāma", "कर्ता", 2, lemma="राम"), fin("go", "गम्")]
    assert say(ws)[0] == "There Rāma goes."  # unchanged
