"""Noun phrases of the literal line (translate_det): number, determiners, pronoun forms, words standing for a
noun. Made-up sentences with hand-given roles; each rule has a case it must change and one it must leave."""

from mayur import english, fluent, translate
from mayur.model import Compound, Morph, Reading, Word

M, F, N = "पुंलिङ्ग", "स्त्रीलिङ्ग", "नपुंसकलिङ्ग"
SG, DU, PL = "एकवचन", "द्विवचन", "बहुवचन"


def W(form, lemma, kind, role="", head=None, gloss="", comp=None, inc=False, **kw):
    return Word(form, 0, 0, 0, role=role, head=head, gloss=gloss, gloss_source="own", compound=comp,
                in_compound=inc, analyses=[Morph(form, lemma, kind, **kw)])


def n(form, lemma, role, head, gloss, vib="प्रथमा", vac=SG, linga=M, **kw):
    return W(form, lemma, "subanta", role, head, gloss, linga=linga, vibhakti=vib, vacana=vac, **kw)


def member(form, lemma, head, gloss, comp):
    return W(form, lemma, "stem", "समासपूर्वपद", head, gloss, comp=comp, inc=True, stem=lemma)


def ind(form, head, gloss):
    return W(form, form, "avyaya", "अव्यय", head, gloss)


def v(form, lemma, gloss, p="प्रथमपुरुष", vac=SG, lak="लट्"):
    return W(form, lemma, "tinanta", "क्रिया", None, gloss, purusha=p, vacana=vac, lakara=lak, prayoga="कर्तरि",
             root=lemma)


def say(words, anvaya, comps=()):
    r = Reading(words=words, anvaya=anvaya,
                compounds=[Compound(k, list(c[0]), samasa=c[1]) for k, c in enumerate(comps)])
    lit = translate.render(r)
    return lit.translation, fluent.rewrite(lit)[0].reworded


# ---------------------------------------------------------------- number

def test_repeated_noun_of_time_is_month_after_month_without_a_preposition():
    ws = [n("मासि", "मास्", "अधिकरण", 4, "month", vib="सप्तमी"), n("मासि", "मास्", "अधिकरण", 4, "month", vib="सप्तमी"),
          n("देवास्", "देव", "कर्ता", 4, "god", vac=PL), n("तीर्थम्", "तीर्थ", "कर्म", 4, "ford", vib="द्वितीया", linga=N),
          v("आगच्छन्ति", "आगम्", "come", vac=PL)]
    lit, flu = say(ws, [2, 0, 1, 3, 4])
    assert lit == "Gods come to ford month after month." and flu == "Gods come to the ford month after month."


def test_repeated_noun_of_place_keeps_its_preposition_and_a_single_noun_is_unchanged():
    ws = [n("गृहे", "गृह", "अधिकरण", 3, "house", vib="सप्तमी", linga=N),
          n("गृहे", "गृह", "अधिकरण", 3, "house", vib="सप्तमी", linga=N),
          n("दीपास्", "दीप", "कर्ता", 3, "lamp", vac=PL), v("ज्वलन्ति", "ज्वल्", "burn", vac=PL)]
    assert say(ws, [2, 3, 0, 1])[0] == "Lamps burn in house after house."
    one = [ws[0], ws[2], ws[3]]
    one[0] = Word(**{**one[0].__dict__, "head": 2})
    one[1] = Word(**{**one[1].__dict__, "head": 2})
    assert say(one, [1, 2, 0])[0] == "Lamps burn in house."


def test_dual_dvandva_counts_its_two_members():
    ws = [n("मुनिस्", "मुनि", "कर्ता", 3, "sage"), member("काम", "काम", 2, "desire", 0),
          n("क्रोधौ", "क्रोध", "कर्म", 3, "anger", vib="द्वितीया", vac=DU, comp=0), v("त्यजति", "त्यज्", "abandon")]
    assert say(ws, [0, 3, 1, 2], [((1, 2), "द्वन्द्व")])[0] == "Sage abandons desire and anger."


