"""Where indeclinables attach (mayur.vakya_avyaya): one test per class rule and cases each rule must leave
alone. Hand-built readings of short sentences only."""

from dataclasses import replace

from syntax_fixtures import avyaya, hand, nom, verb

from mayur import compounds, shabdabodha

NOM, ACC, INS, LOC = "प्रथमा", "द्वितीया", "तृतीया", "सप्तमी"
F, N, PL = "स्त्रीलिङ्ग", "नपुंसकलिङ्ग", "बहुवचन"


def _resolve(r):
    return shabdabodha.resolve(compounds.annotate(r))


def _lines(r, *cuts):
    """Half-verse number of each word: a new half-verse begins at each index in ``cuts``."""
    return replace(r, words=[replace(w, line=sum(k >= c for c in cuts)) for k, w in enumerate(r.words)])


def _head(r, form, nth=0):
    w = [w for w in r.words if w.form == form][nth]
    return r.words[w.head].form if w.head is not None else None


def _v(form, root, purusha="प्रथमपुरुष", lakara="लट्", vacana="एकवचन"):
    return replace(verb(form, root, lakara), purusha=purusha, vacana=vacana)


def _kta(form, lemma, root, case=NOM, linga="पुंलिङ्ग", krt="क्त"):
    return replace(nom(form, lemma, case, linga, krt=krt), root=root)


RAMA = ("रामस्", False, [nom("रामस्", "राम", NOM)])
GACCHATI = ("गच्छति", False, [_v("गच्छति", "गम्")])


# न / मा

def test_negation_takes_the_quoted_verb():
    r = _resolve(hand([("मा", False, [avyaya("मा")]), ("सा", False, [nom("सा", "तद्", NOM, F)]),
                       ("पतिता", False, [_kta("पतिता", "पतित", "पत्", linga=F)]),
                       ("भवेत्", False, [_v("भवेत्", "भू", lakara="विधिलिङ्")]), ("इति", False, [avyaya("इति")]),
                       ("चिन्तयति", False, [_v("चिन्तयति", "चिन्त्")])]))
    assert _head(r, "मा") == "भवेत्"  # not the participle पतिता: quoted speech has its own verb


def test_a_second_negation_begins_a_clause():
    r = _resolve(hand([("न", False, [avyaya("न")]), ("भयम्", False, [nom("भयम्", "भय", NOM, N)]),
                       ("न", False, [avyaya("न")]), ("जनास्", False, [nom("जनास्", "जन", NOM, vacana=PL)]),
                       ("सीदन्ति", False, [_v("सीदन्ति", "सद्", vacana=PL)])]))
    assert _head(r, "न", 0) == "भयम्" and _head(r, "न", 1) == "सीदन्ति"


def test_negation_after_the_verb_denies_the_noun():
    r = _resolve(hand([("जेष्यामि", False, [_v("जेष्यामि", "जि", "उत्तमपुरुष", "लृट्")]), ("न", False, [avyaya("न")]),
                       ("संदेहस्", False, [nom("संदेहस्", "संदेह", NOM)])]))
    assert _head(r, "न") == "संदेहस्"  # संदेहस् cannot be the agent of a first-person verb


def test_negation_before_its_verb_is_unchanged():
    r = _resolve(hand([("न", False, [avyaya("न")]), RAMA, GACCHATI]))
    assert _head(r, "न") == "गच्छति"


# वै, नाम

def test_vai_goes_to_the_predicate():
    r = _resolve(hand([("पुत्रेण", False, [nom("पुत्रेण", "पुत्र", INS)]), ("वै", False, [avyaya("वै")]),
                       ("ग्रामस्", False, [nom("ग्रामस्", "ग्राम", NOM)]),
                       ("रक्षितस्", False, [_kta("रक्षितस्", "रक्षित", "रक्ष्")])]))
    assert _head(r, "वै") == "रक्षितस्"


def test_eva_still_leans_on_its_word():
    r = _resolve(hand([RAMA, ("एव", False, [avyaya("एव")]), GACCHATI]))
    assert _head(r, "एव") == "रामस्"


def test_nama_after_a_particle_goes_with_it():
    r = _resolve(hand([("मा", False, [avyaya("मा")]), ("नाम", False, [avyaya("नाम")]),
                       ("सा", False, [nom("सा", "तद्", NOM, F)]), ("पतिता", False, [_kta("पतिता", "पतित", "पत्", linga=F)]),
                       ("भवेत्", False, [_v("भवेत्", "भू", lakara="विधिलिङ्")])]))
    assert _head(r, "नाम") == "भवेत्"


