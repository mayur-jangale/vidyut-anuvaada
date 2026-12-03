"""Second-pass समास type rules (mayur.samasa_refine): each rule on compounds of our own, and one compound
of the same shape that it must leave as the first pass typed it. Hand-made Morphs; the word classes and
genders come from the kosha, the corpus tables and the DCS dictionary (data needed)."""

from __future__ import annotations

import pytest
from syntax_fixtures import F, M, N, SG, avyaya, hand, nom, stem

from mayur import compounds, samasa_refine
from mayur.model import Morph

NOM, ACC, INS = "प्रथमा", "द्वितीया", "तृतीया"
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


def test_unattested_feminine_in_a_takes_tap():
    """शीतसलिला नदी: सलिल (n.) + टाप् (4.1.4)."""
    c = _type(["शीत"], ("सलिला", "सलिला", NOM, F, SG, None), ("नदी", "नदी", NOM, F, SG))
    assert c.samasa == compounds.BAHUVRIHI and "4.1.4" in c.note


# क्त-बहुव्रीहि: a participle + an action noun, the whole agreeing


@pytest.mark.parametrize("member", ["जित", "त्यक्त"])
def test_participle_and_action_noun_agreeing_is_bahuvrihi(member):
    c = _type([member], ("शोकः", "शोक", NOM, M, SG, None), ("मुनिः", "मुनि", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI and "2.2.36" in c.note


def test_noun_like_participle_before_a_person_noun_stays_tatpurusha():
    c = _type(["भूत"], ("पतिः", "पति", NOM, M, SG, None), ("शिवः", "शिव", NOM, M, SG))
    assert c.samasa == compounds.TATPURUSHA


# संख्या-बहुव्रीहि and संख्या-द्विगु


def test_numeral_and_noun_qualifying_a_noun_is_bahuvrihi():
    c = _type(["चतुर्"], ("द्वारम्", "द्वार", NOM, N, SG, None), ("पुरम्", "पुर", NOM, N, SG))
    assert c.samasa == compounds.BAHUVRIHI and "2.1.51" in c.note


def test_numeral_and_noun_alone_stays_dvigu():
    c = _type(["त्रि"], ("भुवनम्", "भुवन", ACC, N, SG, None))
    assert c.samasa == compounds.DVIGU


def test_numeral_before_numeral_is_dvigu():
    c = _type(["त्रि"], ("सहस्राणि", "सहस्र", NOM, N, PL, None))
    assert c.samasa == compounds.DVIGU and "2.1.52" in c.note


def test_noun_before_numeral_stays_tatpurusha():
    c = _type(["अश्वमेध"], ("शतम्", "शत", NOM, N, SG, None))
    assert c.samasa == compounds.TATPURUSHA


# उपपद: णिनि agents of a root, and the finals named by 3.2.12, 3.2.48, 3.2.62


def test_nini_agent_of_a_root_is_upapada():
    c = _type(["धर्म"], ("रक्षी", "रक्षिन्", NOM, M, SG, None))
    assert c.samasa == compounds.UPAPADA and "3.2.78" in c.note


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


def test_list_of_beings_stays_dvandva():
    c = _type(["देव", "गन्धर्व"], ("मनुष्याः", "मनुष्य", NOM, M, PL, None))
    assert c.samasa == compounds.DVANDVA


# अङ्ग-क्त: a part noun that is also a क्त form


def test_part_noun_participle_agreeing_is_bahuvrihi():
    c = _type(["शान्त"], ("चित्तः", "चित्त", NOM, M, SG, "क्त"), ("मुनिः", "मुनि", NOM, M, SG))
    assert c.samasa == compounds.BAHUVRIHI


def test_two_participles_stay_karmadharaya():
    c = _type(["प्रहृष्ट"], ("मुदितः", "मुदित", NOM, M, SG, "क्त"), ("जनः", "जन", NOM, M, SG))
    assert c.samasa == compounds.KARMADHARAYA


def test_participle_before_an_adjective_is_no_bahuvrihi():
    """samasa_type: an adjective final is no possessed thing (भक्तप्रियः is "dear to devotees")."""
    member = Morph(form="भक्त", lemma="भक्त", kind="stem", krt="क्त")
    items = [("भक्त", True, [member]), ("प्रियः", False, [nom("प्रियः", "प्रिय", NOM, M, SG)]),
             ("हरिः", False, [nom("हरिः", "हरि", NOM, M, SG)])]
    c = compounds.annotate(hand(items)).compounds[0]
    assert c.samasa == compounds.TATPURUSHA


def test_participle_before_a_noun_agreeing_stays_bahuvrihi():
    member = Morph(form="जित", lemma="जित", kind="stem", krt="क्त")
    items = [("जित", True, [member]), ("शत्रुः", False, [nom("शत्रुः", "शत्रु", NOM, M, SG)]),
             ("नृपः", False, [nom("नृपः", "नृप", NOM, M, SG)])]
    assert compounds.annotate(hand(items)).compounds[0].samasa == compounds.BAHUVRIHI


def test_disabled_rule_leaves_the_first_decision():
    samasa_refine.DISABLED.add("लिङ्ग-बहुव्रीहि")
    c = _type(["विपुल"], ("धनः", "धन", NOM, M, SG, None), ("वणिक्", "वणिज्", NOM, M, SG))
    assert c.samasa == compounds.KARMADHARAYA