def test_cardinal_is_never_pluralised_and_a_counted_dual_takes_no_second_two():
    ws = [n("द्वौ", "द्वि", "कर्ता", 1, "two", vac=DU), v("आगच्छतस्", "आगम्", "come", vac=DU)]
    assert say(ws, [0, 1])[0] == "Two come."
    ws = [n("द्वौ", "द्वि", "विशेषण", 1, "two", vac=DU), n("पुत्रौ", "पुत्र", "कर्ता", 2, "son", vac=DU),
          v("आगच्छतस्", "आगम्", "come", vac=DU)]
    assert say(ws, [0, 1, 2])[0] == "Two sons come."
    ws = [n("पुत्रौ", "पुत्र", "कर्ता", 1, "son", vac=DU), v("आगच्छतस्", "आगम्", "come", vac=DU)]
    assert say(ws, [0, 1])[0] == "Two sons come."  # a dual noun alone still says "two"


def test_pair_of_body_parts_and_parents():
    ws = [n("शिष्यस्", "शिष्य", "कर्ता", 3, "pupil"), n("गुरोस्", "गुरु", "सम्बन्ध", 2, "teacher", vib="षष्ठी"),
          n("पादौ", "पाद", "कर्म", 3, "foot", vib="द्वितीया", vac=DU), v("स्पृशति", "स्पृश्", "touch")]
    assert say(ws, [0, 3, 1, 2])[0] == "Pupil touches teacher's feet."
    ws = [n("पुत्रस्", "पुत्र", "कर्ता", 2, "son"), n("पितरौ", "पितृ", "कर्म", 2, "father", vib="द्वितीया", vac=DU),
          v("नमति", "नम्", "bow")]
    assert say(ws, [0, 2, 1])[0] == "Son bows to parents."  # 1.2.70 पिता मात्रा
    ws[1] = n("पितरम्", "पितृ", "कर्म", 2, "father", vib="द्वितीया")
    assert say(ws, [0, 2, 1])[0] == "Son bows to father."


def test_bahu_in_the_plural_is_many():
    ws = [n("बहवस्", "बहु", "विशेषण", 1, "much", vac=PL), n("पक्षिणस्", "पक्षिन्", "कर्ता", 2, "bird", vac=PL),
          v("गायन्ति", "गै", "sing", vac=PL)]
    assert say(ws, [0, 1, 2]) == ("Many birds sing.", "Many birds sing.")


def test_plural_of_a_man_compound():
    assert english.plural("kinsman") == "kinsmen" and english.plural("human") == "humans"


# ---------------------------------------------------------------- determiners and pronouns

def test_indefinite_is_some_or_any_and_someone_alone():
    ws = [ind("न", 3, "not"), n("कश्चित्", "कश्चित्", "विशेषण", 2, "someone"), n("पुरुषस्", "पुरुष", "कर्ता", 3, "man"),
          v("आगच्छति", "आगम्", "come")]
    assert say(ws, [1, 2, 0, 3]) == ("No man at all comes.", "No man at all comes.")  # न on the subject
    ws = [n("केचित्", "कश्चित्", "कर्ता", 2, "someone", vac=PL),
          n("धनम्", "धन", "कर्म", 2, "wealth", vib="द्वितीया", linga=N), v("इच्छन्ति", "इष्", "desire", vac=PL)]
    assert say(ws, [0, 1, 2])[0] == "Some desire wealth."
    ws = [n("कश्चित्", "कश्चित्", "कर्ता", 1, "someone"), v("आगच्छति", "आगम्", "come")]
    assert say(ws, [0, 1])[0] == "Someone comes."


def test_pronoun_after_a_preposition_is_in_the_object_form():
    ws = [n("अहम्", "अस्मद्", "कर्ता", 3, "I"), n("ते", "युष्मद्", "सम्प्रदान", 3, "you", vib="षष्ठी"),
          n("फलम्", "फल", "कर्म", 3, "fruit", vib="द्वितीया", linga=N), v("ददामि", "दा", "give", p="उत्तमपुरुष")]
    assert say(ws, [0, 2, 1, 3])[0] == "I give fruit to you."


