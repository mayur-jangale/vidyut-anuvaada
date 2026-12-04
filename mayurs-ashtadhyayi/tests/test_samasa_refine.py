"""Second-pass समास type rules (mayur.samasa_refine): each rule on compounds of our own, and one compound
of the same shape that it must leave as the first pass typed it. Hand-made Morphs; the word classes and
genders come from the kosha, the corpus tables and the DCS dictionary (data needed)."""

from __future__ import annotations

import pytest
from syntax_fixtures import F, M, N, SG, avyaya, hand, nom, stem

from mayur import compounds, samasa_refine, samasa_type
from mayur.model import Morph

NOM, ACC, INS, GEN, LOC = "प्रथमा", "द्वितीया", "तृतीया", "षष्ठी", "सप्तमी"
INDECLINABLE = {"स", "यथा"}
DU, PL = "द्विवचन", "बहुवचन"


def _type(members: list[str], final: tuple, *free: tuple) -> compounds.Compound:
    """The compound of ``members`` + ``final`` (form, lemma, case, gender, number, krt), then free words."""
    form, lemma, case, linga, vacana, krt = final
    items = [(m, True, [avyaya(m) if m in INDECLINABLE else stem(m)]) for m in members]
    items.append((form, False, [nom(form, lemma, case, linga, vacana, krt=krt)]))
    items += [(f, False, [nom(f, lem, c, g, v)]) for f, lem, c, g, v in free]
    return compounds.annotate(hand(items)).compounds[0]


@pytest.fixture(autouse=True)
def _all_rules_on():
    saved = set(samasa_refine.DISABLED)
    samasa_refine.DISABLED.clear()
    yield
    samasa_refine.DISABLED.update(saved)


# लिङ्ग-बहुव्रीहि: the final is in a gender its noun does not have


