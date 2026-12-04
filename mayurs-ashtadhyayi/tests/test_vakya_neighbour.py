"""A leftover accusative beside an object qualifies it only if the two can agree and the verb takes one कर्म."""

import pytest

from mayur import pipeline


def _links(text):
    return {w.form: (w.role, w.head) for w in pipeline.analyze_verse(text).readings[0].words}


@pytest.mark.parametrize("text, first, second", [
    ("रामः सीतां वनं दर्शयामास", "सीताम्", "वनम्"),      # causative of seeing (1.4.52)
    ("गुरुः शिष्यं शास्त्रं बोधयति", "शिष्यम्", "शास्त्रम्"),  # causative of knowing
    ("कन्यां गृहं गमयति", "कन्याम्", "गृहम्"),          # causative of going
    ("राजा पुत्रं राज्यं प्रापयत्", "पुत्रम्", "राज्यम्"),
    ("रामः सीतां वाक्यमुवाच", "सीताम्", "वाक्यम्"),      # वच् for ब्रू (2.4.53), द्विकर्मक (1.4.51)
])
def test_both_objects_of_a_two_object_verb(text, first, second):
    links = _links(text)
    assert links[first][0] == "कर्म" and links[second][0] == "कर्म"
    assert links[first][1] == links[second][1]


def test_an_adjective_that_cannot_agree_is_an_adverb():
    """मधुरम् has no feminine reading: it cannot qualify सीताम्, so it qualifies the action."""
    assert _links("रामः सीतां मधुरं वदति")["मधुरम्"][0] == "अव्यय"


@pytest.mark.parametrize("text, pronoun, noun", [
    ("वृत्तान्तं सर्वमाचख्यौ", "सर्वम्", "वृत्तान्तम्"),
    ("इदमर्घ्यं प्रतिगृहाण", "इदम्", "अर्घ्यम्"),
])
def test_a_pronoun_qualifies_its_neighbour(text, pronoun, noun):
    links = _links(text)
    words = list(links)
    assert links[pronoun] == ("विशेषण", words.index(noun))