def test_oblique_idam_of_a_person_is_him_and_a_neuter_qualifier_stays_this():
    ws = [n("अस्मै", "इदम्", "सम्प्रदान", 2, "this", vib="चतुर्थी"),
          n("फलम्", "फल", "कर्म", 2, "fruit", vib="द्वितीया", linga=N), v("ददाति", "दा", "give")]
    assert say(ws, [0, 1, 2])[0] == "[He] gives fruit to him."
    ws = [n("इदम्", "इदम्", "विशेषण", 1, "this", linga=N), n("फलम्", "फल", "कर्ता", 2, "fruit", linga=N),
          v("पतति", "पत्", "fall")]
    assert say(ws, [0, 1, 2])[0] == "This fruit falls."


def test_pronoun_first_in_a_genitive_tatpurusha_is_the_possessive():
    ws = [n("सस्", "तद्", "कर्ता", 3, "that"), member("मद्", "अस्मद्", 2, "I", 0),
          n("कोपात्", "कोप", "अपादान", 3, "anger", vib="पञ्चमी", comp=0), v("बिभेति", "भी", "fear")]
    assert say(ws, [0, 1, 2, 3], [((1, 2), "तत्पुरुष")])[0] == "He fears from my anger."


def test_possessive_with_a_demonstrative_follows_the_noun():
    ws = [n("मम", "अस्मद्", "सम्बन्ध", 2, "I", vib="षष्ठी"), n("इयम्", "इदम्", "विशेषण", 2, "this", linga=F),
          n("चिन्ता", "चिन्ता", "कर्ता", 3, "worry", linga=F), v("वर्धते", "वृध्", "grow")]
    assert say(ws, [1, 0, 2, 3]) == ("This worry of mine grows.", "This worry of mine grows.")
    ws = [n("रामस्य", "राम", "सम्बन्ध", 2, "Rāma", vib="षष्ठी"), n("सा", "तद्", "विशेषण", 2, "that", linga=F),
          n("भार्या", "भार्या", "कर्ता", 3, "wife", linga=F), v("गच्छति", "गम्", "go")]
    assert say(ws, [1, 0, 2, 3]) == ("That wife of Rāma goes.", "That wife of Rāma goes.")
    ws = [n("मम", "अस्मद्", "सम्बन्ध", 1, "I", vib="षष्ठी"), n("चिन्ता", "चिन्ता", "कर्ता", 2, "worry", linga=F),
          v("वर्धते", "वृध्", "grow")]
    assert say(ws, [0, 1, 2])[0] == "My worry grows."


def test_demonstrative_pronoun_with_a_noun_qualifier_is_its_determiner():
    ws = [n("सस्", "तद्", "कर्ता", 5, "that"), ind("च", 0, "and"), member("वानर", "वानर", 3, "monkey", 0),
          n("ऋषभस्", "ऋषभ", "विशेषण", 0, "bull", comp=0), n("वनम्", "वन", "कर्म", 5, "forest", vib="द्वितीया", linga=N),
          v("गच्छति", "गम्", "go")]
    assert say(ws, [0, 1, 2, 3, 4, 5], [((2, 3), "तत्पुरुष")])[0] == "That monkey-bull goes to forest."
    ws = [n("सस्", "तद्", "कर्ता", 2, "that"), n("रामस्", "राम", "विशेषण", 0, "Rāma"), v("गच्छति", "गम्", "go")]
    assert say(ws, [0, 1, 2])[0] == "He, Rāma goes."  # a name is not a common noun: the pronoun stays


