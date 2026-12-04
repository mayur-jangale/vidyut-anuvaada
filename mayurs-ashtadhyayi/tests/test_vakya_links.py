"""Links across clauses: which verbal an accusative belongs to (vakya_object), where a relative clause goes
(vakya_link), kṛt in a verbless half-verse beside a finite verb, absolutive chains and reported kṛt sentences
(vakya_clause), the agent of a क्त (3.4.72). Hand-built readings of short sentences only."""

from dataclasses import replace

from syntax_fixtures import avyaya, hand, nom, verb

from mayur import compounds, shabdabodha

ACC, NOM, INS = "द्वितीया", "प्रथमा", "तृतीया"
M, F, N, PL = "पुंलिङ्ग", "स्त्रीलिङ्ग", "नपुंसकलिङ्ग", "बहुवचन"


def _resolve(r):
    return shabdabodha.resolve(compounds.annotate(r))


def _lines(r, *cuts):
    """Half-verse number of each word: a new half-verse starts at each index in ``cuts``."""
    return replace(r, words=[replace(w, line=sum(k >= c for c in cuts)) for k, w in enumerate(r.words)])


def _r(r, form):
    w = next(w for w in r.words if w.form == form)
    return w.role, (r.words[w.head].form if w.head is not None else None)


def _krt(form, lemma, root, krt, case=NOM, linga=M, vacana="एकवचन"):
    return replace(nom(form, lemma, case, linga, vacana, krt=krt), root=root)


def _abs(form, root, krt="क्त्वा"):
    return replace(avyaya(form, krt=krt), root=root)


# vakya_object: accusative phrases placed together


def test_two_objects_between_participle_and_verb_do_not_cross():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("मार्गमाणस्", False, [_krt("मार्गमाणस्", "मार्ग्", "मार्ग्", "शानच्")]),
                       ("वने", False, [nom("वने", "वन", "सप्तमी", N)]),
                       ("सीताम्", False, [nom("सीताम्", "सीता", ACC, F)]),
                       ("मृगम्", False, [nom("मृगम्", "मृग", ACC)]),
                       ("ददर्श", False, [verb("ददर्श", "दृश्")])]))
    assert _r(r, "सीताम्") == ("कर्म", "मार्गमाणस्")  # shorter links, not crossing (सन्निधि)
    assert _r(r, "मृगम्") == ("कर्म", "ददर्श")


def test_verb_with_its_own_object_after_it_leaves_the_earlier_one_to_the_absolutive():
    r = _resolve(hand([("आश्वास्य", False, [_abs("आश्वास्य", "श्वस्", "ल्यप्")]),
                       ("च", False, [avyaya("च")]),
                       ("सीताम्", False, [nom("सीताम्", "सीता", ACC, F)]),
                       ("बभञ्ज", False, [verb("बभञ्ज", "भञ्ज्")]),
                       ("वनम्", False, [nom("वनम्", "वन", ACC, N)])]))
    assert _r(r, "सीताम्") == ("कर्म", "आश्वास्य")
    assert _r(r, "वनम्") == ("कर्म", "बभञ्ज")


def test_accusative_of_distance_gives_way_to_the_object():
    r = _resolve(hand([("ग्रामम्", False, [nom("ग्रामम्", "ग्राम", ACC)]),
                       ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("योजनम्", False, [nom("योजनम्", "योजन", ACC, N)]),
                       ("जगाम", False, [verb("जगाम", "गम्")])]))
    assert _r(r, "ग्रामम्") == ("कर्म", "जगाम")  # 2.3.5: योजनम् is an accusative of extent, not the कर्म
    assert _r(r, "योजनम्")[1] != "जगाम" or _r(r, "योजनम्")[0] != "कर्म"


