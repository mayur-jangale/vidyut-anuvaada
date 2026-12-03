"""Small English morphology helpers (verbs and nouns), written for this package."""

from __future__ import annotations

_IRREGULAR: dict[str, tuple[str, str]] = {
    "go": ("went", "gone"), "say": ("said", "said"), "be": ("was", "been"), "see": ("saw", "seen"),
    "know": ("knew", "known"), "do": ("did", "done"), "give": ("gave", "given"),
    "come": ("came", "come"), "speak": ("spoke", "spoken"), "tell": ("told", "told"),
    "hear": ("heard", "heard"), "become": ("became", "become"), "run": ("ran", "run"),
    "stand": ("stood", "stood"), "think": ("thought", "thought"), "take": ("took", "taken"),
    "make": ("made", "made"), "win": ("won", "won"), "hold": ("held", "held"),
    "bear": ("bore", "borne"), "sit": ("sat", "sat"), "eat": ("ate", "eaten"),
    "drink": ("drank", "drunk"), "bring": ("brought", "brought"), "fight": ("fought", "fought"),
    "leave": ("left", "left"), "fall": ("fell", "fallen"), "rise": ("rose", "risen"),
    "kill": ("killed", "killed"), "wish": ("wished", "wished"), "find": ("found", "found"),
    "get": ("got", "got"), "send": ("sent", "sent"), "write": ("wrote", "written"),
    "lie": ("lay", "lain"), "sleep": ("slept", "slept"), "lead": ("led", "led"),
    "grow": ("grew", "grown"), "throw": ("threw", "thrown"), "cut": ("cut", "cut"),
    "put": ("put", "put"), "set": ("set", "set"), "burn": ("burned", "burned"),
    "ask": ("asked", "asked"), "choose": ("chose", "chosen"), "break": ("broke", "broken"),
    "wear": ("wore", "worn"), "keep": ("kept", "kept"), "meet": ("met", "met"),
    "swim": ("swam", "swum"), "fly": ("flew", "flown"), "beat": ("beat", "beaten"),
    "bind": ("bound", "bound"), "buy": ("bought", "bought"), "pay": ("paid", "paid"),
    "stay": ("stayed", "stayed"), "weep": ("wept", "wept"), "hide": ("hid", "hidden"), "beg": ("begged", "begged"), "extol": ("extolled", "extolled"),
    "control": ("controlled", "controlled"), "arise": ("arose", "arisen"), "slay": ("slew", "slain"),
    "begin": ("began", "begun"), "forget": ("forgot", "forgotten"), "shine": ("shone", "shone"),
    "strike": ("struck", "struck"), "swear": ("swore", "sworn"), "shake": ("shook", "shaken"),
    "drive": ("drove", "driven"), "ride": ("rode", "ridden"), "sing": ("sang", "sung"), "steal": ("stole", "stolen"),
    "tear": ("tore", "torn"), "sink": ("sank", "sunk"), "lose": ("lost", "lost"), "feel": ("felt", "felt"),
    "build": ("built", "built"), "teach": ("taught", "taught"), "seek": ("sought", "sought"),
    "catch": ("caught", "caught"), "sell": ("sold", "sold"), "bend": ("bent", "bent"), "lay": ("laid", "laid"),
    "shoot": ("shot", "shot"), "understand": ("understood", "understood"), "behold": ("beheld", "beheld"),
    "beget": ("begot", "begotten"), "draw": ("drew", "drawn"), "dwell": ("dwelt", "dwelt"), "flee": ("fled", "fled"),
    "hang": ("hung", "hung"), "overcome": ("overcame", "overcome"), "forgive": ("forgave", "forgiven"),
    "spread": ("spread", "spread"), "split": ("split", "split"), "let": ("let", "let"), "read": ("read", "read"),
    "hit": ("hit", "hit"), "cast": ("cast", "cast"), "mean": ("meant", "meant"), "spend": ("spent", "spent"), "compel": ("compelled", "compelled"),
    # head verbs of the drafted, class and Dhātupāṭha glosses that were missing (audit of every verb gloss)
    "have": ("had", "had"), "leap": ("leapt", "leapt"), "show": ("showed", "shown"), "strive": ("strove", "striven"),
    "blow": ("blew", "blown"), "cling": ("clung", "clung"), "withdraw": ("withdrew", "withdrawn"), "feed": ("fed", "fed"),
    "wake": ("woke", "woken"), "awake": ("awoke", "awoken"), "bite": ("bit", "bitten"), "hurt": ("hurt", "hurt"),
    "wet": ("wet", "wet"), "dig": ("dug", "dug"), "hew": ("hewed", "hewn"), "grind": ("ground", "ground"),
    "undertake": ("undertook", "undertaken"), "forbid": ("forbade", "forbidden"), "stick": ("stuck", "stuck"),
    "sow": ("sowed", "sown"), "stride": ("strode", "stridden"), "spring": ("sprang", "sprung"), "creep": ("crept", "crept"),
    "burst": ("burst", "burst"), "deal": ("dealt", "dealt"), "weave": ("wove", "woven"), "spit": ("spat", "spat"),
    "string": ("strung", "strung"), "bleed": ("bled", "bled"), "breed": ("bred", "bred"), "speed": ("sped", "sped"),
    "shed": ("shed", "shed"), "shut": ("shut", "shut"), "shrink": ("shrank", "shrunk"), "sting": ("stung", "stung"),
    "swing": ("swung", "swung"), "sweep": ("swept", "swept"), "swell": ("swelled", "swollen"), "kneel": ("knelt", "knelt"),
    "lend": ("lent", "lent"), "light": ("lit", "lit"), "smite": ("smote", "smitten"), "rend": ("rent", "rent"),
    "tread": ("trod", "trodden"), "thrust": ("thrust", "thrust"), "fling": ("flung", "flung"), "slide": ("slid", "slid"),
    "spin": ("spun", "spun"), "forsake": ("forsook", "forsaken"), "freeze": ("froze", "frozen"), "bid": ("bade", "bidden"),
    "befall": ("befell", "befallen"), "beseech": ("besought", "besought"), "abide": ("abode", "abode"),
    "undergo": ("underwent", "undergone"), "uphold": ("upheld", "upheld"), "withhold": ("withheld", "withheld"),
    "withstand": ("withstood", "withstood"), "overtake": ("overtook", "overtaken"), "overthrow": ("overthrew", "overthrown"),
    "foresee": ("foresaw", "foreseen"), "foretell": ("foretold", "foretold"), "mistake": ("mistook", "mistaken"),
    "partake": ("partook", "partaken"), "undo": ("undid", "undone"), "wring": ("wrung", "wrung"), "rid": ("rid", "rid"),
    "quit": ("quit", "quit"), "cost": ("cost", "cost"), "bet": ("bet", "bet"), "wed": ("wed", "wed"), "upset": ("upset", "upset"),
    "beset": ("beset", "beset"), "outshine": ("outshone", "outshone"), "mislead": ("misled", "misled"),
    "sling": ("slung", "slung"), "slit": ("slit", "slit"), "stink": ("stank", "stunk"), "cleave": ("cleft", "cleft"),
}
# past participles that are glosses in their own right ("done", "born"): never inflected again
_PARTICIPLES = (frozenset(pp for _, pp in _IRREGULAR.values() if pp not in _IRREGULAR) | {"born", "borne"}) \
    - {"found", "wound", "ground", "bound"}  # also verbs of their own ("found a city")
