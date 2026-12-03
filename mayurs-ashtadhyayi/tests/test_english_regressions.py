"""Regressions found by the review of the integrated English changes, on made-up sentences: one test per wrong
output, and the output the rule must still give."""

from __future__ import annotations

from test_english_review import ABL, ACC, GEN, PL, N, fin, ind, kta, noun, say, w

from mayur import english
from mayur.translate_polarity import is_comparative
from mayur.translate_words import adverb

F = "स्त्रीलिङ्ग"
LOC = "सप्तमी"


def _ever(head):
    return w("कदाचिद्", "avyaya", "sometimes", "अव्यय", head, lemma="कदाचिद्")


# ---------------------------------------------------------------- 1. "not never" in a question with किम्

def test_kim_question_with_na_kadacid_keeps_one_negation():
    ws = [w("किम्", "avyaya", "what", "अव्यय", 4, lemma="किम्"), ind("न", "not", 4), _ever(4),
          noun("Sītā", "कर्ता", 4, lemma="सीता", linga=F), fin("laugh", "हस्")]
    lit, flu = say(ws)
    assert lit == "Does Sītā not ever laugh?" and flu == lit
    assert "not never" not in lit
    ws = [noun("he", "कर्ता", 3, lemma="तद्"), ind("न", "not", 3), _ever(3), fin("laugh", "हस्")]
    assert say(ws)[0] == "He never laughs."  # a statement: unchanged


# ---------------------------------------------------------------- 2. "would" only in a relative clause proper

def test_coordinated_injunction_with_a_verbless_relative_is_should():
    # गुरुं नमेत् यत् ज्ञानं तत् च गृह्णीयात्: the second injunction hangs on the first, with a verbless relative
    ws = [noun("teacher", "कर्म", 1, vib=ACC, lemma="गुरु"), fin("bow to", "नम्", "विधिलिङ्"),
          noun("which", "विशेषण", 3, lemma="यद्", linga=N), noun("knowledge", "विशेषण", 4, lemma="ज्ञान", linga=N),
          noun("that", "कर्म", 6, vib=ACC, lemma="तद्", linga=N), ind("च", "and", 6),
          fin("seize", "ग्रह्", "विधिलिङ्", head=1)]
    lit, flu = say(ws)
    assert "should bow" in lit and "would" not in lit and "would" not in flu


def test_quoted_injunction_with_a_verbless_relative_is_should():
    ws = [noun("which", "विशेषण", 1, lemma="यद्", linga=N), noun("good", "विशेषण", 2, lemma="हित", linga=N),
          noun("that", "कर्म", 3, vib=ACC, lemma="तद्", linga=N), fin("do", "कृ", "विधिलिङ्", head=6),
          ind("इति", "thus", 3), noun("father", "कर्ता", 6, lemma="पितृ"), fin("say", "अह्", "लिट्")]
    lit, flu = say(ws)
    assert "should do" in lit and "would" not in lit and "would" not in flu


def test_relative_clause_proper_stays_would():
    # यो नरः सत्यं वदेत् स सुखी भवति: the relative word qualifies the subject of the verb that hangs on तद्
    ws = [noun("which", "विशेषण", 1, lemma="यद्"), noun("man", "कर्ता", 3, lemma="नर"),
          noun("truth", "कर्म", 3, vib=ACC, lemma="सत्य", linga=N), fin("speak", "वद्", "विधिलिङ्", head=4),
          noun("that", "कर्ता", 6, lemma="तद्"), noun("happy", "विधेय", 6, lemma="सुखिन्"), fin("be", "भू")]
    assert "would speak" in say(ws)[0]
    # with a यद् argument of its own, and the consequence of the supposition (3.3.156)
    ws = [noun("which", "कर्ता", 2, lemma="यद्"), noun("guest", "कर्म", 2, vib=ACC, lemma="अतिथि"),
          fin("honour", "पूज्", "विधिलिङ्", head=5), noun("that", "कर्ता", 5, lemma="तद्"),
          noun("glorious", "विधेय", 5, lemma="यशस्विन्"), fin("be", "भू", "विधिलिङ्")]
    lit = say(ws)[0]
    assert "would honour" in lit and "would be" in lit and "should" not in lit


def test_main_verb_with_a_relative_word_on_one_of_its_subjects_is_should():
    # देवाः यानि च अन्यानि भूतानि रक्षेयुः: "and whatever other beings" is a verbless relative in a main clause
    ws = [noun("god", "कर्ता", 5, vac=PL, lemma="देव"), noun("which", "विशेषण", 4, vac=PL, lemma="यद्", linga=N),
          ind("च", "and", 1), noun("other", "विशेषण", 4, vac=PL, lemma="अन्य", linga=N),
          noun("being", "कर्ता", 5, vac=PL, lemma="भूत", linga=N), fin("protect", "रक्ष्", "विधिलिङ्", vac=PL)]
    lit = say(ws)[0]
    assert "should protect" in lit and "would" not in lit