def test_demonstrative_and_agreeing_noun_beside_it_with_one_role_name_one_thing():
    ws = [n("सस्", "तद्", "कर्ता", 3, "that"), n("शब्दस्", "शब्द", "कर्ता", 3, "sound"),
          n("आकाशम्", "आकाश", "कर्म", 3, "sky", vib="द्वितीया", linga=N), v("पूरयति", "पूरि", "fill")]
    assert say(ws, [0, 1, 2, 3]) == ("That sound fills sky.", "That sound fills the sky.")
    ws[1] = n("शब्दम्", "शब्द", "कर्म", 3, "sound", vib="द्वितीया")  # another case: two words, two things
    ws[2] = n("आकाशे", "आकाश", "अधिकरण", 3, "sky", vib="सप्तमी", linga=N)
    assert say(ws, [0, 2, 1, 3])[0] == "He fills sound in sky."


def test_eva_after_a_demonstrative_is_very():
    ws = [n("तेन", "तद्", "विशेषण", 2, "that", vib="तृतीया"), ind("एव", 0, "only"),
          n("शोकेन", "शोक", "करण", 3, "grief", vib="तृतीया"), v("रोदिति", "रुद्", "weep")]
    assert say(ws, [0, 1, 2, 3])[0] == "[He] weeps by that very grief."


def test_samam_with_an_instrumental_is_together_with():
    ws = [n("राजा", "राजन्", "कर्ता", 4, "king"), n("भार्यया", "भार्या", "करण", 4, "wife", vib="तृतीया", linga=F),
          ind("समम्", 1, "together"), n("वनम्", "वन", "कर्म", 4, "forest", vib="द्वितीया", linga=N),
          v("गच्छति", "गम्", "go")]
    assert say(ws, [0, 3, 2, 1, 4])[0] == "King goes to forest together with wife."


# ---------------------------------------------------------------- words that stand for a noun

def test_plural_adjective_used_as_a_noun_gets_a_bracketed_head():
    ws = [n("राजा", "राजन्", "कर्ता", 3, "king"),
          n("विद्वद्भ्यस्", "विद्वस्", "सम्प्रदान", 3, "learned", vib="चतुर्थी", vac=PL),
          n("धनम्", "धन", "कर्म", 3, "wealth", vib="द्वितीया", linga=N), v("ददाति", "दा", "give")]
    assert say(ws, [0, 2, 1, 3]) == ("King gives wealth to [those] learned.",
                                      "The king gives wealth to those learned.")
    ws = [n("युयुत्सवस्", "युयुत्सु", "कर्ता", 1, "eager to fight", vac=PL),
          v("समागच्छन्ति", "समागम्", "assemble", vac=PL)]
    assert say(ws, [0, 1])[0] == "[Those] eager to fight assemble."


def test_singular_adjective_and_plural_noun_get_no_supplied_head():
    ws = [n("श्वेतस्", "श्वेत", "कर्ता", 1, "white"), v("धावति", "धाव्", "run")]
    assert say(ws, [0, 1])[0] == "White runs."
    ws = [n("पुत्रास्", "पुत्र", "कर्ता", 1, "son", vac=PL), v("धावन्ति", "धाव्", "run", vac=PL)]
    assert say(ws, [0, 1])[0] == "Sons run."


def test_bahuvrihi_standing_for_a_noun_and_in_the_vocative():
    ws = [member("महा", "महत्", 1, "great", 0), n("बलस्", "बल", "कर्ता", 3, "strength", comp=0),
          n("शत्रून्", "शत्रु", "कर्म", 3, "enemy", vib="द्वितीया", vac=PL), v("जयति", "जि", "conquer")]
    assert say(ws, [0, 1, 2, 3], [((0, 1), "बहुव्रीहि")])[0] == "[One] of great strength conquers enemies."
    ws = [member("महा", "महत्", 1, "great", 0), n("बाहो", "बाहु", "सम्बोधन", 2, "arm", vib="सम्बोधन", comp=0),
          v("शृणु", "श्रु", "listen", p="मध्यमपुरुष", lak="लोट्")]
    assert say(ws, [0, 1, 2], [((0, 1), "बहुव्रीहि")]) == ("O great-armed [one], listen.",
                                                          "O great-armed one, listen.")


