"""Genitive owners and the governors of the oblique kārakas (vakya_genitive, vakya_oblique, the 2.3.16
labelling of karaka.UPAPADA_ROLE). Hand-built readings of short sentences only."""

from dataclasses import replace

from syntax_fixtures import avyaya, hand, nom, verb

from mayur import compounds, shabdabodha
from mayur.model import Morph

NOM, ACC, INS, DAT, GEN, LOC = "प्रथमा", "द्वितीया", "तृतीया", "चतुर्थी", "षष्ठी", "सप्तमी"
M, F, N = "पुंलिङ्ग", "स्त्रीलिङ्ग", "नपुंसकलिङ्ग"


def _resolve(r):
    return shabdabodha.resolve(compounds.annotate(r))


def _lines(r, cut):
    """Put the words from index ``cut`` on in the second half-verse."""
    return replace(r, words=[replace(w, line=0 if k < cut else 1) for k, w in enumerate(r.words)])


def _r(r, form):
    w = next(w for w in r.words if w.form == form)
    return w.role, (r.words[w.head].form if w.head is not None else None)


def _kta(form, root, case=NOM, linga=M):
    return Morph(form=form, lemma=root, kind="subanta", vibhakti=case, vacana="एकवचन", linga=linga, krt="क्त",
                 root=root, stem=form[:-2] if form.endswith(("स्", "म्")) else form)


def _shatr(form, root, case=NOM):
    return Morph(form=form, lemma=root, kind="subanta", vibhakti=case, vacana="एकवचन", linga=M, krt="शतृ", root=root)


def _v(form, root, lakara="लट्", purusha="प्रथमपुरुष"):
    return replace(verb(form, root, lakara), purusha=purusha)


# Genitives (vakya_genitive)