def test_one_object_and_one_verb_are_unchanged():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                       ("गत्वा", False, [_abs("गत्वा", "गम्")]),
                       ("फलम्", False, [nom("फलम्", "फल", ACC, N)]),
                       ("खादति", False, [verb("खादति", "खाद्", "लट्")])]))
    assert _r(r, "वनम्") == ("कर्म", "गत्वा") and _r(r, "फलम्") == ("कर्म", "खादति")


def test_coordinated_accusative_of_a_verbless_half_verse_joins_a_verb_that_has_an_object():
    r = _resolve(_lines(hand([("मृगम्", False, [nom("मृगम्", "मृग", ACC)]),
                              ("च", False, [avyaya("च")]),
                              ("फलानि", False, [nom("फलानि", "फल", ACC, N, PL)]),
                              ("च", False, [avyaya("च")]),
                              ("ददर्श", False, [verb("ददर्श", "दृश्")])]), 2))
    assert _r(r, "मृगम्") == ("कर्म", "ददर्श")  # A च B च: the objects share the verb


def test_two_accusatives_of_different_gender_closed_by_ca_are_both_objects():
    for first, second in (("सीताम्", "लक्ष्मणम्"), ("लक्ष्मणम्", "सीताम्")):
        items = {"सीताम्": nom("सीताम्", "सीता", ACC, F), "लक्ष्मणम्": nom("लक्ष्मणम्", "लक्ष्मण", ACC)}
        r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                           (first, False, [items[first]]), (second, False, [items[second]]),
                           ("च", False, [avyaya("च")]),
                           ("ददर्श", False, [verb("ददर्श", "दृश्")])]))
        assert _r(r, first) == ("कर्म", "ददर्श")  # A B च: every conjunct takes the role of the coordination
        assert _r(r, second) == ("कर्म", "ददर्श")


def test_three_accusatives_of_three_genders_closed_by_ca_share_the_verb():
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("धनम्", False, [nom("धनम्", "धन", ACC, N)]),
                       ("गाम्", False, [nom("गाम्", "गो", ACC, F)]),
                       ("अश्वम्", False, [nom("अश्वम्", "अश्व", ACC)]),
                       ("च", False, [avyaya("च")]),
                       ("ददौ", False, [verb("ददौ", "दा")])]))
    assert [_r(r, f) for f in ("धनम्", "गाम्", "अश्वम्")] == [("कर्म", "ददौ")] * 3


