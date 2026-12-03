"""How the members of a compound are related, read off its analysis for the English renderer.

A तत्पुरुष is named by the case its first member takes in the vigraha (2.1.24-48: द्वितीया श्रित..., तृतीया
तत्कृत..., चतुर्थी तदर्थ..., पञ्चमी भयेन, षष्ठी 2.2.8, सप्तमी शौण्डैः). ``Compound.vigraha`` writes that case:
the members before the final stand there as padas, so each pada's case and number are found by generating
the member's paradigm (vidyut) and matching the pada (or the end of a pada that joins several members).
Where the vigraha gives nothing, the type rule cited in ``Compound.basis`` names the case.

The members before the final are cut into segments, one per pada: members that share a pada form a compound
of their own, whose type a note in parentheses names (द्वन्द्व, कर्मधारय, द्विगु; a च inside it is a द्वन्द्व).
Neighbouring segments in the same case and number agree: joined by च they are coordinated, else the first
qualifies the next."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional

from .model import Compound, Word

NOM, ACC, INS, DAT, ABL, GEN, LOC = "प्रथमा", "द्वितीया", "तृतीया", "चतुर्थी", "पञ्चमी", "षष्ठी", "सप्तमी"
SG, DU, PL = "एकवचन", "द्विवचन", "बहुवचन"
GENDERS = ("पुंलिङ्ग", "नपुंसकलिङ्ग", "स्त्रीलिङ्ग")
# where one pada serves two cases, the relation a तत्पुरुष has more often (2.2.8 षष्ठी is the general rule)
_PREFER = (GEN, INS, LOC, ACC, ABL, DAT, NOM)
_NUMBERS = (SG, PL, DU)
_CODES = {"2.1.24": ACC, "2.1.30": INS, "2.1.31": INS, "2.1.32": INS, "2.1.36": DAT, "2.1.37": ABL,
          "2.1.40": LOC, "2.2.8": GEN}
_PARTICLES = frozenset({"च", "इति", "इव", "सह"})
_SPLIT = re.compile(r"[\s,;।]+")
_INNER = {"द्वन्द्व": "dv", "कर्मधारय": "kd", "द्विगु": "kd", "अव्ययीभाव": "avy", "बहुव्रीहि": "bv"}
_ITEM = re.compile(r"\(([^)]*)\)|([^\s,;।()]+)")
_VOWELS = frozenset("अआइईउऊऋॠऌएऐओऔ")

Hit = tuple[str, str]  # (case, number)


@dataclass(frozen=True)
class Segment:
    members: tuple[int, ...]  # indices into the reading, in order
    hit: Optional[Hit]  # case and number of the pada they stand in, None when not found
    note: str = ""  # type of the members joined in that pada: 'dv' | 'kd' | 'avy' | 'bv' | ''


def _norm(token: str) -> str:
    """A vigraha pada in its dictionary spelling: final anusvara as म्, a joined च (पुत्राश्च) taken off."""
    token = token.strip("“”\"'.")
    if token.endswith("श्च") and len(token) > 3:
        return token[:-3] + "ः"
    return token[:-1] + "म्" if token.endswith("ं") else token


def _outside(vigraha: str) -> str:
    return re.sub(r"\([^)]*\)", " ", vigraha or "")


def items(vigraha: str) -> list[tuple[str, str]]:
    """(pada, note) for the padas of a vigraha, without punctuation and the particles; a note in
    parentheses belongs to the pada before it ("आकण्ठं (अव्ययीभाव)")."""
    out: list[tuple[str, str]] = []
    for m in _ITEM.finditer(vigraha or ""):
        if m.group(1) is not None:
            if out:
                out[-1] = (out[-1][0], (out[-1][1] + " " + m.group(1)).strip())
            continue
        t = _norm(m.group(2))
        if t and t not in _PARTICLES:
            out.append((t, ""))
    return out


def padas(vigraha: str) -> list[str]:
    """The padas of a vigraha without its notes in parentheses, punctuation and the particles."""
    return [t for t, _ in items(vigraha)]


def note_type(note: str) -> str:
    """The type a note names: द्वन्द्व (or a च inside it) 'dv', कर्मधारय / द्विगु 'kd', अव्ययीभाव 'avy'."""
    for name, kind in _INNER.items():
        if name in note:
            return kind
    return "dv" if "च" in _SPLIT.split(note) else ""


def has_pada(vigraha: str, word: str) -> bool:
    """``word`` (इव, च) stands in the vigraha outside its notes; च also when joined (पुत्राश्च)."""
    raw = [x for x in _SPLIT.split(_outside(vigraha)) if x]
    return word in raw or (word == "च" and any(x.endswith("श्च") for x in raw))


@lru_cache(maxsize=20_000)
def paradigm(stem: str, linga: str) -> tuple[tuple[str, str, str], ...]:
    """(case, number, pada) for every form vidyut derives for ``stem`` in ``linga``; () when it cannot."""
    from . import bridge, lipi, sandhi
    out = []
    nyap = linga == "स्त्रीलिङ्ग" and stem.endswith(("ा", "ी"))  # माया, नदी: feminines in आप् / ङी (4.1.4, 4.1.5)
    try:
        for handle, m in bridge.subanta_paradigm(stem, linga, nyap=nyap):
            out += [(m.vibhakti or "", m.vacana or "", sandhi.canon(lipi.pausa(d.text))) for d in bridge.derive(handle)
                    if d.text != stem]
    except Exception:  # noqa: BLE001 - vidyut rejects the stem: no forms
        return ()
    return tuple(out)


def forms(word: Word) -> list[tuple[str, str, str]]:
    """The member's paradigm in its own gender first, then the others (an adjective agrees)."""
    from . import samasa_type, samasa_vigraha
    stem = samasa_type.stem_of(word)
    own = samasa_vigraha.gender(word)
    return [f for g in [own] + [g for g in GENDERS if g != own] for f in paradigm(stem, g)]