# ---------------------------------------------------------------- 3. a repeated noun of time with a qualifier

def _month(form="मासि"):
    return noun("month", "अधिकरण", 3, vib=LOC, lemma="मास्", form=form)


def test_qualified_repeated_time_noun_keeps_its_preposition():
    ws = [noun("holy", "विशेषण", 1, vib=LOC, lemma="पुण्य"), _month(), _month(), fin("bathe", "स्ना")]
    lit, flu = say(ws)
    assert "holy month in month" in lit and "month month" not in lit and "month the month" not in flu


def test_plain_repeated_time_noun_is_x_after_x_without_preposition():
    ws = [_month(), _month(), noun("sacrifice", "कर्म", 3, vib=ACC, lemma="यज्ञ"), fin("perform", "यज्")]
    lit = say(ws)[0]
    assert "month after month" in lit and "in month" not in lit


# ---------------------------------------------------------------- 4. plurals in -man

def test_english_compounds_in_man_and_woman_take_men_and_women():
    for one, many in (("boatman", "boatmen"), ("washerman", "washermen"), ("stableman", "stablemen"),
                      ("infantryman", "infantrymen"), ("kinswoman", "kinswomen"), ("noblewoman", "noblewomen"),
                      ("gentlewoman", "gentlewomen"), ("fisherman", "fishermen"), ("helmsman", "helmsmen")):
        assert english.plural(one) == many


def test_transliterated_stems_in_man_take_s():
    for one in ("brahman", "ātman", "karman", "dharman", "pāpātman", "mahātman", "bhasman", "talisman", "human"):
        assert english.plural(one) == one + "s"


# ---------------------------------------------------------------- 5. adverbs

def test_adverbs_keep_final_e_except_true_and_due():
    assert [adverb(a) for a in ("unique", "opaque", "blue", "vague")] == ["uniquely", "opaquely", "bluely", "vaguely"]
    assert [adverb(a) for a in ("true", "untrue", "due")] == ["truly", "untruly", "duly"]


def test_adverbs_in_ll_only_for_full_dull_shrill():
    assert [adverb(a) for a in ("full", "dull", "shrill")] == ["fully", "dully", "shrilly"]
    assert [adverb(a) for a in ("all", "small", "well", "still")] == ["all", "small", "well", "still"]
    assert adverb("gentle") == "gently" and adverb("happy") == "happily"  # unchanged


# ---------------------------------------------------------------- 6. "that X of Y" in the fluent line

def test_fluent_keeps_that_x_of_name_when_the_noun_qualifies_the_pronoun():
    ws = [noun("that", "कर्ता", 3, lemma="तद्", linga=F), noun("Sītā", "सम्बन्ध", 2, vib=GEN, lemma="सीता", linga=F),
          noun("friend", "विशेषण", 0, lemma="सखी", linga=F), fin("laugh", "हस्")]
    assert say(ws) == ("That friend of Sītā laughs.", "That friend of Sītā laughs.")
    ws = [noun("Sītā", "सम्बन्ध", 1, vib=GEN, lemma="सीता", linga=F), noun("friend", "कर्ता", 2, lemma="सखी", linga=F),
          fin("laugh", "हस्")]
    assert say(ws)[1] == "Sītā's friend laughs."  # without a demonstrative: unchanged


# ---------------------------------------------------------------- 7. nits

def _never_of(verb, *before):
    n = len(before)
    return [*before, ind("न", "not", n + 2), _ever(n + 2), verb]


def test_never_goes_after_the_first_auxiliary():
    he = noun("he", "कर्ता", 3, lemma="तद्")
    assert say(_never_of(fin("go", "गम्", "लृट्"), he))[0] == "He will never go."
    assert say(_never_of(fin("lie", "वद्", "विधिलिङ्"), he))[0] == "He should never lie."
    it = noun("it", "कर्ता", 3, lemma="तद्", linga=N)
    assert say(_never_of(kta("do", "कृ", role="क्रिया"), it))[0] == "It was never done."
    assert say(_never_of(fin("go", "गम्"), he))[0] == "He never goes."  # one word: before the verb


def test_seated_with_past_bhu_is_was_not_became():
    ws = [noun("sage", "कर्ता", 2, lemma="मुनि"), kta("sit", "सद्", head=2), fin("be", "भू", "लङ्")]
    lit = say(ws)[0]
    assert "became" not in lit and lit.startswith("Sage was")


def test_inner_is_not_a_comparative():
    assert not is_comparative("आभ्यन्तर") and is_comparative("गुरुतर")
    ws = [noun("village", "अपादान", 1, vib=ABL, lemma="ग्राम"), noun("inner", "विधेय", 2, lemma="आभ्यन्तर"),
          noun("courtyard", "कर्ता", None, lemma="अङ्गण")]
    assert "than" not in say(ws)[0]