# verbs stressed on a final short syllable double its consonant: begetting, forgotten, admitted
_STRESSED_FINAL = frozenset({"begin", "beget", "forget", "regret", "admit", "commit", "permit", "omit", "submit", "emit",
                             "transmit", "remit", "occur", "refer", "prefer", "confer", "defer", "deter", "incur",
                             "recur", "expel", "repel", "propel", "dispel", "excel", "rebel", "compel", "control",
                             "extol", "patrol", "abhor", "equip", "acquit", "upset", "befit", "forbid", "allot", "impel",
                             "outrun", "overrun", "beset", "abet"})
_NOT_DOUBLED = frozenset({"visit", "enter", "open", "edit", "exit"})
_PLURALS = {"man": "men", "woman": "women", "child": "children", "foot": "feet", "tooth": "teeth",
            "mouse": "mice", "person": "people", "ox": "oxen", "wife": "wives", "life": "lives",
            "knife": "knives", "leaf": "leaves", "wolf": "wolves", "deer": "deer", "sheep": "sheep", "people": "people", "fish": "fish",
            "folk": "folk", "cattle": "cattle", "police": "police"}
_VOWELS = "aeiou"
# whole words in -man whose plural is -mans: English words that are no compound of "man", and Sanskrit stems
# left in transliteration (a stem with a diacritic, pāpātman, never counts as English)
_MAN_NOT_MEN = frozenset({"human", "inhuman", "superhuman", "shaman", "talisman", "caiman", "ottoman", "german",
                          "brahman", "atman", "karman", "dharman", "marman", "bhasman", "vesman", "asman", "sarman",
                          "varman", "naman", "dhaman", "saman", "loman", "animan", "laghiman", "gariman", "mahiman",
                          "paramatman", "mahatman", "papatman", "aryaman", "hanuman"})