def test_nama_after_a_name_stays_with_it():
    r = _resolve(hand([("नलस्", False, [nom("नलस्", "नल", NOM)]), ("नाम", False, [avyaya("नाम")]),
                       ("राजा", False, [nom("राजा", "राजन्", NOM)]), ("आसीत्", False, [_v("आसीत्", "अस्", lakara="लङ्")])]))
    assert _head(r, "नाम") == "नलस्"


# adverbs and participles in an oblique case

def test_adverb_passes_over_an_oblique_participle():
    r = _resolve(hand([RAMA, ("हसन्तम्", False, [_kta("हसन्तम्", "हसत्", "हस्", ACC, krt="शतृ")]),
                       ("सदा", False, [avyaya("सदा")]), ("बालम्", False, [nom("बालम्", "बाल", ACC)]),
                       ("पश्यति", False, [_v("पश्यति", "दृश्")])]))
    assert _head(r, "सदा") == "पश्यति"


def test_adverb_keeps_a_nominative_participle():
    r = _resolve(hand([("सदा", False, [avyaya("सदा")]), ("हसन्", False, [_kta("हसन्", "हसत्", "हस्", krt="शतृ")]),
                       RAMA, ("वनम्", False, [nom("वनम्", "वन", ACC, N)]), GACCHATI]))
    assert _head(r, "सदा") == "हसन्"


# connectives

def test_connective_without_a_verbal_takes_the_next_predicate():
    r = _lines(hand([("ततस्", False, [avyaya("ततस्")]), ("रामेण", False, [nom("रामेण", "राम", INS)]),
                     ("रावणस्", False, [nom("रावणस्", "रावण", NOM)]), ("हतस्", False, [_kta("हतस्", "हत", "हन्")])]), 2)
    assert _head(_resolve(r), "ततस्") == "हतस्"


def test_connective_goes_past_the_absolutive():
    r = _lines(hand([("छित्त्वा", False, [avyaya("छित्त्वा", krt="क्त्वा")]),
                     ("धनुस्", False, [nom("धनुस्", "धनुस्", ACC, N)]), ("ततस्", False, [avyaya("ततस्")]), RAMA,
                     ("धावन्", False, [_kta("धावन्", "धावत्", "धाव्", krt="शतृ")]),
                     ("वनम्", False, [nom("वनम्", "वन", ACC, N)])]), 4)
    r = _resolve(r)
    assert _head(r, "छित्त्वा") == "धावन्"  # the absolutive depends on the main action …
    assert _head(r, "ततस्") == "धावन्"  # … and so does the connective (3.4.21), not on the absolutive


# nominal clauses

def test_particle_of_a_nominal_clause_goes_to_the_predicate():
    r = _resolve(hand([("अत्र", False, [avyaya("अत्र")]), RAMA, ("वीरस्", False, [nom("वीरस्", "वीर", NOM)])]))
    assert _head(r, "अत्र") == "वीरस्"  # the predicate stands for the verb of the nominal clause


def test_particle_of_a_nominal_clause_without_predicate_goes_to_the_subject():
    r = _resolve(hand([("तत्र", False, [avyaya("तत्र")]), ("वनम्", False, [nom("वनम्", "वन", NOM, N)])]))
    assert _head(r, "तत्र") == "वनम्"  # 'there [is] a forest': अस्ति understood, the subject is the root


def test_particle_beside_a_verb_is_not_a_nominal_clause():
    r = _resolve(hand([("अत्र", False, [avyaya("अत्र")]), RAMA, GACCHATI]))
    assert _head(r, "अत्र") == "गच्छति"


# सह, अतस्, इति, तथा

def test_saha_goes_to_the_instrumental_of_a_passive_verb():
    r = _resolve(hand([("नरस्", False, [nom("नरस्", "नर", NOM)]), ("सह", False, [avyaya("सह")]),
                       ("स्त्रिया", False, [nom("स्त्रिया", "स्त्री", INS, F)]),
                       ("दृश्यते", False, [replace(_v("दृश्यते", "दृश्"), prayoga="कर्मणि")])]))
    assert _head(r, "सह") == "स्त्रिया"


def test_saha_governing_its_instrumental_keeps_the_verb():
    r = _resolve(hand([RAMA, ("सीतया", False, [nom("सीतया", "सीता", INS, F)]), ("सह", False, [avyaya("सह")]),
                       GACCHATI]))
    assert _head(r, "सीतया") == "सह" and _head(r, "सह") == "गच्छति"  # 2.3.19 सम्बन्ध of सह; no cycle


