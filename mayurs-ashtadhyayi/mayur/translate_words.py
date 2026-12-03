"""Small word-level facts used by the template renderer (pure, English side only)."""

from __future__ import annotations

import re

MOTION = frozenset({"go", "come", "return", "travel", "walk", "run", "flee", "hasten", "proceed", "fly", "march",
                    "depart", "wander", "roam", "set out", "retire", "enter into"})
WITH_WORDS = frozenset({"with", "without", "together with", "along with", "except", "besides", "beyond"})
_LATIN = re.compile(r"^[A-Z][a-z]+(?:a|us|um|is|ia|ium|ea|ex|on|ii|ae) [A-Za-z]+(?: [A-Z][\w.]*)?$")
_LATIN_MARKS = ("Linn", "Roxb", "Willd", "Hemandifolia", "Sp.", "L.)")
_QUESTION = frozenset({"किम्", "क", "कः", "कस्"})

ADJ_FIRST = {"great", "good", "firm", "long", "big", "small", "excellent", "best", "white", "black",
              "red", "very", "many", "beautiful", "noble", "mighty", "strong", "high", "broad", "large",
              "yellow", "golden", "dear", "brave", "swift", "bright", "fierce", "pure", "dark", "blue", "fair", "wise",
              "handsome", "sweet", "tender", "lovely", "terrible", "heroic", "radiant"}
# final member of a compound -> (English head placed before its members, joiner, plural members)
FINAL = {
    "निरत": ("devoted to", " and ", False), "रत": ("delighted in", " and ", False),
    "वर": ("best of", " and ", True), "पुंगव": ("best of", " and ", True), "श्रेष्ठ": ("best of", " and ", True),
    "उत्तम": ("best of", " and ", True), "सम्पन्न": ("endowed with", " and ", False),
    "संपन्न": ("endowed with", " and ", False), "युक्त": ("endowed with", " and ", False),
    "उपेत": ("endowed with", " and ", False), "वर्धन": ("increaser of", " and ", False),
    "सदृश": ("like", " and ", False), "सम": ("equal to", " and ", False),
    "प्रभव": ("born of", "-", False), "तुल्य": ("equal to", " and ", False),
    "समन्वित": ("accompanied by", " and ", False), "सहित": ("together with", " and ", False),
    "निभ": ("like", " and ", False), "संनिभ": ("like", " and ", False), "सन्निभ": ("like", " and ", False),
    "उपम": ("like", " and ", False), "आकार": ("like", " and ", False), "प्रख्य": ("like", " and ", False),
    "अर्थ": ("for the sake of", "-", False), "हीन": ("devoid of", " and ", False),
    "विहीन": ("devoid of", " and ", False), "मय": ("full of", " and ", False),
    # बहुव्रीहि finals "having X as the highest goal / as the head / as what goes before" (BV_HEADS_ALWAYS)
    "परायण": ("devoted to", " and ", False), "पूर्वक": ("preceded by", " and ", False),
}
PAIRED = {"arm", "eye", "hand", "shoulder", "ear", "foot", "tooth", "leg", "thigh", "cheek"}
# a बहुव्रीहि ending in one of these reads "X-Y-ed" (lotus-eyed); in the hand, what is held: "with weapon in hand"
PARTS_ED = PAIRED | {"face", "mouth", "navel", "neck", "head", "heart", "tongue", "hair", "nose", "chest", "belly",
                    "color", "colour"}
HELD_PARTS = frozenset({"hand"})
# a verb whose sense follows its argument: (root, role of an argument) -> English; यच्छति with a receiver in the
# dative "gives" (not "restrains"), तरति with the water in the locative "swims" (not "crosses")
VERB_SENSES = {("यम्", "सम्प्रदान"): "give", ("तॄ", "अधिकरण"): "swim"}
# a noun gloss that a verb of the listed kind turns into another sense: one enters a mouth, not a face
NOUN_BY_VERB = {"face": (frozenset({"enter", "eat", "drink", "put", "fall", "throw", "seize", "devour", "swallow"}),
                         "mouth")}
# a determinative compound ending in one of these names the kind: "mango tree", not "tree of mango"
KIND_HEADS = frozenset({"tree"})
# a participle used as a noun: (lemma, suffix) -> (noun, verbs in whose clause it has that sense; None = any)
KRT_NOUNS = {("गा", "क्त"): ("song", None),
             ("संस्कृ", "क्त"): ("Sanskrit", frozenset({"read", "speak", "study", "learn", "say", "write", "teach",
                                                       "understand", "know", "recite"}))}
