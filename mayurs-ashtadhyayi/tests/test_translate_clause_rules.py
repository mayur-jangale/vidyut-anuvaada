"""Clause assembly of the literal English: negation scope, comparison, coordination with च, participles with
their own objects, relative clauses, questions with किम्, particles placed by their head. Own sentences."""

from mayur import fluent, translate
from mayur.model import Morph, Reading, Word

NT = "नपुंसकलिङ्ग"
F = "स्त्रीलिङ्ग"


def W(form, lemma, kind, role="", head=None, gloss="", src="own", **kw):
    return Word(form, 0, 0, 0, role=role, head=head, gloss=gloss, gloss_source=src,
                analyses=[Morph(form, lemma, kind, **kw)])


def N(form, lemma, role, head, gloss, vib="प्रथमा", vac="एकवचन", linga="पुंलिङ्ग", **kw):
    return W(form, lemma, "subanta", role, head, gloss, linga=linga, vibhakti=vib, vacana=vac, **kw)


def V(form, lemma, gloss, head=None, lak="लट्", p="प्रथमपुरुष", vac="एकवचन", prayoga="कर्तरि"):
    return W(form, lemma, "tinanta", "क्रिया", head, gloss, "dcs-sense", purusha=p, vacana=vac,
             lakara=lak, prayoga=prayoga, root=lemma)


def A(form, head, gloss, role="अव्यय", lemma=None):
    return W(form, lemma or form, "avyaya", role, head, gloss)


def lit(words, order=None):
    r = Reading(words=words, anvaya=order if order is not None else list(range(len(words))))
    out = translate.render(r)
    t = out.translation
    spans = sorted((a.start, a.end) for a in out.alignment)
    assert all(0 <= s < e <= len(t) for s, e in spans)
    assert all(spans[k][1] <= spans[k + 1][0] for k in range(len(spans) - 1))
    return out


def both(words, order=None):
    out = lit(words, order)
    flu = fluent.rewrite(out)[0]
    assert flu.reworded, flu.reworded_note  # the readable line passes every check
    return out.translation, flu.reworded


# ---- a verbless clause beside a verb; negation and indefinites ------------------------------------

def test_no_doubt_is_a_clause_of_its_own():
    words = [N("अहम्", "अस्मद्", "कर्ता", 2, "I"), N("अनृणस्", "अनृण", "विधेय", 0, "debt-free"),
             V("अस्मि", "अस्", "be", p="उत्तमपुरुष"), A("न", 4, "not"), N("संशयस्", "संशय", "कर्ता", None, "doubt")]
    assert both(words) == ("I am debt-free; [there is] no doubt.", "I am debt-free; there is no doubt.")


def test_headless_subject_of_a_verb_without_one_is_not_split():
    words = [N("रामस्", "राम", "कर्ता", None, "Rāma"), A("न", 0, "not"), V("गच्छति", "गम्", "go")]
    assert lit(words).translation == "Not Rāma goes."  # the verb's own subject: no "[there is] no Rāma"


def test_negated_indefinite_subject_object_and_existential():
    no_one = [A("न", 2, "not"), N("कश्चिद्", "कश्चित्", "कर्ता", 2, "someone"), V("अतिवर्तते", "अतिवृत्", "surpass")]
    assert both(no_one) == ("No one surpasses.", "No one surpasses.")
    anything = [N("पुरुषास्", "पुरुष", "कर्ता", 3, "man", vac="बहुवचन"), A("न", 3, "not"),
                N("किंचिद्", "कश्चित्", "कर्म", 3, "someone", vib="द्वितीया", linga=NT),
                V("पश्यन्ति", "दृश्", "see", vac="बहुवचन")]
    assert lit(anything).translation == "Men do not see anything."
    fear = [A("न", 1, "not"), N("भयम्", "भय", "कर्ता", None, "fear", linga=NT),
            N("किंचिद्", "कश्चित्", "विशेषण", 1, "someone", linga=NT),
            N("जनास्", "जन", "कर्ता", 4, "people", vac="बहुवचन"), V("जीवन्ति", "जीव्", "live", vac="बहुवचन")]
    assert lit(fear).translation == "[There is] no fear at all; people live."


