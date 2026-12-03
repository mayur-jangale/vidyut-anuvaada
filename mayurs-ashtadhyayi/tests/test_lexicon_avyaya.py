"""Indeclinables the kosha does not list (mayur.lexicon_avyaya)."""

import pytest

from mayur import freq, lexicon, pipeline


def _avyaya(form):
    return [m for m in lexicon.padas(form) if m.kind == "avyaya" and m.lemma == form]


@pytest.mark.parametrize("form", ["शनैस्", "सहसा", "विना", "त्रिधा", "चिराय", "समन्तात्", "जातुचित्", "तदनु"])
def test_listed_indeclinable_is_derived(form):
    found = _avyaya(form)
    assert found and lexicon.prove(found[0]).derivable


def test_vocative_particle_is_labelled_not_verified():
    found = _avyaya("भोस्")
    assert found and not lexicon.prove(found[0]).derivable and "8.3.17" in lexicon.prove(found[0]).note


@pytest.mark.parametrize("form", ["भृशम्", "सततम्", "शीघ्रम्", "वत्", "कु"])
def test_adverbial_accusatives_and_bound_forms_are_not_added(form):
    assert not [m for m in lexicon.padas(form) if m.kind == "avyaya" and m.lemma == form and m.source == "dictionary"]


def test_adverb_tokens_go_to_the_indeclinable_only():
    """The corpus's adverb tokens of सहसा count for its indeclinable reading, not for the instrumental of सहस्
    (which keeps the tokens the corpus itself tags as that instrumental)."""
    readings = lexicon.padas("सहसा")
    avyaya = next(m for m in readings if m.kind == "avyaya")
    instrumental = next(m for m in readings if m.lemma == "सहस्" and m.linga == "नपुंसकलिङ्ग")
    assert freq.analysis_count(avyaya) > 0
    assert freq.analysis_count(instrumental) < freq.analysis_count(avyaya) + freq.analysis_count(instrumental)


def test_shanaih_and_vina_in_a_sentence():
    reading = pipeline.analyze_verse("रामेण विना सीता शनैः गच्छति").readings[0]
    kinds = {w.form: w.morph.kind for w in reading.words}
    assert kinds["विना"] == "avyaya" and kinds["शनैस्"] == "avyaya"
    assert pipeline.analyze_verse("शनैः शनैः गच्छति").status == "verified"