# an adjective of possession standing for a person: gloss -> noun supplied (masculine, feminine, neuter), e.g. मामकाः
POSSESSIVES = frozenset({"my", "our", "your", "his", "her", "their"})
POSSESSED = ("man", "woman", "thing")
BODY_PARTS = frozenset({"hand", "foot", "eye", "ear", "head", "arm", "tongue", "tooth", "leg", "finger", "shoulder"})



ADJ_ENDINGS = ("ed", "ful", "ous", "ive", "less", "ish", "like")

TIME_PHRASES = {"morning": "in the morning", "evening": "in the evening", "night": "at night", "noon": "at noon",
                "dawn": "at dawn", "midday": "at midday", "midnight": "at midnight"}
TO_OBJECT = frozenset({"say", "speak", "bow", "talk"})  # take their person with "to" in English
WITH_LEMMAS = frozenset({"सह", "सार्धम्", "साकम्", "विना", "समम्"})
ADJ_SENSE = {"Krishna": "black", "Kṛṣṇa": "black"}  # a name-gloss that is the colour when it is a predicate of a common noun

TITLE_NOUNS = frozenset({"king", "sage", "hero", "monkey", "demon", "vulture", "lord", "brahmin", "ascetic", "son",
                         "bull", "tiger", "elephant", "bird", "prince", "warrior", "god", "queen", "daughter", "brother",
                         "friend", "wife", "husband", "rākṣasa", "emperor", "chief", "leader", "ruler", "deity", "child"})
PERSON_NOUNS = frozenset({"father", "mother", "son", "daughter", "brother", "sister", "wife", "husband", "friend", "king",
                          "sage", "teacher", "master", "lord", "queen", "prince", "grandfather", "uncle", "elder", "guru",
                          "brahmin", "hero", "enemy", "ancestor", "people", "man", "woman", "boy", "girl", "child"})
SUBORDINATORS = frozenset({"when", "as", "if", "while", "where", "since", "because", "although", "whenever"})
CORRELATIVES = frozenset({"then", "so", "thus", "there", "therefore"})
SAYING = frozenset({"say", "speak", "tell", "reply", "answer", "ask", "declare", "utter", "call", "announce"})
PLACE_ADVERBS = frozenset({"there", "here", "everywhere", "elsewhere", "hither", "thither"})
ON_NOUNS = frozenset({"bank", "shore", "top", "surface", "peak", "summit", "ground", "roof", "hill", "mountain"})
NOMINAL_SUFFIXES = {"ness": "ness", "hood": "hood", "ship": "ship"}  # तद्धित -ता / -त्व / -त्वम्
# adverbs not made by adding -ly: the e dropped (true, due), -ll + y (full, dull, shrill), or a word of its own
_ADVERB_IRREGULAR = {"whole": "wholly", "good": "well", "public": "publicly", "true": "truly", "untrue": "untruly",
                     "due": "duly", "undue": "unduly", "full": "fully", "dull": "dully", "shrill": "shrilly"}


def adverb(adjective: str) -> str:
    """quick -> quickly, happy -> happily, gentle -> gently, unique -> uniquely; full -> fully, true -> truly by the
    table; any other word in -ll is already its own adverb (well, still, all, small), never "welly"; a word already
    in -ly stays."""
    if adjective.endswith("ly") or " " in adjective:
        return adjective
    if adjective in _ADVERB_IRREGULAR:
        return _ADVERB_IRREGULAR[adjective]
    if adjective.endswith("ll"):
        return adjective
    if adjective.endswith("y"):
        return adjective[:-1] + "ily"
    return adjective[:-1] + "y" if adjective.endswith("le") else adjective + "ly"


def is_latin_binomial(gloss: str) -> bool:
    """A botanical or zoological name ("Bombax ceiba Linn") is not an English meaning."""
    return bool(gloss) and (any(m in gloss for m in _LATIN_MARKS) or bool(_LATIN.match(gloss)))


def is_motion(verb_gloss: str) -> bool:
    words = verb_gloss.lower().split()
    return bool(words) and (words[0] in MOTION or " ".join(words[:2]) in MOTION)


def is_question_lemma(lemma: str) -> bool:
    return lemma in _QUESTION


def name_plural(gloss: str) -> str:
    """Plural of a capitalised name or people-name: Pāṇḍava -> Pāṇḍavas (never doubled)."""
    return gloss if gloss.endswith("s") else gloss + "s"