def test_indefinite_adverb_under_negation_and_plain_negation():
    words = [N("नरास्", "नर", "कर्ता", 3, "man", vac="बहुवचन"), A("न", 3, "not"),
             A("क्वचिद्", 3, "sometimes", lemma="क्वचिद्"), V("शोचन्ति", "शुच्", "grieve", vac="बहुवचन")]
    assert lit(words).translation == "Men do not grieve anywhere."
    plain = [N("रामस्", "राम", "कर्ता", 2, "Rāma"), A("न", 2, "not"), V("गच्छति", "गम्", "go")]
    assert lit(plain).translation == "Rāma does not go."


# ---- comparison (2.3.42; अतस्) --------------------------------------------------------------------

def test_comparative_takes_than():
    atas = [N("तीर्थम्", "तीर्थ", "कर्ता", None, "sacred ford", linga=NT), A("न", 3, "not"), A("अतस्", 3, "therefore"),
            N("पुण्यतरम्", "पुण्यतर", "विधेय", 0, "holier", linga=NT)]
    assert both(atas) == ("Sacred ford [is] not holier than this.", "The sacred ford is not holier than this.")
    abl = [N("रामस्", "राम", "कर्ता", None, "Rāma"), N("लक्ष्मणात्", "लक्ष्मण", "अपादान", 2, "Lakṣmaṇa", vib="पञ्चमी"),
           N("बलवत्तरस्", "बलवत्तर", "विधेय", 0, "stronger")]
    assert both(abl)[1] == "Rāma is stronger than Lakṣmaṇa."


def test_ablative_without_comparative_keeps_from():
    words = [N("रामस्", "राम", "कर्ता", 2, "Rāma"), N("वनात्", "वन", "अपादान", 2, "forest", vib="पञ्चमी", linga=NT),
             V("आगच्छति", "आगम्", "come")]
    assert lit(words).translation == "Rāma comes from forest."


# ---- च and coordination ---------------------------------------------------------------------------

def test_two_verbs_with_one_subject_join_with_and():
    words = [N("विहगास्", "विहग", "कर्ता", 2, "bird", vac="बहुवचन"), A("च", 0, "and"),
             V("ननृतुस्", "नृत्", "dance", lak="लिट्", vac="बहुवचन"),
             V("व्यनदन्", "विनद्", "roar", lak="लङ्", vac="बहुवचन"), A("च", 3, "and")]
    assert both(words) == ("Birds danced and roared.", "Birds danced and roared.")


def test_verbs_of_another_person_or_subject_stay_apart():
    person = [V("अगच्छम्", "गम्", "go", lak="लङ्", p="उत्तमपुरुष"), V("अगच्छत्", "गम्", "go", lak="लङ्"), A("च", 1, "and")]
    assert lit(person).translation == "[I] went; and [he] went."
    two = [N("रामस्", "राम", "कर्ता", 1, "Rāma"), V("गच्छति", "गम्", "go"), N("सीता", "सीता", "कर्ता", 3, "Sītā", linga=F),
           V("तिष्ठति", "स्था", "stand"), A("च", 3, "and")]
    assert lit(two).translation == "Rāma goes; and Sītā stands."


def test_and_on_a_partnerless_noun_joins_the_clause():
    words = [V("अगच्छत्", "गम्", "go", lak="लङ्"), N("रामस्", "राम", "कर्ता", 3, "Rāma"), A("च", 1, "and"),
             V("अपश्यत्", "दृश्", "see", lak="लङ्"), N("वनम्", "वन", "कर्म", 3, "forest", vib="द्वितीया", linga=NT)]
    assert lit(words).translation == "[He] went; and Rāma saw forest."


def test_list_of_objects_and_first_of_paired_and():
    three = [N("सस्", "तद्", "कर्ता", 4, "that"), N("वृक्षान्", "वृक्ष", "कर्म", 4, "tree", vib="द्वितीया", vac="बहुवचन"),
             N("गिरिम्", "गिरि", "कर्म", 4, "mountain", vib="द्वितीया"),
             N("रसातलम्", "रसातल", "कर्म", 4, "netherworld", vib="द्वितीया", linga=NT),
             V("बिभेद", "भिद्", "split", lak="लिट्"), A("च", 3, "and")]
    assert both(three)[1] == "He split trees, the mountain and the netherworld."
    pair = [N("रामम्", "राम", "कर्म", 4, "Rāma", vib="द्वितीया"), A("च", 0, "and"),
            N("सीताम्", "सीता", "कर्म", 4, "Sītā", vib="द्वितीया", linga=F), A("च", 2, "and"),
            V("अपश्यत्", "दृश्", "see", lak="लङ्")]
    assert lit(pair).translation == "[He] saw Rāma and Sītā."