def test_coordinated_accusatives_after_an_absolutive_with_its_own_object_go_to_the_verb():
    r = _resolve(hand([("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                       ("गत्वा", False, [_abs("गत्वा", "गम्")]),
                       ("सीताम्", False, [nom("सीताम्", "सीता", ACC, F)]),
                       ("लक्ष्मणम्", False, [nom("लक्ष्मणम्", "लक्ष्मण", ACC)]),
                       ("च", False, [avyaya("च")]),
                       ("ददर्श", False, [verb("ददर्श", "दृश्")])]))
    assert _r(r, "वनम्") == ("कर्म", "गत्वा")
    assert _r(r, "सीताम्") == ("कर्म", "ददर्श") and _r(r, "लक्ष्मणम्") == ("कर्म", "ददर्श")


def test_conjuncts_each_before_a_verbal_of_its_own_keep_them():
    r = _resolve(hand([("दृष्ट्वा", False, [_abs("दृष्ट्वा", "दृश्")]),
                       ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                       ("नदीम्", False, [nom("नदीम्", "नदी", ACC, F)]),
                       ("च", False, [avyaya("च")]),
                       ("तीर्त्वा", False, [_abs("तीर्त्वा", "तॄ")]),
                       ("च", False, [avyaya("च")]),
                       ("ययौ", False, [verb("ययौ", "या")])]))
    assert _r(r, "वनम्") == ("कर्म", "दृष्ट्वा")  # च joins the two absolutive clauses, not the two nouns
    assert _r(r, "नदीम्") == ("कर्म", "तीर्त्वा")


def test_coordination_before_two_verbals_is_one_object_of_the_nearer():
    for joined in ([("सीताम्", "सीता", F), ("च", None, None), ("रामम्", "राम", M), ("च", None, None)],
                   [("रामम्", "राम", M), ("सीताम्", "सीता", F), ("च", None, None)]):
        items = [(f, False, [avyaya(f)] if lemma is None else [nom(f, lemma, ACC, g)]) for f, lemma, g in joined]
        r = _resolve(hand(items + [("दृष्ट्वा", False, [_abs("दृष्ट्वा", "दृश्")]),
                                   ("जगाम", False, [verb("जगाम", "गम्")])]))
        assert _r(r, "सीताम्") == ("कर्म", "दृष्ट्वा")  # the coordination is one कर्म, of the nearer verbal
        assert _r(r, "रामम्") == ("कर्म", "दृष्ट्वा")


def test_lone_pronoun_leaves_the_verb_to_the_noun():
    r = _resolve(hand([("मृगम्", False, [nom("मृगम्", "मृग", ACC)]),
                       ("एव", False, [avyaya("एव")]),
                       ("तत्", False, [nom("तत्", "तद्", ACC, N)]),
                       ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("ददर्श", False, [verb("ददर्श", "दृश्")])]))
    assert _r(r, "मृगम्") == ("कर्म", "ददर्श")  # तत् points to a noun; it never takes the verb from one
    assert _r(r, "तत्") == ("विशेषण", "मृगम्")  # left over beside the कर्म, it qualifies it


def test_lone_adjective_leaves_the_verb_to_the_noun():
    r = _resolve(hand([("दूतस्", False, [nom("दूतस्", "दूत", NOM)]),
                       ("वृत्तान्तम्", False, [nom("वृत्तान्तम्", "वृत्तान्त", ACC)]),
                       ("सर्वम्", False, [nom("सर्वम्", "सर्व", ACC, N)]),
                       ("आचख्यौ", False, [verb("आचख्यौ", "आ-ख्या")])]))
    assert _r(r, "वृत्तान्तम्") == ("कर्म", "आचख्यौ")  # सर्वम्, standing alone, qualifies; the noun is the कर्म
    assert _r(r, "सर्वम्") == ("विशेषण", "वृत्तान्तम्")  # (the analyses differ in gender: two groups)


def test_neuter_adjective_left_over_is_an_adverb_of_the_action():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("मधुरम्", False, [nom("मधुरम्", "मधुर", ACC, N)]),
                       ("वने", False, [nom("वने", "वन", "सप्तमी", N)]),
                       ("कथाम्", False, [nom("कथाम्", "कथा", ACC, F)]),
                       ("जगौ", False, [verb("जगौ", "गै")])]))
    assert _r(r, "कथाम्") == ("कर्म", "जगौ")
    assert _r(r, "मधुरम्") == ("अव्यय", "जगौ")  # "sang sweetly": क्रियाविशेषण, the neuter accusative as an adverb


def test_coordination_closed_by_tatha_before_the_last_conjunct():
    r = _resolve(hand([("मृगान्", False, [nom("मृगान्", "मृग", ACC, M, PL)]),
                       ("शाखास्", False, [nom("शाखास्", "शाखा", ACC, F, PL)]),
                       ("तथा", False, [avyaya("तथा")]),
                       ("जलम्", False, [nom("जलम्", "जल", ACC, N)]),
                       ("दृष्ट्वा", False, [_abs("दृष्ट्वा", "दृश्")]),
                       ("ययौ", False, [verb("ययौ", "या")])]))
    for form in ("मृगान्", "शाखास्", "जलम्"):
        assert _r(r, form) == ("कर्म", "दृष्ट्वा")  # A B तथा C: one coordination, the कर्म of the nearer verbal


