"""Compounds in the English line read off their type and relation (translate_samasa, translate_relation).

Each rule is tested on sentences of its own; where the pipeline's own vigraha does not show a relation (it
writes the singular), a vigraha is set on the reading the way a hand analysis writes it."""

from dataclasses import replace

import pytest

from mayur import pipeline, translate, translate_relation as rel


def read(text):
    return pipeline.analyze_verse(text).readings[0]


def with_vigraha(text, vigraha, samasa=None):
    """The reading of ``text`` with its (single) compound given this vigraha (and type)."""
    r = read(text)
    c = r.compounds[0]
    comp = replace(c, vigraha=vigraha, samasa=samasa or c.samasa, basis="")
    return translate.render(replace(r, compounds=[comp] + r.compounds[1:]))


# (sentence, literal line): one or more per rule
BY_RELATION = [
    ("हनुमान् रावणपालितां लङ्काम् अपश्यत्", "Hanumān saw Laṅkā, guarded by Rāvaṇa."),  # तृतीया + क्त: "Y by X"
    ("शोकसंतप्तः राजा अरोदीत्", "King, tormented by grief, wept."),
    ("रामः दशरथपुत्रः अयोध्यायां वसति", "Rāma, son of Daśaratha, dwells in Ayodhyā."),  # षष्ठी, in apposition
    ("मत्कोपात् त्वं बिभेषि", "You fear from my anger."),  # a personal pronoun first: possessive
    ("जनप्रियः राजा आगच्छति", "King, dear to people, comes."),  # षष्ठी with a quality final: "Y to X"
    ("शत्रुसूदनः वीरः युद्धे तिष्ठति", "Hero, destroying enemy, stands in battle."),  # an -ing qualifier
    ("आत्मज्ञः मुनिः सुखं वसति", "Sage, knower of self, happily dwells."),  # उपपद, agent noun: "of"
    ("पापघ्नः मुनिः आगच्छति", "Sage, slaying evil, comes."),  # उपपद, -ing: its object follows
    ("वनचरः मृगः धावति", "Deer, moving in forest, runs."),  # उपपद, सप्तमी: "Y in X"
    ("अतिदारुणः सिंहः वने वसति", "Very dreadful lion dwells in forest."),  # प्रादि first: an adverb before
]
BY_TYPE = [
    ("सर्वदेवाः तं नमन्ति", "All gods bow to him."),  # कर्मधारय: a qualifier + noun
    ("परमप्रीतः राजा हसति", "Supremely pleased king laughs."),  # कर्मधारय: adjective before a participle
    ("रामः कामक्रोधौ त्यजति", "Rāma abandons desire and anger."),  # द्वन्द्व dual: two single things
    ("ब्राह्मणः नित्योदकः भवेत्", "Brahmin should be with eternal water."),  # बहुव्रीहि as a predicate
]
UNCHANGED = [  # rendered as before: a nominal determinative, a द्वन्द्व of names, an unread कर्मधारय
    ("राजपुत्रः ग्रामं गच्छति", "Son of king goes to village."),
    ("महावने सिंहः वसति", "Lion dwells in great forest."),
    ("रामलक्ष्मणौ वनं गच्छतः", "Rāma and Lakṣmaṇa go to forest."),
    ("त्यक्तराज्यः रामः वनं गच्छति", "Abandon-kingdom Rāma goes to forest."),
]


@pytest.mark.parametrize("text,literal", BY_RELATION + BY_TYPE + UNCHANGED)
def test_literal_line(text, literal):
    assert read(text).translation == literal


def test_plural_member_from_the_vigraha():
    r = with_vigraha("वानरराजः सुग्रीवः वनम् अगच्छत्", "वानराणां राजा")
    assert r.translation == "Sugrīva, king of monkeys, went to forest."


def test_plural_agent_noun_takes_its_object_with_of():
    r = with_vigraha("वेदविदः ब्राह्मणाः यजन्ति", "वेदान् विदन्ति इति", "उपपद-तत्पुरुष")
    assert r.translation == "Brahmins, knowers of Vedas, sacrifice."


def test_a_noun_in_ed_is_no_quality():
    assert with_vigraha("अश्ववेगः वर्धते", "अश्वानां वेगः").translation == "Speed of horses grows."  # not "speed to"


def test_article_goes_before_the_adverb_of_a_qualifier():
    from mayur import fluent
    assert fluent.rewrite(read("परमप्रीतः राजा हसति"))[0].reworded == "The supremely pleased king laughs."


def test_adverbs_of_adjectives():
    from mayur.translate_words import adverb
    assert [adverb(a) for a in ("full", "true", "whole", "happy", "gentle", "supreme")] == \
        ["fully", "truly", "wholly", "happily", "gently", "supremely"]


def test_locative_relation():
    r = with_vigraha("धर्मनिपुणः राजा प्रजाः पालयति", "धर्मे निपुणः")
    assert r.translation == "King, skilled in dharma, guards people."


def test_no_relation_keeps_the_hyphen_form():
    r = with_vigraha("हनुमान् रावणपालितां लङ्काम् अपश्यत्", "रावण-पालित")  # no case to read
    assert "Rāvaṇa-guarded" in r.translation


def test_karmadharaya_of_comparison_keeps_the_hyphen_form():
    r = with_vigraha("हेमपिङ्गलः कपिः वृक्षम् आरोहत्", "हेम इव पिङ्गलः")
    assert "-" in r.translation and " like " not in r.translation


# ---- the relation reader ---------------------------------------------------------------------------
def test_padas_drop_notes_and_particles():
    assert rel.padas("भीष्मार्जुनयोः (भीष्मः च अर्जुनः च, द्वन्द्व) समागमः") == ["भीष्मार्जुनयोः", "समागमः"]
    assert rel.padas("पुत्राश्च पौत्राश्च") == ["पुत्राः", "पौत्राः"]
    assert rel.padas("वानराणां राजा") == ["वानराणाम्", "राजा"]


def test_notes_name_the_inner_type():
    assert rel.note_type("भीष्मः च अर्जुनः च, द्वन्द्व") == "dv"
    assert rel.note_type("भाविकल्याणस्य, कर्मधारय") == "kd"
    assert rel.note_type("अव्ययीभाव") == "avy"
    assert rel.note_type("युगस्य अन्तः") == ""


def test_relation_read_from_the_vigraha():
    r = read("हनुमान् रावणपालितां लङ्काम् अपश्यत्")
    comp = r.compounds[0]
    assert rel.relation(r.words, replace(comp, vigraha="रावणेन पालिता", basis="")) == rel.INS
    assert rel.relation(r.words, replace(comp, vigraha="रावणस्य पालिता", basis="")) == rel.GEN
    assert rel.relation(r.words, replace(comp, vigraha="", basis="")) == ""


def test_joined_pada_after_vowel_sandhi():
    r = read("भीष्मार्जुनसमागमे युद्धम् अभवत्")
    comp = next(c for c in r.compounds if len(c.members) == 3)
    comp = replace(comp, vigraha="भीष्मार्जुनयोः (भीष्मः च अर्जुनः च, द्वन्द्व) समागमः", basis="")
    segs = rel.segments(r.words, comp)
    assert len(segs) == 1 and segs[0].hit == (rel.GEN, rel.DU) and segs[0].note == "dv"