def test_gapped_predicates_and_two_verbless_sentences():
    gap = [N("ब्राह्मणस्", "ब्राह्मण", "कर्ता", 2, "brahmin"), N("विद्वान्", "विद्वस्", "विधेय", 0, "learned"),
           V("स्यात्", "अस्", "be", lak="विधिलिङ्"), N("क्षत्रियस्", "क्षत्रिय", "कर्ता", 2, "kṣatriya"),
           A("च", 3, "and"), N("शूरस्", "शूर", "विधेय", 3, "brave")]
    assert lit(gap).translation == "Brahmin should be learned, and kṣatriya brave."
    two = [N("रामस्", "राम", "कर्ता", None, "Rāma"), N("धीरस्", "धीर", "विधेय", 0, "steady"),
           N("सीता", "सीता", "कर्ता", None, "Sītā", linga=F), N("सुन्दरी", "सुन्दरी", "विधेय", 2, "beautiful", linga=F)]
    assert both(two) == ("Rāma [is] steady; Sītā [is] beautiful.", "Rāma is steady; Sītā is beautiful.")
    one = [N("रामस्", "राम", "कर्ता", None, "Rāma"), N("धीरस्", "धीर", "विधेय", 0, "steady")]
    assert lit(one).translation == "Rāma [is] steady."


# ---- relative clauses -----------------------------------------------------------------------------

def test_relative_clause_is_the_missing_subject():
    words = [N("यस्", "यद्", "कर्ता", 1, "which"), V("पठेत्", "पठ्", "read", head=3, lak="विधिलिङ्"),
             N("इदम्", "इदम्", "कर्म", 1, "this", vib="द्वितीया", linga=NT),
             V("प्रमुच्यते", "प्रमुच्", "release", prayoga="कर्मणि")]
    # the optative of a relative clause is "would" (3.3.155, translate_verb.mood_word)
    assert both(words) == ("[He] who would read this is released.", "He who would read this is released.")


def test_relative_clause_follows_its_object_correlative():
    words = [N("ये", "यद्", "कर्ता", 1, "which", vac="बहुवचन"), V("आसन्", "अस्", "be", head=3, lak="लङ्", vac="बहुवचन"),
             N("मन्त्रिणस्", "मन्त्रिन्", "विधेय", 0, "minister", vac="बहुवचन"),
             N("तान्", "तद्", "कर्म", 4, "that", vib="द्वितीया", vac="बहुवचन"), V("ददर्श", "दृश्", "see", lak="लिट्")]
    assert lit(words).translation == "[He] saw them, who were minister."


def test_correlative_subject_still_leads():
    words = [N("यस्", "यद्", "कर्ता", 1, "which"), V("पठति", "पठ्", "read", head=3), N("सस्", "तद्", "कर्ता", 3, "that"),
             V("जयति", "जि", "win")]
    assert lit(words).translation == "He who reads, wins."


# ---- order of adjuncts and particles ----------------------------------------------------------------

def test_place_adverb_opens_the_clause_but_closes_a_relative_one():
    words = [N("देवास्", "देव", "कर्ता", 2, "god", vac="बहुवचन"), A("तत्र", 2, "there"),
             V("नृत्यन्ति", "नृत्", "dance", vac="बहुवचन")]
    assert both(words) == ("There gods dance.", "There gods dance.")
    rel = [N("यस्", "यद्", "विशेषण", 1, "which"), N("नरस्", "नर", "कर्ता", 3, "man"), A("तत्र", 3, "there"),
           V("वसति", "वस्", "dwell", head=5), N("सस्", "तद्", "कर्ता", 5, "that"), V("जीवति", "जीव्", "live")]
    assert lit(rel).translation == "Man who dwells there, he lives."