def test_atas_goes_to_the_comparative():
    r = _resolve(hand([("ज्ञानम्", False, [nom("ज्ञानम्", "ज्ञान", NOM, N)]), ("अतस्", False, [avyaya("अतस्")]),
                       ("श्रेष्ठतरम्", False, [nom("श्रेष्ठतरम्", "श्रेष्ठतर", NOM, N)]),
                       ("अस्ति", False, [_v("अस्ति", "अस्")])]))
    assert _head(r, "अतस्") == "श्रेष्ठतरम्"  # 2.3.42 पञ्चमी विभक्ते


def test_atas_as_therefore_stays_with_the_verb():
    r = _resolve(hand([("अतस्", False, [avyaya("अतस्")]), RAMA, GACCHATI]))
    assert _head(r, "अतस्") == "गच्छति"


def test_iti_closes_a_quoted_name():
    r = _resolve(hand([("धर्मस्", False, [nom("धर्मस्", "धर्म", NOM)]), ("इति", False, [avyaya("इति")]),
                       ("ख्यातस्", False, [_kta("ख्यातस्", "ख्यात", "ख्या")])]))
    assert _head(r, "इति") == "धर्मस्"


def test_iti_after_a_quoted_verb_is_unchanged():
    r = _resolve(hand([("गच्छामि", False, [_v("गच्छामि", "गम्", "उत्तमपुरुष")]), ("इति", False, [avyaya("इति")]),
                       RAMA, ("वदति", False, [_v("वदति", "वद्")])]))
    assert _head(r, "इति") == "गच्छामि"


def test_tatha_joins_nominals_of_one_case():
    r = _resolve(hand([("रामेण", False, [nom("रामेण", "राम", INS)]), ("तथा", False, [avyaya("तथा")]),
                       ("लक्ष्मणेन", False, [nom("लक्ष्मणेन", "लक्ष्मण", INS)]),
                       ("रावणस्", False, [nom("रावणस्", "रावण", NOM)]), ("हतस्", False, [_kta("हतस्", "हत", "हन्")])]))
    assert _head(r, "तथा") == "लक्ष्मणेन"


def test_tatha_before_its_own_verb_is_an_adverb():
    r = _resolve(hand([RAMA, GACCHATI, ("तथा", False, [avyaya("तथा")]), ("सीता", False, [nom("सीता", "सीता", NOM, F)]),
                       ("वदति", False, [_v("वदति", "वद्")])]))
    assert _head(r, "तथा") == "वदति"


# प्रति, correlatives, तु, copula

def test_prati_governs_the_accusative_before_it():
    r = _resolve(hand([RAMA, ("वनम्", False, [nom("वनम्", "वन", ACC, N)]), ("प्रति", False, [avyaya("प्रति")]),
                       GACCHATI]))
    vanam = next(w for w in r.words if w.form == "वनम्")
    assert (vanam.role, _head(r, "वनम्")) == ("कर्म", "प्रति") and set(vanam.role_sutras) >= {"1.4.90", "2.3.8"}
    assert _head(r, "प्रति") == "गच्छति"


def test_tada_goes_to_the_main_clause():
    r = _lines(hand([("यदा", False, [avyaya("यदा")]), RAMA, GACCHATI, ("तदा", False, [avyaya("तदा")]),
                     ("सीता", False, [nom("सीता", "सीता", NOM, F)]), ("रोदिति", False, [_v("रोदिति", "रुद्")])]), 4)
    r = _resolve(r)
    assert _head(r, "तदा") == "रोदिति" and _head(r, "गच्छति") == "रोदिति"


def test_yatha_goes_to_tatha_in_a_verbless_half_verse():
    r = _resolve(hand([("यथा", False, [avyaya("यथा")]), ("पिता", False, [nom("पिता", "पितृ", NOM)]),
                       ("तथा", False, [avyaya("तथा")]), ("पुत्रस्", False, [nom("पुत्रस्", "पुत्र", NOM)])]))
    assert _head(r, "यथा") == "तथा"


def test_tu_goes_to_the_agent_of_its_own_clause():
    r = _resolve(hand([("जानामि", False, [_v("जानामि", "ज्ञा", "उत्तमपुरुष")]),
                       ("अहम्", False, [nom("अहम्", "अस्मद्", NOM, None)]),
                       ("शक्यम्", False, [_kta("शक्यम्", "शक्य", "शक्", NOM, N, krt="यत्")]), ("तु", False, [avyaya("तु")]),
                       ("तत्", False, [nom("तत्", "तद्", NOM, N)])]))
    assert _head(r, "तु") == "शक्यम्"  # not अहम्: the agent of जानामि belongs to the other clause