_MAN_FIRST = frozenset({"horse", "fisher", "noble", "gentle", "chair", "boat", "ferry", "watch", "work", "fire", "sea",
                        "free", "foot", "post", "country", "bow", "spear", "wood", "door", "plough", "chariot", "sales",
                        "herd", "fore", "every", "chess", "elder", "head", "sword", "hang", "show", "mad", "wise",
                        "washer", "stable", "infantry", "milk", "police", "middle", "camel", "elephant", "cattle",
                        "lay", "hench", "yeo", "alder", "council"})


_PARTICLES = {"into", "to", "about", "on", "off", "up", "out", "over", "away", "down", "back", "with", "for", "of",
              "at", "from", "in", "around", "through", "along", "after", "together", "forth", "apart", "across",
              "toward", "towards", "against", "upon", "by", "between", "among", "beyond", "within", "without"}


def _split(phrase: str) -> tuple[str, str, str]:
    """(words before, the word that inflects, words after): the last word, or the word before the
    first particle of a phrasal verb or "X of Y" phrase ("dive into" -> inflect "dive")."""
    words = phrase.split(" ")
    for k in range(1, len(words)):
        if words[k] in _PARTICLES:
            return " ".join(words[:k - 1]) + (" " if k > 1 else ""), words[k - 1], " " + " ".join(words[k:])
    return " ".join(words[:-1]) + (" " if len(words) > 1 else ""), words[-1], ""


def _head(phrase: str) -> tuple[str, str]:
    """(everything before the last word, last word) of a multi-word phrase."""
    head, _, last = phrase.rpartition(" ")
    return (head + " " if head else ""), last


_LEADING = frozenset({"not", "well", "again", "also", "thus"})
_NOT_A_VERB = frozenset({"a", "an", "the", "various", "some", "any", "all", "no"})
# words in -ly that are verbs or nouns, not leading adverbs: "apply ointment", "sally forth", "assembly ..."
_LY_WORDS = frozenset({"apply", "reply", "supply", "multiply", "imply", "comply", "rally", "sally", "tally", "dally",
                       "bully", "ally", "rely", "assembly", "family", "belly", "folly", "jelly", "lily"})


def _verb_split(phrase: str) -> tuple[str, str, str]:
    """(words before, the verb, words after) of a verb gloss: the verb is its first word after leading adverbs
    ("make known" -> "made known", "be angry" -> "was angry", "laugh aloud" -> "laughing aloud")."""
    words = phrase.split(" ")
    k = 0
    while k < len(words) - 1 and (words[k] in _LEADING or (words[k].endswith("ly") and len(words[k]) > 4
                                                            and words[k] not in _LY_WORDS)):
        k += 1
    if words[k] in _NOT_A_VERB:  # not a verb phrase at all ("a part"): its last word, as before
        return _split(phrase)
    before = " ".join(words[:k]) + (" " if k else "")
    return before, words[k], "".join(" " + w for w in words[k + 1:])