def test_prepositional_adverb_goes_last_and_then_may_open():
    words = [A("ततस्", 2, "then"), A("पूर्ववत्", 2, "as before"), V("अपश्यत्", "दृश्", "see", lak="लङ्"),
             N("सूर्यम्", "सूर्य", "कर्म", 2, "sun", vib="द्वितीया")]
    assert lit(words).translation == "Then [he] saw sun as before."


def test_postposition_with_its_instrumental():
    words = [N("रामस्", "राम", "कर्ता", 4, "Rāma"), N("तया", "तद्", "करण", 4, "that", vib="तृतीया", linga=F),
             A("समम्", 1, "together", lemma="समम्"), N("वनम्", "वन", "कर्म", 4, "forest", vib="द्वितीया", linga=NT),
             V("गच्छति", "गम्", "go")]
    assert both(words)[0] == "Rāma goes to forest together with her."


def test_api_follows_its_phrase():
    words = [N("सुकृतेन", "सुकृत", "करण", 2, "good deed", vib="तृतीया", linga=NT), A("अपि", 0, "also", lemma="अपि"),
             V("शपे", "शप्", "swear", p="उत्तमपुरुष")]
    assert lit(words).translation == "[I] swear by good deed too."
    adj = [N("महान्", "महत्", "विशेषण", 2, "great"), A("अपि", 0, "also", lemma="अपि"),
           N("वृक्षस्", "वृक्ष", "कर्ता", 3, "tree"), V("पतति", "पत्", "fall")]
    assert lit(adj).translation == "Great tree too falls."


def test_participle_with_its_own_object_opens_the_clause():
    words = [N("हर्षम्", "हर्ष", "कर्म", 1, "joy", vib="द्वितीया"),
             N("जनयन्", "जनि", "विशेषण", 3, "produce", src="dcs-sense", krt="शतृ"),
             N("सस्", "तद्", "कर्ता", 3, "that"), V("ननाद", "नद्", "roar", lak="लिट्")]
    assert both(words) == ("Producing joy, he roared.", "Producing joy, he roared.")


def test_infinitive_of_be_takes_the_predicate():
    words = [N("सस्", "तद्", "कर्ता", 3, "that"), N("राजा", "राजन्", "विधेय", 0, "king"),
             A("भवितुम्", 3, "be", role="तुमर्थ"), V("अर्हति", "अर्ह्", "deserve")]
    assert lit(words).translation == "He deserves to be king."


# ---- questions and nominal predicates --------------------------------------------------------------

def test_kim_as_question_particle():
    neg = [A("किम्", 2, "what", lemma="किम्"), A("न", 2, "not"), V("बिभेषि", "भी", "fear", p="मध्यमपुरुष")]
    assert both(neg) == ("Do [you] not fear?", "Do you not fear?")
    why = [A("किम्", 1, "what", lemma="किम्"), V("तुदसि", "तुद्", "strike", p="मध्यमपुरुष"),
           N("माम्", "अस्मद्", "कर्म", 1, "I", vib="द्वितीया")]
    assert lit(why).translation == "Why do [you] strike me?"


def test_future_what_question():
    words = [N("किम्", "किम्", "कर्म", 1, "what", vib="द्वितीया", linga=NT),
             V("वक्ष्यामि", "वच्", "say", lak="लृट्", p="उत्तमपुरुष")]
    assert both(words) == ("What will [I] say?", "What will I say?")


def test_cycle_of_heads_does_not_hang():
    words = [N("रामस्", "राम", "कर्ता", 1, "Rāma"), N("वनम्", "वन", "कर्म", 0, "forest", vib="द्वितीया", linga=NT),
             A("च", 1, "and"), V("गच्छति", "गम्", "go")]
    assert lit(words).translation  # a malformed analysis still gives a line


def test_noun_as_the_verb_takes_a_copula_in_the_verse_tense():
    words = [N("सस्", "तद्", "कर्ता", 1, "that"), N("स्वर्गतस्", "स्वर्गत", "क्रिया", None, "dead"),
             V("ददाह", "दह्", "burn", lak="लिट्")]
    assert lit(words).translation.startswith("He [was] dead;")