def test_adjective_with_a_complement_follows_its_noun():
    ws = [n("राक्षसान्", "राक्षस", "कर्म", 2, "demon", vib="द्वितीया", vac=PL),
          n("यन्त्रिणस्", "यन्त्रिन्", "विशेषण", 0, "furnished with harness", vib="द्वितीया", vac=PL),
          v("पश्यति", "दृश्", "see")]
    assert say(ws, [0, 1, 2])[0] == "[He] sees demons furnished with harness."


def test_unglossed_qualifier_of_a_title_noun_is_its_name():
    ws = [n("गृध्रम्", "गृध्र", "कर्म", 2, "vulture", vib="द्वितीया"),
          n("जटायुषम्", "जटायुष", "विशेषण", 0, "", vib="द्वितीया"), v("पश्यति", "दृश्", "see")]
    assert say(ws, [1, 0, 2]) == ("[He] sees vulture Jaṭāyuṣa.", "He sees the vulture Jaṭāyuṣa.")


def test_lemma_glossed_as_an_adjective_takes_its_noun_sense_alone_but_not_before_a_group():
    ws = [n("देवात्", "देव", "अपादान", 2, "god", vib="पञ्चमी"),
          n("वरान्", "वर", "कर्म", 2, "best", vib="द्वितीया", vac=PL), v("लभते", "लभ्", "obtain")]
    assert say(ws, [0, 1, 2])[0] == "[He] obtains boons from god."
    ws = [n("नराणाम्", "नर", "सम्बन्ध", 1, "man", vib="षष्ठी", vac=PL), n("वरस्", "वर", "कर्ता", 2, "best"),
          v("आगच्छति", "आगम्", "come")]
    assert say(ws, [0, 1, 2])[0] == "Best of men comes."


def test_qualifier_of_a_possessive_pronoun_follows_the_noun_with_its_owner_supplied():
    ws = [n("मम", "अस्मद्", "सम्बन्ध", 2, "I", vib="षष्ठी"),
          n("क्षुधितस्य", "क्षुधित", "विशेषण", 0, "hungry", vib="षष्ठी"),
          n("कोपम्", "कोप", "कर्म", 3, "anger", vib="द्वितीया"), v("पश्यति", "दृश्", "see")]
    assert say(ws, [0, 1, 2, 3])[0] == "[He] sees my anger, [of me] hungry."


def test_vocative_compound_is_not_split_by_a_comma():
    ws = [member("नर", "नर", 1, "man", 0), n("श्रेष्ठ", "श्रेष्ठ", "सम्बोधन", 2, "best", vib="सम्बोधन", comp=0),
          v("गच्छ", "गम्", "go", p="मध्यमपुरुष", lak="लोट्")]
    assert say(ws, [0, 1, 2], [((0, 1), "तत्पुरुष")]) == ("O best of men, go.", "O best of men, go.")


def test_comparative_predicate_takes_no_article_and_an_agent_noun_does():
    ws = [n("फलम्", "फल", "कर्ता", None, "fruit", linga=N), n("मधुरतरम्", "मधुरतर", "विधेय", 0, "sweeter", linga=N)]
    assert say(ws, [0, 1])[1] == "The fruit is sweeter."
    ws = [n("रामस्", "राम", "कर्ता", None, "Rāma"), n("रक्षिता", "रक्षितृ", "विधेय", 0, "protector")]
    assert say(ws, [0, 1])[1] == "Rāma is a protector."


def test_singular_person_genitive_keeps_the_possessive():
    ws = [n("पितुस्", "पितृ", "सम्बन्ध", 1, "father", vib="षष्ठी"), n("वचनम्", "वचन", "कर्म", 2, "word", vib="द्वितीया",
                                                                     linga=N), v("शृणोति", "श्रु", "hear")]
    assert say(ws, [0, 1, 2])[0] == "[He] hears father's word."