def test_neuter_noun_in_the_masculine_is_bahuvrihi():
    c = _type(["विपुल"], ("धनः", "धन", NOM, M, SG, None), ("वणिक्", "वणिज्", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI and "gender shift" in c.note


def test_noun_in_its_own_gender_stays_karmadharaya():
    c = _type(["विपुल"], ("धनम्", "धन", ACC, N, SG, None))
    assert c.samasa == compounds.KARMADHARAYA


def test_krt_noun_keeps_its_gender():
    """राग (घञ्) is masculine: in the feminine it qualifies another word."""
    c = _type(["मधुर"], ("रागा", "राग", NOM, F, SG, "घञ्"), ("वीणा", "वीणा", NOM, F, SG))
    assert c.samasa == compounds.BAHUVRIHI


def test_feminine_nisht_of_a_part_noun():
    """चार्वङ्गी: अङ्ग (n.) + ङीष् (4.1.54)."""
    c = _type(["चारु"], ("अङ्गी", "अङ्गी", NOM, F, SG, None), ("कन्या", "कन्या", NOM, F, SG))
    assert c.samasa == compounds.BAHUVRIHI and "4.1.54" in c.note


def test_feminine_word_in_i_is_not_nisht():
    """पुत्री is a word of its own: राजपुत्री stays a तत्पुरुष."""
    c = _type(["राज"], ("पुत्री", "पुत्री", NOM, F, SG, None))
    assert c.samasa == compounds.TATPURUSHA


@pytest.mark.parametrize("member,final,lemma", [("पञ्च", "वट्याम्", "वटी"), ("त्रि", "लोकी", "लोकी")])
def test_numeral_compound_in_i_is_no_bahuvrihi(member, final, lemma):
    """पञ्चवटी, त्रिलोकी: a समाहार द्विगु takes ङीप् (4.1.21 द्विगोः); वट, लोक are no body parts (4.1.54)."""
    case = LOC if final.endswith("ाम्") else NOM
    c = _type([member], (final, lemma, case, F, SG, None))
    assert c.samasa != compounds.BAHUVRIHI and "4.1.54" not in c.note


def test_nisht_is_cited_only_for_a_body_part():
    word = hand([("वटी", False, [nom("वटी", "वटी", NOM, F, SG)])]).words[0]
    assert "4.1.54" not in samasa_refine.noun_gender_shift(word)
    word = hand([("अङ्गी", False, [nom("अङ्गी", "अङ्गी", NOM, F, SG)])]).words[0]
    assert "4.1.54" in samasa_refine.noun_gender_shift(word)


def test_shortened_feminine_is_bahuvrihi():
    """अमितप्रभः: प्रभा shortened (1.2.48)."""
    c = _type(["अमित"], ("प्रभः", "प्रभ", NOM, M, SG, None), ("राजा", "राजन्", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI and "1.2.48" in c.note


def test_prada_is_a_bound_agent_not_a_shortened_feminine():
    """वरप्रदः "giving boons": प्र + दा + क (3.1.136), no प्रदा shortened by 1.2.48."""
    c = _type(["वर"], ("प्रदः", "प्रद", NOM, M, SG, None), ("शिवः", "शिव", NOM, M, SG))
    assert c.samasa == compounds.UPAPADA and "1.2.48" not in c.note


def test_unattested_feminine_in_a_takes_tap():
    """शीतसलिला नदी: सलिल (n.) + टाप् (4.1.4)."""
    c = _type(["शीत"], ("सलिला", "सलिला", NOM, F, SG, None), ("नदी", "नदी", NOM, F, SG))
    assert c.samasa == compounds.BAHUVRIHI and "4.1.4" in c.note


# क्त-बहुव्रीहि: a participle + an action noun, the whole agreeing


def test_participle_and_action_noun_agreeing_is_bahuvrihi():
    c = _type(["त्यक्त"], ("शोकः", "शोक", NOM, M, SG, None), ("मुनिः", "मुनि", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI and "2.2.36" in c.note


def test_member_analysed_as_participle_is_bahuvrihi():
    """जित is a corpus noun as a lemma, but this member's analysis is the participle (जि + क्त)."""
    member = Morph(form="जित", lemma="जि", kind="stem", krt="क्त", stem="जित")
    items = [("जित", True, [member]), ("क्रोधः", False, [nom("क्रोधः", "क्रोध", NOM, M, SG)]),
             ("मुनिः", False, [nom("मुनिः", "मुनि", NOM, M, SG)])]
    assert compounds.annotate(hand(items)).compounds[0].samasa == compounds.BAHUVRIHI


@pytest.mark.parametrize("member,final,lemma,free", [
    ("सुत", "स्नेहः", "स्नेह", ("महान्", "महत्", NOM, M, SG)),  # सुत "son": a क्त form used as a noun
    ("प्राण", "त्यागः", "त्याग", ("धर्मः", "धर्म", NOM, M, SG)),  # प्राण: a noun the lexicon can also derive with क्त
    ("भूत", "सर्गः", "सर्ग", ("अयम्", "इदम्", NOM, M, SG))])
def test_kta_noun_before_an_action_noun_stays_tatpurusha(member, final, lemma, free):
    c = _type([member], (final, lemma, NOM, M, SG, None), free)
    assert c.samasa == compounds.TATPURUSHA


def test_noun_like_participle_before_a_person_noun_stays_tatpurusha():
    c = _type(["भूत"], ("पतिः", "पति", NOM, M, SG, None), ("शिवः", "शिव", NOM, M, SG))
    assert c.samasa == compounds.TATPURUSHA


# संख्या-बहुव्रीहि and संख्या-द्विगु


def test_numeral_and_noun_qualifying_a_noun_is_bahuvrihi():
    c = _type(["चतुर्"], ("वेदाः", "वेद", NOM, M, PL, None), ("ब्राह्मणाः", "ब्राह्मण", NOM, M, PL))
    assert c.samasa == compounds.BAHUVRIHI and "2.1.51" in c.note


def test_numeral_and_noun_agreeing_with_a_pronoun_alone_stays_dvigu():
    c = _type(["चतुर्"], ("वेदाः", "वेद", NOM, M, PL, None), ("ते", "तद्", NOM, M, PL))
    assert c.samasa == compounds.DVIGU


@pytest.mark.parametrize("free", [("पुरम्", "पुर", NOM, N, SG), ("तत्", "तद्", NOM, N, SG)])
def test_numeral_and_part_of_a_thing_qualifying_a_word_is_bahuvrihi(free):
    """samasa_type: चतुर्द्वारम् "four-gated", अष्टपत्त्रम् "eight-petalled" count the parts of what they qualify."""
    c = _type(["चतुर्"], ("द्वारम्", "द्वार", NOM, N, SG, None), free)
    assert c.samasa == compounds.BAHUVRIHI


def test_numeral_and_part_of_a_thing_alone_stays_dvigu():
    c = _type(["चतुर्"], ("द्वारम्", "द्वार", ACC, N, SG, None))
    assert c.samasa == compounds.DVIGU


@pytest.mark.parametrize("final,lemma,linga", [("वर्षाम्", "वर्ष", F), ("वट्याम्", "वटी", F)])
def test_dvigu_of_a_measure_or_in_i_keeps_its_gender(final, lemma, linga):
    """दशवर्षाम् भार्याम् "ten years old" (a द्विगु of age, its तद्धित dropped: 5.1.80) and पञ्चवट्याम् (ङीप्, 4.1.21)
    are no gender shift: the second pass leaves the first pass's द्विगु."""
    reading = hand([("दश", True, [stem("दश")]), (final, False, [nom(final, lemma, ACC, linga, SG)]),
                    ("भार्याम्", False, [nom("भार्याम्", "भार्या", ACC, F, SG)])])
    first = samasa_type.Decision(samasa=compounds.DVIGU, rule="द्विगु", note="numeral first member")
    assert samasa_refine.refine(reading, [0, 1], first).samasa == compounds.DVIGU


@pytest.mark.parametrize("member,final,lemma,linga,free", [
    ("सप्त", "ऋषयः", "ऋषि", M, ("महर्षयः", "महर्षि", NOM, M, PL)),  # a name (2.1.50) and the same kind
    ("शत", "योजनम्", "योजन", N, ("सलिलम्", "सलिल", NOM, N, SG)),  # a measure
    ("एक", "इषुणा", "इषु", M, ("करेण", "कर", INS, M, SG)),  # एक "single" (2.1.49)
    ("त्रि", "कालम्", "काल", M, ("मासम्", "मास", ACC, M, SG)),  # a time
    ("पञ्च", "पात्रम्", "पात्र", N, ("मात्रम्", "मात्र", NOM, N, SG))])  # agreeing with a measure
def test_numeral_and_noun_agreeing_with_a_noun_stays_dvigu(member, final, lemma, linga, free):
    vacana = PL if final.endswith("यः") else SG
    case = free[2]
    c = _type([member], (final, lemma, case, linga, vacana, None), free)
    assert c.samasa == compounds.DVIGU


def test_numeral_and_noun_alone_stays_dvigu():
    c = _type(["त्रि"], ("भुवनम्", "भुवन", ACC, N, SG, None))
    assert c.samasa == compounds.DVIGU


def test_numeral_before_numeral_is_dvigu():
    c = _type(["त्रि"], ("सहस्राणि", "सहस्र", NOM, N, PL, None))
    assert c.samasa == compounds.DVIGU and "2.1.52" in c.note


@pytest.mark.parametrize("member,final,lemma", [("पञ्च", "पञ्चाशत्", "पञ्चाशत्"), ("एक", "एकस्मिन्", "एक")])
def test_numeral_sum_or_repetition_is_no_dvigu(member, final, lemma):
    """पञ्चपञ्चाशत् is 55 (a sum), एकैकस्मिन् one by one: 2.1.52 is for a multiplying numeral."""
    case = LOC if final.endswith("स्मिन्") else NOM
    c = _type([member], (final, lemma, case, F if lemma != "एक" else M, SG, None))
    assert c.samasa != compounds.DVIGU


def test_noun_before_numeral_stays_tatpurusha():
    c = _type(["अश्वमेध"], ("शतम्", "शत", NOM, N, SG, None))
    assert c.samasa == compounds.TATPURUSHA


# उपपद: णिनि agents of a root, and the finals named by 3.2.12, 3.2.48, 3.2.62


def test_nini_agent_of_a_root_is_upapada():
    c = _type(["धर्म"], ("रक्षी", "रक्षिन्", NOM, M, SG, None))
    assert c.samasa == compounds.UPAPADA and "3.2.78" in c.note


@pytest.mark.parametrize("member,final,lemma", [("किरीट", "माली", "मालिन्"), ("पुष्प", "माली", "मालिन्"),
                                                 ("प्रव्रज्या", "लिङ्गी", "लिङ्गिन्")])
def test_inin_on_a_noun_is_no_upapada(member, final, lemma):
    """मालिन् is माला + इनि "garlanded" (5.2.115), not a णिनि agent of मल्."""
    c = _type([member], (final, lemma, NOM, M, SG, None))
    assert c.samasa != compounds.UPAPADA


def test_sarva_dhanvin_stays_karmadharaya():
    c = _type(["सर्व"], ("धन्विनाम्", "धन्विन्", GEN, M, PL, None))
    assert c.samasa == compounds.KARMADHARAYA


def test_nini_relation_follows_the_first_member():
    c = _type(["समीप"], ("वर्तिषु", "वर्तिन्", LOC, M, PL, None))
    assert c.samasa == compounds.UPAPADA and "2.3.36" in c.note and "समीपे" in c.vigraha
    c = _type(["मर्म"], ("वेधी", "वेधिन्", NOM, M, SG, None))
    assert c.samasa == compounds.UPAPADA and "कर्मणि द्वितीया" in c.note


def test_nini_noun_of_a_nominal_stem_stays_tatpurusha():
    """अर्थिन् is अर्थ + इनि (its root अर्थि is a nominal verb): धनार्थी stays a तत्पुरुष."""
    c = _type(["धन"], ("अर्थी", "अर्थिन्", NOM, M, SG, None))
    assert c.samasa == compounds.TATPURUSHA


@pytest.mark.parametrize("member,final,lemma,rule", [
    ("पूजा", "अर्हः", "अर्ह", "3.2.12"), ("सुख", "भाक्", "भाज्", "3.2.62"), ("शास्त्र", "पारगः", "पारग", "3.2.48")])
def test_finals_named_by_their_sutra_are_upapada(member, final, lemma, rule):
    c = _type([member], (final, lemma, NOM, M, SG, None))
    assert c.samasa == compounds.UPAPADA and rule in c.note


# सह-क्त, अव्ययीभाव


def test_sa_with_a_participle_that_is_a_noun():
    c = _type(["स"], ("सुतः", "सुत", NOM, M, SG, "क्त"), ("राजा", "राजन्", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI and "2.2.28" in c.note


def test_sa_with_a_plain_participle_stays_undecided():
    c = _type(["स"], ("गतः", "गत", NOM, M, SG, "क्त"))
    assert c.samasa == compounds.UNKNOWN


def test_yatha_with_neuter_accusative_is_avyayibhava_despite_agreement():
    c = _type(["यथा"], ("कामम्", "काम", ACC, N, SG, None), ("वचनम्", "वचन", ACC, N, SG))
    assert c.samasa == compounds.AVYAYIBHAVA and "2.1.7" in c.note


def test_yatha_with_instrumental_stays_undecided():
    c = _type(["यथा"], ("उक्तेन", "उक्त", INS, M, SG, "क्त"))
    assert c.samasa == compounds.UNKNOWN


# द्वन्द्व of relational nouns; a part noun after coordinated nouns


def test_father_and_son_in_the_dual_is_dvandva():
    c = _type(["पिता"], ("पुत्रौ", "पुत्र", NOM, M, DU, None))
    assert c.samasa == compounds.DVANDVA


def test_king_and_son_in_the_dual_stays_tatpurusha():
    c = _type(["राज"], ("पुत्रौ", "पुत्र", NOM, M, DU, None))
    assert c.samasa == compounds.TATPURUSHA


def test_part_noun_after_a_list_is_tatpurusha_over_dvandva():
    c = _type(["देव", "गन्धर्व", "मनुष्य"], ("देहाः", "देह", NOM, M, PL, None))
    assert c.samasa == compounds.TATPURUSHA and "द्वन्द्व" in c.basis


@pytest.mark.parametrize("members,final,lemma,case,linga", [
    (["बल", "वीर्य"], "पराक्रमैः", "पराक्रम", INS, M),  # qualities
    (["गज", "अश्व"], "रथाः", "रथ", NOM, M),  # possessions: a रथ is no body part
    (["मनस्", "वाच्"], "कायैः", "काय", INS, M),  # a body part after no beings
    (["हस्त", "पाद"], "मुखानि", "मुख", NOM, N)])
def test_list_of_qualities_possessions_or_parts_stays_dvandva(members, final, lemma, case, linga):
    c = _type(members, (final, lemma, case, linga, PL, None))
    assert c.samasa == compounds.DVANDVA


def test_list_of_beings_stays_dvandva():
    c = _type(["देव", "गन्धर्व"], ("मनुष्याः", "मनुष्य", NOM, M, PL, None))
    assert c.samasa == compounds.DVANDVA


# अङ्ग-क्त: a part noun that is also a क्त form


def test_part_noun_participle_agreeing_is_bahuvrihi():
    member = Morph(form="शान्त", lemma="शम्", kind="stem", krt="क्त", stem="शान्त")
    items = [("शान्त", True, [member]), ("चित्तः", False, [nom("चित्तः", "चित्त", NOM, M, SG, krt="क्त")]),
             ("मुनिः", False, [nom("मुनिः", "मुनि", NOM, M, SG)])]
    assert compounds.annotate(hand(items)).compounds[0].samasa == compounds.BAHUVRIHI


def test_part_noun_participle_after_an_adjective_is_bahuvrihi():
    c = _type(["अल्प"], ("वीर्येण", "वीर्य", INS, M, SG, "यत्"), ("इन्द्रेण", "इन्द्र", INS, M, SG))
    assert c.samasa == compounds.BAHUVRIHI


def test_story_of_a_person_is_no_bahuvrihi():
    """रामचरितम् इदम्: चरित is in the part/quality class, but राम qualifies nothing."""
    c = _type(["राम"], ("चरितम्", "चरित", NOM, N, SG, "क्त"), ("इदम्", "इदम्", NOM, N, SG))
    assert c.samasa != compounds.BAHUVRIHI


def test_two_participles_stay_karmadharaya():
    c = _type(["प्रहृष्ट"], ("मुदितः", "मुदित", NOM, M, SG, "क्त"), ("जनः", "जन", NOM, M, SG))
    assert c.samasa == compounds.KARMADHARAYA


def test_noun_like_participle_before_an_adjective_is_no_bahuvrihi():
    """भक्तवत्सलः "kind to devotees": भक्त "devotee" is a क्त form used as a noun (KTA_NOUNS)."""
    member = Morph(form="भक्त", lemma="भक्त", kind="stem", krt="क्त")
    items = [("भक्त", True, [member]), ("वत्सलः", False, [nom("वत्सलः", "वत्सल", NOM, M, SG)]),
             ("हरिः", False, [nom("हरिः", "हरि", NOM, M, SG)])]
    c = compounds.annotate(hand(items)).compounds[0]
    assert c.samasa == compounds.TATPURUSHA


def test_participle_before_a_noun_the_corpus_tags_adjective_is_bahuvrihi():
    """लब्धवरः "who has obtained a boon": वर, an adjective by the corpus tag, is also the noun "boon"."""
    member = Morph(form="लब्ध", lemma="लभ्", kind="stem", krt="क्त", stem="लब्ध")
    items = [("लब्ध", True, [member]), ("वरः", False, [nom("वरः", "वर", NOM, M, SG)]),
             ("रावणः", False, [nom("रावणः", "रावण", NOM, M, SG)])]
    assert compounds.annotate(hand(items)).compounds[0].samasa == compounds.BAHUVRIHI


def test_participle_before_a_noun_agreeing_stays_bahuvrihi():
    member = Morph(form="जित", lemma="जित", kind="stem", krt="क्त")
    items = [("जित", True, [member]), ("शत्रुः", False, [nom("शत्रुः", "शत्रु", NOM, M, SG)]),
             ("नृपः", False, [nom("नृपः", "नृप", NOM, M, SG)])]
    assert compounds.annotate(hand(items)).compounds[0].samasa == compounds.BAHUVRIHI


def test_disabled_rule_leaves_the_first_decision():
    samasa_refine.DISABLED.add("लिङ्ग-बहुव्रीहि")
    c = _type(["विपुल"], ("धनः", "धन", NOM, M, SG, None), ("वणिक्", "वणिज्", NOM, M, SG))
    assert c.samasa == compounds.KARMADHARAYA