def test_relative_pronoun_beside_a_noun_is_the_object_of_its_own_clause():
    r = _resolve(hand([("ददामि", False, [replace(verb("ददामि", "दा", "लट्"), purusha="उत्तमपुरुष")]),
                       ("फलम्", False, [nom("फलम्", "फल", ACC, N)]),
                       ("यत्", False, [nom("यत्", "यद्", ACC, N)]),
                       ("त्वम्", False, [nom("त्वम्", "युष्मद्", NOM, None)]),
                       ("इच्छसि", False, [replace(verb("इच्छसि", "इष्", "लट्"), purusha="मध्यमपुरुष")])]))
    assert _r(r, "यत्") == ("कर्म", "इच्छसि")  # यत् opens its own clause; it does not determine फलम्
    assert _r(r, "फलम्") == ("कर्म", "ददामि")  # the antecedent belongs to the main clause


# vakya_link: relative clauses


def test_nominative_relative_without_correlative_goes_to_the_verb_wanting_a_subject():
    r = _resolve(_lines(hand([("पवित्रम्", False, [nom("पवित्रम्", "पवित्र", NOM, N)]),
                              ("इदम्", False, [nom("इदम्", "इदम्", NOM, N)]),
                              ("यस्", False, [nom("यस्", "यद्", NOM)]),
                              ("पठति", False, [verb("पठति", "पठ्", "लट्")]),
                              ("ग्रन्थम्", False, [nom("ग्रन्थम्", "ग्रन्थ", ACC)]),
                              ("पापैस्", False, [nom("पापैस्", "पाप", INS, N, PL)]),
                              ("मुच्यते", False, [verb("मुच्यते", "मुच्", "लट्", "कर्मणि")])]), 2))
    assert _r(r, "पठति") == ("क्रिया", "मुच्यते")  # the सः the relative stands for is the subject of मुच्यते,
    # not the nearer nominal clause of इदम्


def test_correlative_after_the_relative_verb_opens_the_main_clause():
    r = _resolve(_lines(hand([("यदा", False, [avyaya("यदा")]),
                              ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                              ("गच्छति", False, [verb("गच्छति", "गम्", "लट्")]),
                              ("तदा", False, [avyaya("तदा")]),
                              ("सीता", False, [nom("सीता", "सीता", NOM, F)]),
                              ("रोदिति", False, [verb("रोदिति", "रुद्", "लट्")])]), 4))
    assert _r(r, "गच्छति") == ("क्रिया", "रोदिति")
    assert _r(r, "तदा") == ("अव्यय", "रोदिति")


def test_relative_clause_with_correlative_pronoun_is_unchanged():
    r = _resolve(_lines(hand([("यस्", False, [nom("यस्", "यद्", NOM)]),
                              ("पठति", False, [verb("पठति", "पठ्", "लट्")]),
                              ("सस्", False, [nom("सस्", "तद्", NOM)]),
                              ("मुच्यते", False, [verb("मुच्यते", "मुच्", "लट्", "कर्मणि")])]), 2))
    assert _r(r, "पठति") == ("क्रिया", "सस्")  # यत्तदोर्नित्यसम्बन्धः: the correlative is named


# vakya_clause: kṛt in a verbless half-verse, absolutive chains, reported kṛt sentences


def test_kta_of_a_verbless_half_verse_qualifies_the_agent_of_the_next_verb():
    r = _resolve(_lines(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                              ("कपिस्", False, [nom("कपिस्", "कपि", NOM)]),
                              ("तेन", False, [nom("तेन", "तद्", INS)]),
                              ("विश्वस्तस्", False, [_krt("विश्वस्तस्", "विश्वस्", "श्वस्", "क्त")]),
                              ("वनम्", False, [nom("वनम्", "वन", ACC, N)]),
                              ("जगाम", False, [verb("जगाम", "गम्")])]), 4))
    assert _r(r, "कपिस्") == ("कर्ता", "जगाम")
    assert _r(r, "विश्वस्तस्") == ("विशेषण", "कपिस्")


