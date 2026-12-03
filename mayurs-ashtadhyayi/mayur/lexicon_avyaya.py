"""Indeclinables the kosha does not list: शनैस्, सहसा, विना, त्रिधा, विशेषेण …

Each is an indeclinable by a rule or by the dictionary: the स्वरादि list (1.1.37 स्वरादिनिपातमव्ययम्,
as vidyut has it), a taddhita that forms no full paradigm (1.1.38 तद्धितश्चासर्वविभक्तिः: -धा by 5.3.42
संख्याया विधार्थे धा), or a case form fixed as an indeclinable (विभक्तिप्रतिरूपक निपात, listed as an
indeclinable by the corpus dictionary). Every one is used as an adverb in most of its corpus occurrences.
The form is derived by vidyut as an indeclinable (2.4.82 अव्ययादाप्सुपः), as a kosha-listed one is.

Not here: neuter accusatives used as adverbs (भृशम्, सततम्, शीघ्रम्): grammar sees the accusative of the
adjective (क्रियाविशेषण), and the sentence layer reads them as adverbs. Bound forms the corpus writes
apart (वत्, कु) are not words. All strings Devanagari.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Optional

from mayur.model import Morph

SVARADI = "1.1.37 स्वरादिनिपातमव्ययम् (vidyut's स्वरादि list)"
DICTIONARY = "a case form fixed as an indeclinable (विभक्तिप्रतिरूपक), listed as such by the corpus dictionary"
# form -> basis of its being an indeclinable
TABLE: dict[str, str] = {
    "शनैस्": SVARADI, "सहसा": SVARADI, "विना": SVARADI, "चिराय": SVARADI, "चिरस्य": SVARADI,
    "त्रिधा": "1.1.38 तद्धितश्चासर्वविभक्तिः: -धा by 5.3.42 संख्याया विधार्थे धा",
    "समन्तात्": DICTIONARY, "विशेषेण": DICTIONARY, "यथाशक्त्या": DICTIONARY,
    "कतिचिद्": "कति + the particle चिद् (indefinite), listed as an indeclinable by the corpus dictionary",
    "जातुचित्": "जातु + the particle चित्, listed as an indeclinable by the corpus dictionary",
    "तदनु": "तद् + अनु, listed as an indeclinable by the corpus dictionary",
}
# Not in any dictionary of ours: labelled, never verified.
LABELLED: dict[str, str] = {
    "भोस्": "the vocative particle named in 8.3.17 भोभगोअघोअपूर्वस्य योऽशि; no dictionary of ours lists it, so it is "
            "labelled, not derived",
}


@lru_cache(maxsize=64)
def _handle(form: str) -> Optional[object]:
    """vidyut's indeclinable pada for ``form``; None if vidyut rejects it."""
    from vidyut.prakriya import Pada, Pratipadika

    from mayur import lipi

    try:
        return Pada.make_avyaya(Pratipadika.basic(lipi.to_code(form), is_avyaya=True))
    except Exception:  # noqa: BLE001 - vidyut raises plain exceptions for input it does not accept
        return None


def listed(form: str) -> bool:
    """``form`` is one of the indeclinables of this module."""
    return form in TABLE or form in LABELLED


def indeclinables(form: str) -> tuple[Morph, ...]:
    """The indeclinable reading of ``form`` if it is in the table; () otherwise."""
    if form in LABELLED:
        return (Morph(form=form, lemma=form, kind="avyaya", source="special", quality=3,
                      handle=("special", LABELLED[form])),)
    if form not in TABLE:
        return ()
    handle = _handle(form)
    if handle is None:
        return ()
    return (Morph(form=form, lemma=form, kind="avyaya", source="dictionary", quality=3, handle=handle),)
