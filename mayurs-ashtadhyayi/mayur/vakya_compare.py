"""The standard of comparison among the indeclinables (part of mayur.vakya_avyaya, run by its ``settle``).

A तसिल् ablative of a pronoun (5.3.7 पञ्चम्यास्तसिल्: अतस् "than this") before a comparative is what the
comparative is measured against (2.3.42 पञ्चमी विभक्ते); अतस् before a word of difference likewise (2.3.29). The
comparative is known by its suffix (5.3.57), not by the spelling of its stem.
"""

from __future__ import annotations

from typing import Optional

from mayur.model import Morph, Word
from mayur.shabdabodha import lemma_class

# तसिल् ablatives of pronouns (5.3.7 पञ्चम्यास्तसिल्): अतस् 'than this, after this', इतस्, ततस्, यतस्, कुतस्
ABLATIVE_ADVERB = {"अतस्", "इतस्", "ततस्", "यतस्", "कुतस्"}
STANDARD = {"अतस्"}  # with a word of difference too (न अतः परम्); the others read "then, hence, whence" there
# words that take the ablative of what they are compared with or differ from: अन्य, इतर, ऋते, आरात् and the
# words of direction and time (2.3.29 अन्यारादितरर्तेदिक्छब्दाञ्चूत्तरपदाजाहियुक्ते), and the distinguished
# (2.3.42 पञ्चमी विभक्ते); comparatives by suffix (5.3.57 तरप्, ईयसुन्). ईयसुन् on a substituted base: श्रेयस्
# (5.3.60 प्रशस्यस्य श्रः), ज्यायस् (5.3.61-62), कनीयस् (5.3.64 युवाल्पयोः कनन्यतरस्याम्); प्रेयस् (6.4.157
# प्रियस्थिर…: प्र for प्रिय) and भूयस् (6.4.158 बहोर्लोपो भू च बहोः) by substitutions of the aṅga
IRREGULAR_COMPARATIVE = {"श्रेयस्", "ज्यायस्", "भूयस्", "प्रेयस्", "कनीयस्"}
DIFFERENCE = {"अन्य", "इतर", "ऋते", "आरात्", "पूर्व", "पर", "अपर", "उत्तर", "दक्षिण", "अवर", "विशिष्ट",
              "भिन्न", "अधिक"} | IRREGULAR_COMPARATIVE


def compared_head(words: list[Word], i: int) -> Optional[int]:
    """न अतः पुण्यतरम् दानम्, वीर्याणि अतः परम्: a तसिल् ablative right before a comparative is the standard of
    comparison of that word (2.3.42), not an adverb of the verb; अतस् also before a word of difference (2.3.29).
    ततस्, इतस्, यतस्, कुतस् before a word of difference are the narrative "then, hence" (ततः अपरे दानवाः, ततः
    पूर्वाम् दिशम्)."""
    j = i + 1
    if words[i].form not in ABLATIVE_ADVERB or j >= len(words) or words[j].line != words[i].line \
            or words[j].in_compound or words[j].morph is None or words[j].morph.kind != "subanta":
        return None
    m = words[j].morph
    differs = words[i].form in STANDARD and bool({m.lemma, m.stem} & DIFFERENCE)
    return j if comparative(m) or differs else None


def comparative(m: Morph) -> bool:
    """A comparative by its suffix (5.3.57 द्विवचनविभज्योपपदे तरबीयसुनौ): a stem in ईयस् (ईयसुन्: गरीयस्,
    लघीयस्; on a substituted base, IRREGULAR_COMPARATIVE: श्रेयस्, भूयस् …), or one that vidyut derives as base +
    तरप् where the base is a word of quality (an adjective: पुण्यतर, बलवत्तर), not निरुत्तर, अनन्तर, अन्तर (no base),
    अश्वतर (a noun)."""
    from mayur import bridge

    stem = m.stem or m.lemma
    if stem.endswith(("ईयस्", "ीयस्")) or stem in IRREGULAR_COMPARATIVE or m.lemma in IRREGULAR_COMPARATIVE:
        return True
    base = stem[: -len("तर")] if stem.endswith("तर") else ""
    if not base or lemma_class(base) != "adjective" or not m.linga:
        return False
    return any(d.text == m.form for pada, _ in bridge.subanta_paradigm(base, m.linga, taddhita="तरप्")
               for d in bridge.derive(pada))