def test_tu_goes_to_the_noun_of_its_phrase():
    r = _lines(hand([("दिने", False, [nom("दिने", "दिन", LOC, N)]), ("तस्मिन्", False, [nom("तस्मिन्", "तद्", LOC, N)]),
                     ("तु", False, [avyaya("तु")]), ("युद्धम्", False, [nom("युद्धम्", "युद्ध", NOM, N)]),
                     ("अभवत्", False, [_v("अभवत्", "भू", lakara="लङ्")])]), 3)
    assert _head(_resolve(r), "तु") == "दिने"


def test_tu_goes_to_the_agent():
    r = _resolve(hand([RAMA, ("तु", False, [avyaya("तु")]), ("वनम्", False, [nom("वनम्", "वन", ACC, N)]), GACCHATI]))
    assert _head(r, "तु") == "रामस्"


def test_adverb_beside_the_copula_goes_to_the_participle():
    r = _resolve(hand([RAMA, ("भीतस्", False, [_kta("भीतस्", "भीत", "भी")]), ("आसीत्", False, [_v("आसीत्", "अस्", lakara="लङ्")]),
                       ("सदा", False, [avyaya("सदा")])]))
    assert _head(r, "सदा") == "भीतस्"  # 'was always afraid': the adverb qualifies what is predicated


def test_adverb_beside_the_copula_with_a_noun_predicate_is_unchanged():
    r = _resolve(hand([RAMA, ("वीरस्", False, [nom("वीरस्", "वीर", NOM)]), ("आसीत्", False, [_v("आसीत्", "अस्", lakara="लङ्")]),
                       ("सदा", False, [avyaya("सदा")])]))
    assert _head(r, "सदा") == "आसीत्"


# What the rules must leave alone (review of the particle rules)

def test_tatas_before_a_word_of_difference_is_the_narrative_then():
    r = _resolve(hand([("ततस्", False, [avyaya("ततस्")]), ("अपरे", False, [nom("अपरे", "अपर", NOM, vacana=PL)]),
                       ("दानवास्", False, [nom("दानवास्", "दानव", NOM, vacana=PL)]),
                       ("आययुस्", False, [_v("आययुस्", "या", lakara="लिट्", vacana=PL)])]))
    assert _head(r, "ततस्") == "आययुस्"  # "then other Dānavas came", not "others than that"


def test_comparative_is_known_by_its_suffix():
    from mayur.vakya_compare import comparative

    assert comparative(nom("पुण्यतरम्", "पुण्यतर", NOM, N)) and comparative(nom("गरीयान्", "गरीयस्", NOM))
    for form, lemma in (("निरुत्तरस्", "निरुत्तर"), ("अनन्तरम्", "अनन्तर"), ("अन्तरम्", "अन्तर"), ("अश्वतरस्", "अश्वतर")):
        assert not comparative(nom(form, lemma, NOM, N if form.endswith("म्") else "पुंलिङ्ग")), form


def test_tatas_before_a_comparative_is_its_standard():
    r = _resolve(hand([("ततस्", False, [avyaya("ततस्")]),
                       ("पुण्यतरम्", False, [nom("पुण्यतरम्", "पुण्यतर", NOM, N)]),
                       ("दानम्", False, [nom("दानम्", "दान", NOM, N)])]))
    assert _head(r, "ततस्") == "पुण्यतरम्"  # 2.3.42: "more meritorious than that"


def test_particle_goes_to_the_first_word_of_the_next_half_verse():
    r = _resolve(_lines(hand([("ततस्", False, [avyaya("ततस्")]), ("रामेण", False, [nom("रामेण", "राम", INS)]),
                              ("हतस्", False, [_kta("हतस्", "हत", "हन्")]),
                              ("रावणस्", False, [nom("रावणस्", "रावण", NOM)])]), 2))
    assert _head(r, "ततस्") == "हतस्"  # the predicate stands first in its half-verse


def test_nama_follows_the_particle_where_it_is_settled():
    r = _resolve(hand([("यथा", False, [avyaya("यथा")]), ("नाम", False, [avyaya("नाम")]),
                       ("पिता", False, [nom("पिता", "पितृ", NOM)]),
                       ("तथा", False, [avyaya("तथा")]), ("पुत्रस्", False, [nom("पुत्रस्", "पुत्र", NOM)])]))
    assert _head(r, "यथा") == "तथा" and _head(r, "नाम") == "तथा"


def test_postposition_makes_no_cycle():
    from mayur.vakya_avyaya import postposition_objects

    words = hand([("वनम्", False, [nom("वनम्", "वन", ACC, N)]), ("प्रति", False, [avyaya("प्रति")])]).words
    words = [replace(words[0], role="कर्म"), replace(words[1], role="अव्यय", head=0)]
    out = postposition_objects(words, [])
    assert out[0].head != 1  # प्रति already depends on वनम्