def is_participle(word: str) -> bool:
    """True for a word that is already a past participle ("done", "born", "bewildered"), not a bare verb."""
    if word in _IRREGULAR:
        return False
    return word in _PARTICIPLES or (word.endswith("ed") and len(word) > 4 and not word.endswith("eed"))


def _doubles(v: str) -> bool:
    if v in _STRESSED_FINAL:
        return True
    return (len(v) >= 3 and v[-1] not in _VOWELS + "wxyh" and v[-2] in _VOWELS
            and v[-3] not in _VOWELS and len(v) <= 4 and v not in _NOT_DOUBLED)


def _ed(v: str) -> str:
    if is_participle(v):  # already a participle: "bewildered", "done" (but "proceed" is a verb)
        return v
    if v.endswith("e"):
        return v + "d"
    if v.endswith("y") and len(v) > 1 and v[-2] not in _VOWELS:
        return v[:-1] + "ied"
    if _doubles(v):
        return v + v[-1] + "ed"
    return v + "ed"


_ING_KEEP = {"bring", "sing", "ring", "swing", "cling", "fling", "string", "spring", "hang", "king"}


def base(verb: str) -> str:
    """Bare verb from a gloss that is already an -ing form ("seeing" -> "see", "going out" -> "go out")."""
    pre, v, post = _verb_split(verb)
    if not v.endswith("ing") or len(v) < 5 or v in _ING_KEEP or v in _IRREGULAR:
        return verb
    stem = v[:-3]
    if len(stem) > 2 and stem[-1] == stem[-2] and stem[-1] not in "lsfz" + _VOWELS:
        stem = stem[:-1]
    elif stem[-1] in "vcz" or (stem[-1] == "s" and not stem.endswith("ss")) or \
            (stem.endswith("ng") and stem not in _IRREGULAR):
        stem += "e"
    return pre + stem + post


def past(verb: str) -> str:
    pre, v, post = _verb_split(base(verb))
    return pre + (_IRREGULAR[v][0] if v in _IRREGULAR else _ed(v)) + post


_COPULAS = ("be", "become")


def participle(verb: str) -> str:
    """Past participle of a bare verb. A gloss "be X" / "become X" names the state X, which is its participle:
    "be bewildered" -> "bewildered", "be angry" -> "angry", "become famous" -> "famous"."""
    verb = base(verb)
    first, _, rest = verb.partition(" ")
    if first in _COPULAS and rest:
        return rest
    pre, v, post = _verb_split(verb)
    return pre + (_IRREGULAR[v][1] if v in _IRREGULAR else _ed(v)) + post


def perfect(verb: str, bare: bool = False) -> str:
    """The absolutive's English: "having gone"; "having been angry" for a "be X" gloss. ``bare`` drops "having"
    (the second of two joined absolutives: "having said X and released Y")."""
    verb = base(verb)
    first, _, rest = verb.partition(" ")
    if first == "be" and rest:
        text = "been " + rest
    else:
        pre, v, post = _verb_split(verb)
        text = pre + (_IRREGULAR[v][1] if v in _IRREGULAR else _ed(v)) + post
    return text if bare else "having " + text


def third_singular(verb: str) -> str:
    pre, v, post = _verb_split(base(verb))
    irregular = {"be": "is", "have": "has", "do": "does", "go": "goes"}
    if v in irregular:
        return pre + irregular[v] + post
    if v.endswith(("s", "x", "z", "ch", "sh", "o")):
        return pre + v + "es" + post
    if v.endswith("y") and len(v) > 1 and v[-2] not in _VOWELS:
        return pre + v[:-1] + "ies" + post
    return pre + v + "s" + post