def test_kta_with_its_own_subject_of_another_number_stays_a_predicate():
    r = _resolve(_lines(hand([("रामेण", False, [nom("रामेण", "राम", INS)]),
                              ("हतस्", False, [_krt("हतस्", "हन्", "हन्", "क्त")]),
                              ("रावणस्", False, [nom("रावणस्", "रावण", NOM)]),
                              ("देवास्", False, [nom("देवास्", "देव", NOM, M, PL)]),
                              ("ननृतुस्", False, [replace(verb("ननृतुस्", "नृत्"), vacana=PL)])]), 3))
    assert _r(r, "हतस्") == ("क्रिया", None)
    assert _r(r, "रावणस्") == ("कर्म", "हतस्")


def test_impersonal_neuter_kta_beside_a_verb_stays_a_predicate():
    r = _resolve(_lines(hand([("तेन", False, [nom("तेन", "तद्", INS)]),
                              ("उक्तम्", False, [_krt("उक्तम्", "वच्", "वच्", "क्त", linga=N)]),
                              ("गृहम्", False, [nom("गृहम्", "गृह", ACC, N)]),
                              ("अगच्छत्", False, [verb("अगच्छत्", "गम्", "लङ्")])]), 2))
    assert _r(r, "उक्तम्") == ("क्रिया", None)  # तेन उक्तम्: भावे, a sentence of its own


def test_absolutive_without_a_main_verb_depends_on_the_next_absolutive():
    r = _resolve(hand([("यज्ञैस्", False, [nom("यज्ञैस्", "यज्ञ", INS, M, PL)]),
                       ("इष्ट्वा", False, [_abs("इष्ट्वा", "यज्")]),
                       ("गाम्", False, [nom("गाम्", "गो", ACC, F)]),
                       ("दत्त्वा", False, [_abs("दत्त्वा", "दा")])]))
    assert _r(r, "इष्ट्वा") == ("पूर्वकालक्रिया", "दत्त्वा")  # 3.4.21: the earlier of two actions
    assert _r(r, "दत्त्वा") == ("पूर्वकालक्रिया", None)


def test_absolutive_with_a_main_verb_is_unchanged():
    r = _resolve(hand([("इष्ट्वा", False, [_abs("इष्ट्वा", "यज्")]),
                       ("दत्त्वा", False, [_abs("दत्त्वा", "दा")]),
                       ("ययौ", False, [verb("ययौ", "या")])]))
    assert _r(r, "इष्ट्वा") == ("पूर्वकालक्रिया", "ययौ")


def test_reported_kta_sentence_closed_by_iti():
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("न्यवेदयत्", False, [verb("न्यवेदयत्", "निवेदि", "लङ्")]),
                       ("दृष्टा", False, [_krt("दृष्टा", "दृश्", "दृश्", "क्त", linga=F)]),
                       ("सीता", False, [nom("सीता", "सीता", NOM, F)]),
                       ("इति", False, [avyaya("इति")])]))
    assert _r(r, "दृष्टा") == ("क्रिया", "न्यवेदयत्")
    assert _r(r, "सीता") == ("कर्म", "दृष्टा")  # 3.4.70: the क्त of दृश् expresses the कर्म
    assert _r(r, "सस्") == ("कर्ता", "न्यवेदयत्")


def test_agent_goes_to_the_free_kta_not_to_a_compound_final_or_an_agreeing_one():
    r = _resolve(hand([("अमृतम्", False, [nom("अमृतम्", "अमृत", NOM, N)]),
                       ("विष", True, [replace(nom("विष", "विष", NOM, N), kind="stem", vibhakti=None)]),
                       ("संसृष्टम्", False, [_krt("संसृष्टम्", "संसृज्", "सृज्", "क्त", linga=N)]),
                       ("त्वया", False, [nom("त्वया", "युष्मद्", INS, None)]),
                       ("वानर", False, [nom("वानर", "वानर", "सम्बोधन")]),
                       ("भाषितम्", False, [_krt("भाषितम्", "भाष्", "भाष्", "क्त", linga=N)])]))
    assert _r(r, "त्वया") == ("कर्ता", "भाषितम्")  # 2.1.32: विषसंसृष्टम् holds its own instrument