def best(hits: list[Hit]) -> Optional[Hit]:
    if not hits:
        return None
    return min(hits, key=lambda h: (_PREFER.index(h[0]) if h[0] in _PREFER else 9,
                                    _NUMBERS.index(h[1]) if h[1] in _NUMBERS else 9))


def _ends(pada: str, form: str, stem: str) -> bool:
    """``form`` is ``pada`` or ends it (a pada that joins members); a form that starts with a vowel may have
    lost it to the sandhi with the member before (भीष्म-अर्जुनयोः -> भीष्मार्जुनयोः), so long as what is
    left still holds the rest of the stem."""
    if pada == form:
        return True
    if len(form) < 3:
        return False
    if pada.endswith(form):
        return True
    rest = stem[1:]
    return form[0] in _VOWELS and len(rest) > 1 and form[1:].startswith(rest) and pada.endswith(form[1:])


def cases_of(word: Word, pada: str) -> Optional[Hit]:
    """(case, number) of the form of ``word`` that is ``pada`` or ends it; an indeclinable has none."""
    from . import samasa_type, sandhi
    if word.morph is not None and word.morph.kind == "avyaya":
        return None
    pada, stem = sandhi.canon(pada), sandhi.canon(samasa_type.stem_of(word))
    return best([(c, n) for c, n, f in forms(word) if _ends(pada, f, stem)])


def own_pada(word: Word, vigraha: str) -> Optional[Hit]:
    """(case, number) of a pada of the vigraha that is exactly a form of ``word``, else None."""
    from . import sandhi
    toks = {sandhi.canon(t) for t in padas(vigraha)}
    return best([(c, n) for c, n, f in forms(word) if f in toks])


def relation(words: list[Word], comp: Compound) -> str:
    """The case the final member governs in the one before it (the तत्पुरुष relation), or ''."""
    from . import sandhi
    toks = padas(comp.vigraha)
    if len(comp.members) > 1 and len(toks) > 1:
        hit = cases_of(words[comp.members[-2]], toks[-2])
        if hit is None:  # "दुर्भिक्षात् भयम्, तेन वर्जितः": a pronoun stands for the members before
            hit = best([(c, n) for g in GENDERS for c, n, f in paradigm("तद्", g) if f == sandhi.canon(toks[-2])])
        if hit is not None and hit[0] != NOM:
            return hit[0]
    code = re.search(r"\b2\.[12]\.\d+", comp.basis or "")
    return _CODES.get(code.group(0), "") if code else ""


def segments(words: list[Word], comp: Compound) -> list[Segment]:
    """The members before the final, one segment per vigraha pada (members sharing a pada together, with the
    type its note names; without notes, the pipeline's inner type for a group of members)."""
    toks = items(comp.vigraha)[:-1]
    inner = re.search(r"inner ([^)\s;]+)", comp.basis or "")
    fallback = _INNER.get(inner.group(1), "") if inner else ""
    out: list[Segment] = []
    pending: list[int] = []
    start = 0
    for j in comp.members[:-1]:
        pending.append(j)
        for t in range(start, len(toks)):
            hit = cases_of(words[j], toks[t][0])
            if hit is not None:
                note = note_type(toks[t][1]) if toks[t][1] else (fallback if len(pending) > 1 else "")
                out.append(Segment(tuple(pending), hit, note))
                pending, start = [], t + 1
                break
    if pending:
        out.append(Segment(tuple(pending), None, fallback if len(pending) > 1 else ""))
    return out