def test_genitive_passes_over_a_pronoun_to_the_noun():
    r = _resolve(hand([("तस्य", False, [nom("तस्य", "तद्", GEN)]),
                       ("सा", False, [nom("सा", "तद्", NOM, F)]),
                       ("भार्या", False, [nom("भार्या", "भार्या", NOM, F)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "तस्य") == ("सम्बन्ध", "भार्या")


def test_genitive_passes_over_a_personal_pronoun():
    r = _resolve(hand([("धनुषस्", False, [nom("धनुषस्", "धनुस्", GEN, N)]),
                       ("अहम्", False, [nom("अहम्", "अस्मद्", NOM)]),
                       ("अनृणस्", False, [nom("अनृणस्", "अनृण", NOM)]),
                       ("अस्मि", False, [_v("अस्मि", "अस्", purusha="उत्तमपुरुष")])]))
    assert _r(r, "धनुषस्") == ("सम्बन्ध", "अनृणस्")


def test_genitive_beside_a_noun_is_unchanged():
    r = _resolve(hand([("रामस्य", False, [nom("रामस्य", "राम", GEN)]),
                       ("पुत्रस्", False, [nom("पुत्रस्", "पुत्र", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "रामस्य") == ("सम्बन्ध", "पुत्रस्")


def test_genitive_passes_over_a_participle_to_its_noun():
    r = _resolve(hand([("तस्य", False, [nom("तस्य", "तद्", GEN)]),
                       ("भग्नम्", False, [_kta("भग्नम्", "भञ्ज्", linga=N)]),
                       ("धनुस्", False, [nom("धनुस्", "धनुस्", NOM, N)]),
                       ("पतति", False, [_v("पतति", "पत्")])]))
    assert _r(r, "भग्नम्")[0] == "विशेषण"
    assert _r(r, "तस्य") == ("सम्बन्ध", "धनुस्")  # 2.3.69: no genitive for the निष्ठा


def test_genitives_joined_by_ca_share_their_owner():
    r = _resolve(hand([("शराणाम्", False, [nom("शराणाम्", "शर", GEN, vacana="बहुवचन")]),
                       ("धनुषस्", False, [nom("धनुषस्", "धनुस्", GEN, N)]),
                       ("च", False, [avyaya("च")]),
                       ("स्वामी", False, [nom("स्वामी", "स्वामिन्", NOM)]),
                       ("अस्ति", False, [_v("अस्ति", "अस्")])]))
    assert _r(r, "धनुषस्") == ("सम्बन्ध", "स्वामी")
    assert _r(r, "शराणाम्") == ("सम्बन्ध", "स्वामी")


def test_enclitic_te_with_a_verb_of_telling_is_its_sampradana():
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]),
                       ("ते", False, [nom("ते", "युष्मद्", GEN, None)]),
                       ("कथयति", False, [_v("कथयति", "कथ्")])]))
    w = next(w for w in r.words if w.form == "ते")
    assert _r(r, "ते") == ("सम्प्रदान", "कथयति") and w.morph.vibhakti == DAT  # 8.1.22, 1.4.32


def test_enclitic_te_after_a_noun_stays_its_owner():
    r = _resolve(hand([("पिता", False, [nom("पिता", "पितृ", NOM)]),
                       ("ते", False, [nom("ते", "युष्मद्", GEN, None)]),
                       ("कथयति", False, [_v("कथयति", "कथ्")])]))
    assert _r(r, "ते") == ("सम्बन्ध", "पिता")


# 2.3.16: salutation

def test_salutation_dative_is_sampradana():
    r = _resolve(hand([("रामाय", False, [nom("रामाय", "राम", DAT)]),
                       ("नमस्", False, [nom("नमस्", "नमस्", NOM, N)])]))
    assert _r(r, "रामाय") == ("सम्प्रदान", "नमस्")


def test_salutation_epithets_qualify_the_pronoun():
    r = _resolve(hand([("नमस्", False, [nom("नमस्", "नमस्", NOM, N)]),
                       ("ते", False, [nom("ते", "युष्मद्", DAT, None)]),
                       ("देवाय", False, [nom("देवाय", "देव", DAT)]),
                       ("शान्ताय", False, [nom("शान्ताय", "शान्त", DAT)])]))
    assert _r(r, "ते") == ("सम्प्रदान", "नमस्")
    assert _r(r, "देवाय") == ("विशेषण", "ते") and _r(r, "शान्ताय") == ("विशेषण", "ते")


# Oblique kārakas (vakya_oblique)

def test_verbless_locative_half_verse_goes_to_the_next_action():
    r = _resolve(_lines(hand([("दशमे", False, [nom("दशमे", "दशम", LOC, N)]),
                              ("अहनि", False, [nom("अहनि", "अहन्", LOC, N)]),
                              ("युद्धम्", False, [nom("युद्धम्", "युद्ध", NOM, N)]),
                              ("अवर्तत", False, [_v("अवर्तत", "वृत्", "लङ्")])]), 2))
    assert _r(r, "अहनि") == ("अधिकरण", "अवर्तत")  # 1.4.23 कारके


def test_instrumental_of_a_kta_predicate_in_another_half_verse_is_its_agent():
    r = _resolve(_lines(hand([("रावणस्", False, [nom("रावणस्", "रावण", NOM)]),
                              ("हतस्", False, [_kta("हतस्", "हन्")]),
                              ("घोरे", False, [nom("घोरे", "घोर", LOC, N)]),
                              ("समरे", False, [nom("समरे", "समर", LOC, N)]),
                              ("वीरेण", False, [nom("वीरेण", "वीर", INS)])]), 2))
    assert _r(r, "वीरेण") == ("कर्ता", "हतस्")  # 3.4.70, 2.3.18


def test_instrumental_of_a_furnished_kta_stays_karana():
    r = _resolve(hand([("मुदा", False, [nom("मुदा", "मुद्", INS, F)]),
                       ("युक्तस्", False, [_kta("युक्तस्", "युज्")]),
                       ("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("गच्छति", False, [_v("गच्छति", "गम्")])]))
    assert _r(r, "मुदा")[0] == "करण"


def test_copula_with_kta_predicate_hands_obliques_to_the_kta():
    r = _resolve(hand([("सुग्रीवस्", False, [nom("सुग्रीवस्", "सुग्रीव", NOM)]),
                       ("शङ्कितस्", False, [_kta("शङ्कितस्", "शङ्क्")]),
                       ("आसीत्", False, [_v("आसीत्", "अस्", "लङ्")]),
                       ("राघवे", False, [nom("राघवे", "राघव", LOC)])]))
    assert _r(r, "राघवे") == ("अधिकरण", "शङ्कितस्")


def test_copula_without_kta_keeps_its_locative():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("वने", False, [nom("वने", "वन", LOC, N)]),
                       ("आसीत्", False, [_v("आसीत्", "अस्", "लङ्")])]))
    assert _r(r, "वने") == ("अधिकरण", "आसीत्")


def test_instrumental_goes_to_the_nearer_finite_verb_not_a_kta_beyond_it():
    r = _resolve(hand([("रामस्", False, [nom("रामस्", "राम", NOM)]),
                       ("पादेन", False, [nom("पादेन", "पाद", INS)]),
                       ("चिक्षेप", False, [_v("चिक्षेप", "क्षिप्", "लिट्")]),
                       ("पूर्णम्", False, [_kta("पूर्णम्", "पॄ", ACC)]),
                       ("कायम्", False, [nom("कायम्", "काय", ACC)])]))
    assert _r(r, "पादेन") == ("करण", "चिक्षेप")


def test_instrumental_beside_a_kta_alone_stays_its_agent():
    r = _resolve(hand([("रामेण", False, [nom("रामेण", "राम", INS)]),
                       ("हतस्", False, [_kta("हतस्", "हन्")]),
                       ("रावणस्", False, [nom("रावणस्", "रावण", NOM)])]))
    assert _r(r, "रामेण") == ("कर्ता", "हतस्")


def test_absolutive_before_the_oblique_does_not_take_it():
    r = _resolve(hand([("कुक्कुटेन", False, [nom("कुक्कुटेन", "कुक्कुट", INS)]),
                       ("आगत्य", False, [avyaya("आगत्य", "ल्यप्")]),
                       ("शरीरे", False, [nom("शरीरे", "शरीर", LOC, N)]),
                       ("आघातस्", False, [nom("आघातस्", "आघात", NOM)]),
                       ("कृतस्", False, [_kta("कृतस्", "कृ")])]))
    assert _r(r, "शरीरे") == ("अधिकरण", "कृतस्")


def test_oblique_stays_with_the_participle_of_its_own_half_verse():
    r = _resolve(_lines(hand([("मित्रेण", False, [nom("मित्रेण", "मित्र", INS, N)]),
                              ("समागतस्", False, [_kta("समागतस्", "समागम्")]),
                              ("सुग्रीवाय", False, [nom("सुग्रीवाय", "सुग्रीव", DAT)]),
                              ("सर्वम्", False, [nom("सर्वम्", "सर्व", ACC, N)]),
                              ("शंसन्", False, [_shatr("शंसन्", "शंस्")]),
                              ("रामस्", False, [nom("रामस्", "राम", NOM)])]), 2))
    assert _r(r, "सुग्रीवाय") == ("सम्प्रदान", "शंसन्")


# What the rules must leave alone (review of the genitive and oblique rules)

def test_salutation_does_not_take_a_dative_of_another_clause():
    r = _resolve(_lines(hand([("नमस्", False, [nom("नमस्", "नमस्", NOM, N)]),
                              ("ते", False, [nom("ते", "युष्मद्", DAT, None)]),
                              ("ब्राह्मणाय", False, [nom("ब्राह्मणाय", "ब्राह्मण", DAT)]),
                              ("फलम्", False, [nom("फलम्", "फल", ACC, N)]),
                              ("ददामि", False, [_v("ददामि", "दा", purusha="उत्तमपुरुष")])]), 2))
    assert _r(r, "ब्राह्मणाय") == ("सम्प्रदान", "ददामि")  # "I give the fruit to the Brahmin", no epithet of ते


def test_salutation_does_not_take_a_dative_of_purpose():
    r = _resolve(hand([("नमस्", False, [nom("नमस्", "नमस्", NOM, N)]),
                       ("ते", False, [nom("ते", "युष्मद्", DAT, None)]),
                       ("जगतस्", False, [nom("जगतस्", "जगत्", GEN, N)]),
                       ("रक्षणाय", False, [replace(nom("रक्षणाय", "रक्षण", DAT, N, krt="ल्युट्"), root="रक्ष्")])]))
    assert _r(r, "रक्षणाय")[1] != "ते"  # "for the protection of the world": तादर्थ्य, not "you, the protection"


def test_alam_names_no_one_saluted():
    from mayur.karaka import upapada

    assert {lic.role for lic in upapada(avyaya("अलम्"))} == {"सम्बन्ध"}
    assert {lic.role for lic in upapada(Morph(form="नमस्", lemma="नमस्", kind="avyaya"))} == {"सम्प्रदान"}
    r = _resolve(hand([("सस्", False, [nom("सस्", "तद्", NOM)]), ("युद्धाय", False, [nom("युद्धाय", "युद्ध", DAT, N)]),
                       ("अलम्", False, [avyaya("अलम्")])]))
    assert _r(r, "युद्धाय")[0] != "सम्प्रदान"


def test_dative_roots_match_the_lexicon_analyses():
    from mayur import lexicon
    from mayur.vakya_genitive import takes_dative

    def finite(form):
        return next(m for m in lexicon.padas(form) if m.kind == "tinanta")
    assert takes_dative(finite("धारयति"))  # 1.4.35 धारेरुत्तमर्णः: the causative of धृ
    assert takes_dative(finite("स्पृहयति"))  # 1.4.36
    assert takes_dative(finite("ददाति")) and not takes_dative(finite("पचति"))


def test_enclitic_dative_takes_the_lexicon_analysis():
    from mayur import lexicon

    r = _resolve(hand([("शतम्", False, [nom("शतम्", "शत", ACC, N)]),
                       ("ते", False, [nom("ते", "युष्मद्", GEN, M, quality=1)]),
                       ("ददामि", False, [_v("ददामि", "दा", purusha="उत्तमपुरुष")])]))
    w = next(w for w in r.words if w.form == "ते")
    assert (w.role, w.morph.vibhakti) == ("सम्प्रदान", DAT)
    assert w.morph in lexicon.padas("ते") and w.proof is None  # the lexicon's चतुर्थी, not a made-up analysis


def test_kta_of_present_sense_keeps_its_genitive_agent():
    r = _resolve(hand([("राज्ञाम्", False, [nom("राज्ञाम्", "राजन्", GEN, vacana="बहुवचन")]),
                       ("पूजितस्", False, [_kta("पूजितस्", "पूज्")]),
                       ("ब्राह्मणस्", False, [nom("ब्राह्मणस्", "ब्राह्मण", NOM)]),
                       ("आगच्छति", False, [_v("आगच्छति", "गम्")])]))
    assert _r(r, "राज्ञाम्")[1] == "पूजितस्"  # 3.2.188, 2.3.67: "honoured by kings"


def test_agent_of_a_kta_with_and_without_the_copula():
    def clause(*copula):
        return hand([("रावणस्", False, [nom("रावणस्", "रावण", NOM)]), ("हतस्", False, [_kta("हतस्", "हन्")]),
                     *copula, ("वीरेण", False, [nom("वीरेण", "वीर", INS)])])
    bare = _resolve(clause())
    with_copula = _resolve(clause(("आसीत्", False, [_v("आसीत्", "अस्", "लङ्")])))
    assert _r(bare, "वीरेण") == _r(with_copula, "वीरेण") == ("कर्ता", "हतस्")  # 2.3.18, 3.4.70


def test_instrumental_of_a_kta_of_fearing_is_the_cause():
    def clause(*copula):
        return hand([("बालकस्", False, [nom("बालकस्", "बालक", NOM)]), ("भीतस्", False, [_kta("भीतस्", "भी")]),
                     *copula, ("शब्देन", False, [nom("शब्देन", "शब्द", INS)])])
    for r in (_resolve(clause()), _resolve(clause(("आसीत्", False, [_v("आसीत्", "अस्", "लङ्")])))):
        assert _r(r, "शब्देन") == ("करण", "भीतस्")  # 1.4.25, 2.3.23: "afraid because of the noise"
    r = _resolve(hand([("सुग्रीवस्", False, [nom("सुग्रीवस्", "सुग्रीव", NOM)]),
                       ("वीर्येण", False, [nom("वीर्येण", "वीर्य", INS, N)]),
                       ("शङ्कितस्", False, [_kta("शङ्कितस्", "शङ्क्")])]))
    assert _r(r, "वीर्येण") == ("करण", "शङ्कितस्")  # the instrumental before the क्त, no copula


def test_genitive_owning_the_next_genitive_is_no_conjunct():
    from mayur.vakya_genitive import joined_genitive

    r = _resolve(hand([("पितुस्", False, [nom("पितुस्", "पितृ", GEN)]),
                       ("पुत्रस्य", False, [nom("पुत्रस्य", "पुत्र", GEN)]),
                       ("गृहम्", False, [nom("गृहम्", "गृह", NOM, N)]),
                       ("अस्ति", False, [_v("अस्ति", "अस्")])]))
    assert joined_genitive(r.words, 0) is None  # no च/वा: पितुस् owns पुत्रस्य ("the father's son's house")


def test_genitive_of_the_class_goes_to_the_word_of_selection_in_an_address():
    r = _resolve(hand([("कुरु", False, [_v("कुरु", "कृ", "लोट्", "मध्यमपुरुष")]),
                       ("मह्यम्", False, [nom("मह्यम्", "अस्मद्", DAT, None)]),
                       ("धन्विनाम्", False, [nom("धन्विनाम्", "धन्विन्", GEN, vacana="बहुवचन")]),
                       ("वर", False, [nom("वर", "वर", "सम्बोधन")])]))
    assert _r(r, "धन्विनाम्")[1] == "वर"  # 2.3.41: "best of bowmen", not the pronoun before it


def test_singular_genitive_or_compound_vocative_is_no_class_of_selection():
    look = ("पश्य", False, [_v("पश्य", "दृश्", "लोट्", "मध्यमपुरुष")])
    son = ("पुत्रम्", False, [nom("पुत्रम्", "पुत्र", ACC)])
    r = _resolve(hand([("गुरोस्", False, [nom("गुरोस्", "गुरु", GEN)]),
                       ("उत्तम", False, [nom("उत्तम", "उत्तम", "सम्बोधन")]), son, look]))
    assert _r(r, "गुरोस्") == ("सम्बन्ध", "पुत्रम्")  # a singular genitive owns: "see the teacher's son, O best one"
    r = _resolve(hand([("वणिजाम्", False, [nom("वणिजाम्", "वणिज्", GEN, vacana="बहुवचन")]),
                       ("नर", True, [Morph(form="नर", lemma="नर", kind="stem", linga=M)]),
                       ("श्रेष्ठ", False, [nom("श्रेष्ठ", "श्रेष्ठ", "सम्बोधन")]), son, look]))
    assert _r(r, "वणिजाम्") == ("सम्बन्ध", "पुत्रम्")  # नर-श्रेष्ठ names its class (नर); "the merchants' son"


def test_enclitic_with_an_agreeing_genitive_stays_genitive():
    r = _resolve(hand([("तत्", False, [nom("तत्", "तद्", ACC, N)]),
                       ("नस्", False, [nom("नस्", "अस्मद्", GEN, M, vacana="बहुवचन")]),
                       ("ब्रूहि", False, [_v("ब्रूहि", "ब्रू", "लोट्", "मध्यमपुरुष")]),
                       ("पृच्छताम्", False, [Morph(form="पृच्छताम्", lemma="प्रच्छ्", kind="subanta", vibhakti=GEN,
                                                    vacana="बहुवचन", linga=M, krt="शतृ", root="प्रच्छ्")])]))
    w = next(w for w in r.words if w.form == "नस्")
    assert w.morph.vibhakti == GEN and w.role != "सम्प्रदान"  # "of us who ask": पृच्छताम् agrees with नस्