def _english_man(n: str) -> bool:
    """An English compound in -man or -woman (kinsman, boatman, kinswoman, noblewoman), not a Sanskrit stem left
    in transliteration (karman, dharman, ātman, brahman), whose plural is -mans. The exclusions are whole words:
    boatman is not ātman."""
    if not n.endswith("man") or len(n) <= 4 or n in _MAN_NOT_MEN or not n.isascii() or not n.islower():
        return False
    first = n[:-5] if n.endswith("woman") else n[:-3]
    return first.endswith("s") or first in _MAN_FIRST


def plural(noun: str) -> str:
    pre, n, post = _split(noun)
    if post:
        return pre + plural(n) + post
    if n in _PLURALS:
        return pre + _PLURALS[n]
    if _english_man(n):
        return pre + n[:-3] + "men"  # kinsman -> kinsmen, horseman -> horsemen
    if n.endswith(("s", "x", "z", "ch", "sh")):
        return pre + n + "es"
    if n.endswith("y") and len(n) > 1 and n[-2] not in _VOWELS:
        return pre + n[:-1] + "ies"
    return pre + n + "s"


def present_participle(verb: str) -> str:
    pre, v, post = _verb_split(base(verb))
    if v == "be":
        return pre + "being" + post
    if v.endswith("ie"):
        return pre + v[:-2] + "ying" + post
    if v.endswith("e") and not v.endswith(("ee", "ye")):
        return pre + v[:-1] + "ing" + post
    return pre + (v + v[-1] if _doubles(v) else v) + "ing" + post


# pronouns: lemma -> (singular forms, plural forms), each (nominative, accusative, genitive)
_PRON = {
    "अस्मद्": (("I", "me", "my"), ("we", "us", "our")),
    "युष्मद्": (("you", "you", "your"), ("you", "you", "your")),
    "किम्": (("who", "whom", "whose"), ("who", "whom", "whose")),
    "क": (("who", "whom", "whose"), ("who", "whom", "whose")),
    "यद्": (("who", "whom", "whose"), ("who", "whom", "whose")),
}
_THIRD = {
    "पुंलिङ्ग": ("he", "him", "his"), "स्त्रीलिङ्ग": ("she", "her", "her"),
    "नपुंसकलिङ्ग": ("it", "it", "its"),
}
_DEMONSTRATIVE = {"तद्": ("that", "those"), "एतद्": ("this", "these"), "इदम्": ("this", "these"),
                  "अदस्": ("that", "those"), "किम्": ("which", "which"), "क": ("which", "which"),
                  "यद्": ("which", "which")}
_CASES = {"प्रथमा": 0, "सम्बोधन": 0, "षष्ठी": 2}


_ALIAS = {"अहम्": "अस्मद्", "मद्": "अस्मद्", "मा": "अस्मद्", "अस्मत्": "अस्मद्", "वयम्": "अस्मद्",
          "त्वम्": "युष्मद्", "त्वद्": "युष्मद्", "त्वा": "युष्मद्", "यूयम्": "युष्मद्", "भवत्": "युष्मद्",
          "सः": "तद्", "तत्": "तद्", "एषः": "एतद्", "कः": "किम्", "यः": "यद्", "अयम्": "इदम्"}


def is_pronoun(lemma: str) -> bool:
    lemma = _ALIAS.get(lemma, lemma)
    return lemma in _PRON or lemma in _THIRD_LEMMAS or lemma in _DEMONSTRATIVE


_THIRD_LEMMAS = {"तद्", "एतद्", "इदम्", "अदस्", "एनद्"}  # एनद्: इदम् / एतद् spoken of again (2.4.34)