def test_kta_agreeing_with_the_instrumental_qualifies_it():
    r = _resolve(hand([("सेना", False, [nom("सेना", "सेना", NOM, F)]),
                       ("पीडितेन", False, [_krt("पीडितेन", "पीड्", "पीड्", "क्त", case=INS)]),
                       ("सारसेन", False, [nom("सारसेन", "सारस", INS)]),
                       ("बहुशस्", False, [avyaya("बहुशस्")]),
                       ("हता", False, [_krt("हता", "हन्", "हन्", "क्त", linga=F)])]))
    assert _r(r, "सारसेन") == ("कर्ता", "हता") and _r(r, "पीडितेन") == ("विशेषण", "सारसेन")


def test_lone_pronoun_before_an_absolutive_is_its_object():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("तान्", False, [nom("तान्", "तद्", ACC, M, PL)]),
                       ("आदाय", False, [_abs("आदाय", "दा", "ल्यप्")]),
                       ("अर्थम्", False, [nom("अर्थम्", "अर्थ", ACC)])]))
    assert _r(r, "तान्") == ("कर्म", "आदाय")  # standing alone it names what it refers to


def test_several_kta_before_iti_are_no_single_reported_sentence():
    from mayur.vakya_clause import quoted_krt

    r = hand([("अर्थास्", False, [nom("अर्थास्", "अर्थ", NOM, M, PL)]),
              ("लब्धास्", False, [_krt("लब्धास्", "लभ्", "लभ्", "क्त", vacana=PL)]),
              ("रक्षितास्", False, [_krt("रक्षितास्", "रक्ष्", "रक्ष्", "क्त", vacana=PL)]),
              ("इति", False, [avyaya("इति")])])
    assert quoted_krt(_resolve(r).words, [0, 1, 2]) is None  # (with one kṛt it would be one sentence)
    assert quoted_krt(_resolve(r).words, [0, 1]) is None  # (not closed by इति: रक्षितास् stands between)


def test_kta_ending_a_compound_is_an_epithet_not_the_predicate():
    r = _resolve(hand([("तीर्थम्", False, [nom("तीर्थम्", "तीर्थ", NOM, N)]),
                       ("पावनम्", False, [nom("पावनम्", "पावन", NOM, N)]),
                       ("लोक", True, [replace(nom("लोक", "लोक", NOM), kind="stem", vibhakti=None)]),
                       ("विश्रुतम्", False, [_krt("विश्रुतम्", "विश्रु", "श्रु", "क्त", linga=N)])]))
    assert _r(r, "तीर्थम्") == ("कर्ता", None)  # a nominal clause: तीर्थम् is its subject
    assert _r(r, "विश्रुतम्")[1] == "तीर्थम्"


def test_subject_of_an_intransitive_kta_is_its_agent():
    r = _resolve(hand([("लोकस्", False, [nom("लोकस्", "लोक", NOM)]),
                       ("तुष्टस्", False, [_krt("तुष्टस्", "तुष्", "तुष्", "क्त")])]))
    assert _r(r, "लोकस्") == ("कर्ता", "तुष्टस्")  # 3.4.72 अकर्मक: the क्त is कर्तरि


def test_subject_of_a_transitive_kta_stays_its_object():
    r = _resolve(hand([("रावणस्", False, [nom("रावणस्", "रावण", NOM)]),
                       ("हतस्", False, [_krt("हतस्", "हन्", "हन्", "क्त")])]))
    assert _r(r, "रावणस्") == ("कर्म", "हतस्")  # 3.4.70