def pronoun(lemma: str, linga: str | None, vacana: str | None, vibhakti: str | None,
            demonstrative: bool = False, force_acc: bool = False) -> str | None:
    """English pronoun for a Sanskrit pronoun form, or None when the lemma is not a pronoun."""
    lemma = _ALIAS.get(lemma, lemma)
    plural_ = vacana == "बहुवचन"
    dual = vacana == "द्विवचन"
    if demonstrative and lemma in _DEMONSTRATIVE:
        return _DEMONSTRATIVE[lemma][1 if plural_ else 0]
    idx = 1 if force_acc else _CASES.get(vibhakti or "", 1)
    if lemma in _PRON and not (lemma in ("किम्", "क", "यद्") and linga == "नपुंसकलिङ्ग" and idx != 2):  # "in what"
        forms = _PRON[lemma][1 if (plural_ or dual) else 0]
        text = forms[idx]
        return text + " two" if dual and idx != 2 else text
    if lemma in ("किम्", "क", "यद्"):
        return "what" if lemma != "यद्" else "which"
    personal = lemma == "एनद्" or (lemma in ("एतद्", "इदम्", "अदस्") and idx != 0
                                   and linga in ("पुंलिङ्ग", "स्त्रीलिङ्ग"))  # "told him", not "told to this"
    if lemma == "तद्" or personal:
        if plural_ or dual:
            return ("they", "them", "their")[idx]
        return _THIRD.get(linga or "", _THIRD["पुंलिङ्ग"])[idx]
    if lemma in ("एतद्", "इदम्", "अदस्"):
        return _DEMONSTRATIVE[lemma][1 if plural_ else 0]
    return None


def supplied_subject(purusha: str | None, vacana: str | None, accusative: bool = False) -> str:
    """Bracketed subject pronoun for a verb with no expressed agent."""
    plural_ = vacana in ("बहुवचन", "द्विवचन")
    if purusha == "उत्तमपुरुष":
        w = ("us" if accusative else "we") if plural_ else ("me" if accusative else "I")
    elif purusha == "मध्यमपुरुष":
        w = "you"
    else:
        w = ("them" if accusative else "they") if plural_ else ("him" if accusative else "he")
    return f"[{w}]"


_AGENT = {"protect": "protector", "act": "actor", "create": "creator", "govern": "governor",
          "direct": "director", "instruct": "instructor", "conduct": "conductor", "rule": "ruler"}


def agent(verb: str) -> str:
    """Agent noun of a verb gloss ("protect" -> "protector", "teach" -> "teacher")."""
    pre, v = _head(base(verb))
    if v in _AGENT:
        return pre + _AGENT[v]
    if v.endswith("e"):
        return pre + v + "r"
    if v.endswith("y") and len(v) > 1 and v[-2] not in _VOWELS:
        return pre + v[:-1] + "ier"
    return pre + (v + v[-1] if _doubles(v) else v) + "er"


_PARTICIPLE_TABLE = {"listen": "heard", "hear": "heard", "see": "seen", "tell": "told", "know": "known",
                     "say": "said", "speak": "spoken", "tell of": "told", "sleep": "sleeping", "fear": "afraid",
                     "die": "dead"}
# intransitive verbs whose past participle is no adjective: the क्त of their root is a state that still holds
# ("a blazing eye", "the standing hero"), not "blazed", "stood"
_STATE_ING = frozenset({"blaze", "shine", "roar", "tremble", "weep", "laugh", "stand", "sit", "dwell", "lie",
                        "wander", "glitter", "smile", "flow", "sparkle", "glow", "resound", "live", "exist",
                        "remain", "stay", "abide", "rest", "float", "thrive", "prosper", "flourish", "bloom",
                        "blossom", "depend", "flash", "quiver"})


def krt_form(krt: str | None, g: str) -> str:
    """English for a krdanta suffix applied to a verb gloss."""
    if krt == "क्त":
        if base(g).split(" ")[0] in _STATE_ING:
            return present_participle(g)
        return _PARTICIPLE_TABLE.get(base(g), participle(g))
    if krt == "क्तवतु":
        return past(g)
    if krt in ("शतृ", "शानच्"):
        return present_participle(g)
    if krt in ("तृच्", "तृन्", "तृ"):
        return agent(g)
    if krt in ("तव्य", "अनीयर्", "यत्", "ण्यत्", "क्यप्"):
        return "to be " + participle(g)
    if krt in ("क्वसु", "कानच्", "क्त्वा", "ल्यप्"):
        return perfect(g)
    if krt == "तुमुन्":
        return "to " + g
    return g
