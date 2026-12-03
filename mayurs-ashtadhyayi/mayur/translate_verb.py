"""Verb forms for the template renderer (a mixin of ``translate_core._Renderer``): tense and mood (lakāra), person
and number, voice, a gloss "be X" as copula and state, the copula भू with a predicate, and the voice of a past
participle (क्त) used as the verb."""

from __future__ import annotations

from typing import Optional

from . import bridge, english, gloss
from .karaka_rules import GATI_AKARMAKA
from .model import Morph
from .translate_words import is_motion

Piece = tuple[str, Optional[int], str]
MODAL = {"लृट्": "will", "लुट्": "will", "विधिलिङ्": "should", "आशीर्लिङ्": "may", "लृङ्": "would", "लेट्": "shall"}
PAST = {"लिट्", "लङ्", "लुङ्"}
PASSIVE = {"कर्मणि", "भावे"}
# English verbs with no passive: a Sanskrit form read as passive or a क्त with one of these is active in English
INTRANSITIVE = frozenset({"arise", "depend", "die", "sleep", "sit", "stand", "dwell", "live", "exist", "happen",
                          "occur", "appear", "remain", "stay", "come", "go", "fall", "rise", "shine", "blaze",
                          "weep", "tremble", "flow", "wander", "laugh", "rejoice", "perish", "originate",
                          "emerge", "arrive", "depart", "return", "flee", "run", "walk", "fly", "become", "be",
                          "seem", "glitter", "roar", "smile", "awake", "subside", "decay", "wither", "fade", "rest",
                          "lie", "sink", "float", "abide", "descend", "proceed", "exult", "faint", "blossom",
                          "bloom", "thrive", "prosper", "flourish", "resound", "sparkle", "glow", "spring",
                          "result", "succeed", "grieve", "despair", "sprout", "set out", "go out", "come out"})
_ADJ_KINDS = {"adj"}
# verbs of feeling or condition: their क्त is a state the subject comes into ("became angry")
STATE_ROOTS = frozenset({"क्रुध्", "कुप्", "भी", "त्रस्", "विज्", "तुष्", "प्री", "हृष्", "मुद्", "नन्द्", "स्मि", "लज्ज्",
                         "शुच्", "मुह्", "खिद्", "श्रम्", "क्लम्", "तृप्", "शम्", "क्षुभ्", "व्यथ्", "दृप्", "मद्", "ग्लै",
                         "पॄ", "पूर्", "रुष्", "लुभ्"})  # (not सद्: निषण्णः अभवत् "was seated", not "became sitting")
_RELATIVE = frozenset({"यद्"})
_CONDITION = frozenset({"यदि", "चेत्", "चेद्", "यदा"})
_QUESTION = frozenset({"किम्", "क"})
_CORRELATIVE = frozenset({"तद्"})
_NEGATORS = frozenset({"न", "मा", "नहि", "नैव", "नो"})
_INDEFINITE_PARTICLES = frozenset({"अपि", "चित्", "चिद्", "चन"})


def _p(text: str, idx: Optional[int] = None, sep: str = " ") -> Piece:
    return (text, idx, sep)


def _join(*parts: str) -> str:
    return " ".join(p for p in parts if p)


def intransitive(verb_gloss: str) -> bool:
    words = english.base(verb_gloss).lower().split()
    return bool(words) and (words[0] in INTRANSITIVE or " ".join(words[:2]) in INTRANSITIVE)


def split_be(g: str, passive: bool) -> tuple[str, str, bool]:
    """(verb, complement, passive) of a gloss: "be bewildered" is the passive of "bewildered"; "be angry" is the
    copula with the complement "angry"; any other gloss is itself."""
    parts = g.split()
    if len(parts) < 2 or parts[0] != "be":
        return g, "", passive
    if len(parts) == 2 and english.is_participle(parts[1]):
        return parts[1], "", True
    return "be", " ".join(parts[1:]), passive


def _forms(m, g: str, passive: bool, lak: str, isbe: bool, modal: str = "") -> tuple[str, str, str, bool]:
    """(auxiliary used with "not", main verb used with it, the plain form, whether it is a 'let' clause)."""
    p = {"उत्तमपुरुष": 1, "मध्यमपुरुष": 2}.get(m.purusha or "", 3)
    sg = m.vacana not in ("बहुवचन", "द्विवचन")
    sg3 = p == 3 and sg
    is_be = "am" if p == 1 and sg else "is" if sg3 else "are"
    was = "was" if sg and p != 2 else "were"
    pas = passive and not isbe
    pp = english.participle(g) if pas else g
    if lak in MODAL:
        aux = (modal or MODAL[lak]) + (" be" if pas else "")
        return aux, pp, f"{aux} {pp}", False
    if lak == "लोट्":
        main = ("be " + pp) if pas else g
        return ("do" if p == 2 else ""), main, main, p != 2
    if lak in PAST:
        if pas:
            return was, pp, f"{was} {pp}", False
        return "did", g, (was if isbe else english.past(g)), False
    if pas:
        return is_be, pp, f"{is_be} {pp}", False
    return ("does" if sg3 else "do"), g, (is_be if isbe else english.third_singular(g) if sg3 else g), False


class VerbMixin:
    def verb(self, v: int, neg: Optional[int]) -> tuple[list[Piece], bool]:
        """Pieces for the verb; True when it is a 'let' clause (subject goes after 'let')."""
        w = self.words[v]
        m = w.morph
        g = self.text(v)
        no = [_p("not", neg)] if neg is not None else []
        bare = m is None or (w.arsha and not w.gloss)  # a labelled ārṣa form with a gloss is inflected by its analysis
        if bare or m.kind != "tinanta":
            return self.nominal_verb(v, neg, bare), False
        g, comp, passive = split_be(self.copula_sense(v, g), self.finite_passive(v))
        isbe = g in ("be", "is", "are", "am")
        g = "be" if isbe else g
        lak = "लोट्" if self.prohibition(v, neg) else m.lakara or "लट्"  # मा शुचस्: "do not grieve" (3.3.175)
        aux, main, plain, let = _forms(m, g, passive, lak, isbe, self.mood_word(v, lak))
        if isbe and not passive and lak not in MODAL:
            if lak == "लोट्":
                return no + [_p(_join("be", comp), v)], let
            word = plain.split()[0]
            if neg is None:
                return [_p(_join(word, comp), v)], False
            return [_p(word, v)] + no + ([_p(comp)] if comp else []), False
        if neg is None:
            return [_p(_join(plain, comp), v)], let
        return ([_p(aux)] if aux and not let else []) + no + [_p(_join(main, comp), v)], let

    def nominal_verb(self, v: int, neg: Optional[int], bare: bool) -> list[Piece]:
        """A verb that is not finite: a participle in its English form, a noun or adjective with the copula
        supplied (स्वर्गतः "[was] dead")."""
        m = self.words[v].morph
        g = self.text(v)
        nots = [_p("not", neg)] if neg is not None else []
        if not bare and m.kind == "subanta" and not m.krt:
            return [_p(self.predicate_copula(v))] + nots + [_p(g, v)]
        return [_p(g if (bare or not m.krt) else english.krt_form(m.krt, g), v)] + nots

    def prohibition(self, v: int, neg: Optional[int]) -> bool:
        """मा with the aorist or imperfect (3.3.175 माङि लुङ्, 3.3.176): a prohibition, not a past statement."""
        m = self.words[v].morph
        n = self.words[neg].morph if neg is not None else None
        return (m is not None and n is not None and n.kind == "avyaya" and self.words[neg].form == "मा"
                and m.lakara in ("लुङ्", "लङ्"))

    # ---- mood ------------------------------------------------------------------------
    def clause_words(self, v: int) -> list[int]:
        """The dependents of verb ``v``, recursively, without entering another verb's clause."""
        out, todo = [], list(self.children.get(v, []))
        while todo:
            k = todo.pop()
            out.append(k)
            if self.role(k) != "क्रिया":
                todo += self.children.get(k, [])
        return out

    def _clause_has(self, v: int, lemmas: frozenset) -> bool:
        return any((self.words[k].morph is not None and self.words[k].morph.lemma in lemmas)
                   or self.words[k].form in lemmas for k in self.clause_words(v))

    def mood_word(self, v: int, lak: str) -> str:
        """The modal of an optative (विधिलिङ्): "should" for what ought to be (3.3.161), but "would" for what is
        supposed in a relative clause (3.3.155) and for the consequence of a supposed condition (3.3.156
        हेतुहेतुमतोर्लिङ्: यदि स आगच्छेत् अहं गच्छेयम् "if he should come, I would go"); "could" in a question about
        a third person (किं स्यात् "what could it be?")."""
        if lak != "विधिलिङ्":
            return MODAL.get(lak, "")
        m = self.words[v].morph
        if self.relative_clause(v) or self.condition_of(v):
            return "would"
        if m.purusha not in ("उत्तमपुरुष", "मध्यमपुरुष") and self.asks(v):
            return "could"
        return "should"

    def relative_clause(self, v: int) -> bool:
        """True when verb ``v`` is the verb of a relative clause proper (3.3.155). A यद् form must stand in its clause
        not said through a तद् correlative there: यत् सत्यं तत् वदेत् is a verbless relative clause inside a main one,
        "should speak that which is true", also when that clause is joined to another (धर्मं चरेत् ... तत् च वदेत्)
        or quoted with इति. A verb that hangs on another is relative with any such यद् (यो नरः विमुञ्चेत ... स
        गच्छति "the man who would give up"); a verb on which nothing else hangs only when the यद् is its own
        argument, or the possessor of one, and no तद् stands in its clause (यानि चान्यानि भूतानि जानीयुः "and
        whatever other beings should know": a verbless relative again)."""
        yads = self._relative_words(v)
        head = self.words[v].head
        if head is not None and 0 <= head < len(self.words):
            return bool(yads)
        args = self.children.get(v, [])
        own = any(k in args or (self.role(k) == "सम्बन्ध" and self.resolve(self.words[k].head) in args) for k in yads)
        return own and not self._clause_has(v, _CORRELATIVE)

    def _relative_words(self, v: int) -> list[int]:
        """The यद् forms in the clause of verb ``v`` not said through a तद् form (the correlative of a verbless
        relative clause: यत् सत्यं तत्)."""
        out: list[int] = []
        todo = [(k, False) for k in self.children.get(v, [])]
        seen: set[int] = set()
        while todo:
            k, through_tad = todo.pop()
            if k in seen or self.role(k) == "क्रिया":
                continue  # another verb's clause is its own
            seen.add(k)
            lemma = self.words[k].morph.lemma if self.words[k].morph is not None else ""
            if lemma in _RELATIVE and not through_tad:
                out.append(k)
            todo += [(c, through_tad or lemma in _CORRELATIVE) for c in self.children.get(k, [])]
        return out

    def asks(self, v: int) -> bool:
        """True when the clause of ``v`` is a question: a किम् / क form, not indefinite (किमपि, कश्चित्: followed by
        अपि / चित् / चन), in a clause without न or मा (a negated clause is an injunction, not a question)."""
        words = self.clause_words(v)
        if any(self.role(k) == "अव्यय" and (self.words[k].form in _NEGATORS or (
                self.words[k].morph is not None and self.words[k].morph.lemma in _NEGATORS)) for k in words):
            return False  # (the particle मा, not the pronoun मा "me")
        return any(self.words[k].morph is not None and self.words[k].morph.lemma in _QUESTION
                   and not self.indefinite_particle(k) for k in words)

    def indefinite_particle(self, k: int) -> bool:
        """True when अपि / चित् / चन / चिद् follows the interrogative ``k`` or hangs on it (किमपि "anything")."""
        after = [k + 1] if k + 1 < len(self.words) else []
        return any(self.words[j].form in _INDEFINITE_PARTICLES for j in after + self.children.get(k, []))

    def condition_of(self, v: int) -> bool:
        """True when an optative clause of supposition (a relative clause proper, or one with यदि / चेत् / यदा)
        hangs on verb ``v`` (3.3.156)."""
        for u, w in enumerate(self.words):
            um = w.morph
            if u == v or w.role != "क्रिया" or um is None or um.lakara != "विधिलिङ्" or w.head is None:
                continue
            if 0 <= w.head < len(self.words) and self.clause_verb(self.resolve(w.head)) == v \
                    and (self.relative_clause(u) or self._clause_has(u, _CONDITION)):
                return True
        return False

    # ---- voice -----------------------------------------------------------------------
    def _case_of(self, k: int) -> Optional[str]:
        km = self.words[k].morph
        return km.vibhakti if km is not None else None

    def _voice_marks(self, v: int) -> tuple[bool, bool, bool]:
        """(an agent in the instrumental, the patient in the nominative, the doer in the nominative) among the
        dependents of verb ``v``."""
        kids = self.children.get(v, [])
        agent = any(self.role(k) == "कर्ता" and self._case_of(k) == "तृतीया" for k in kids)
        patient = any(self.role(k) == "कर्म" and self._case_of(k) == "प्रथमा" for k in kids)
        doer = any(self.role(k) == "कर्ता" and self._case_of(k) in ("प्रथमा", None) for k in kids)
        return agent, patient, doer

    def finite_passive(self, v: int) -> bool:
        """A finite verb analysed as passive (कर्मणि) is read active when its nominative is the doer and nothing is
        agent or patient (an ātmanepada -य- form: उत्पद्यते "arises"), or when its English verb has no passive."""
        m = self.words[v].morph
        if (m.prayoga or "") not in PASSIVE:
            return False
        agent, patient, doer = self._voice_marks(v)
        if agent or patient:
            return True
        return not (doer or intransitive(self.text(v)))

    def kta_passive(self, v: int) -> bool:
        """The voice of a past participle used as the verb: passive with an agent in the instrumental or the patient
        in the nominative; else active for a verb of motion or an intransitive one (3.4.72
        गत्यर्थाकर्मकश्लिषशीङ्स्थासवसजनरुहजीर्यतिभ्यश्च) and for an English verb that has no passive."""
        m = self.words[v].morph
        agent, patient, _ = self._voice_marks(v)
        if agent or patient:
            return True
        g = self.text(v)
        return not (is_motion(g) or intransitive(g) or bridge.base_root(m) in GATI_AKARMAKA)

    def kta_active(self, v: int, neg: Optional[int], plural: bool) -> list[Piece]:
        """An active past participle as the verb: "went", "arose"; a state is "was born", "was angry"."""
        g = english.base(self.text(v))
        first, _, rest = g.partition(" ")
        if english.is_participle(g) or (first == "be" and rest):
            was = "were" if plural else "was"
            state = english.participle(g)
            return [_p(f"{was} {state}", v)] if neg is None else [_p(was, v), _p("not", neg), _p(state)]
        if neg is None:
            return [_p(english.past(g), v)]
        return [_p("did"), _p("not", neg), _p(g, v)]

    # ---- the copula with a predicate ---------------------------------------------------
    def copula_sense(self, v: int, g: str) -> str:
        """भू in a past tense with an adjective or participle as predicate is "become": स घोषः महान् अभवत्
        "that noise became great" (अस् stays "be")."""
        m = self.words[v].morph
        if g != "be" or m.prefixes or bridge.base_root(m) != "भू" or (m.lakara or "") not in PAST:
            return g
        kids = self.children.get(v, [])
        preds = [k for k in kids if self.role(k) == "विधेय"]
        preds += [c for k in kids if self.role(k) == "कर्ता" for c in self.children.get(k, []) if self.role(c) == "विधेय"]
        return "become" if any(self.state_predicate(k) for k in preds) else g

    def state_predicate(self, k: int) -> bool:
        """True for a predicate one comes into: an adjective of the drafted gloss table (महान् "great") or the क्त of
        a verb of feeling or condition (क्रुद्ध "angry", भीत "afraid", तुष्ट "pleased"); another participle stays
        with "was" (भग्नः अभवत् "was broken")."""
        km = self.words[k].morph
        if km is None or km.kind != "subanta":
            return False
        if km.krt:
            return km.krt == "क्त" and bridge.base_root(km) in STATE_ROOTS
        draft = gloss._draft()  # read only: lemma -> [gloss, kind]
        row = draft.get(km.lemma) or draft.get(km.stem or "") or ["", ""]
        return row[1] in _ADJ_KINDS

    def lexical_participle(self, i: int) -> bool:
        """True when the gloss of participle ``i`` is its stem's own sense as a word (वित्त "wealth", वात "wind",
        कृत "done"), which is not inflected again as a participle."""
        w = self.words[i]
        m = w.morph
        if m is None or not m.krt or not m.stem or m.stem == m.lemma or not w.gloss or w.role in ("विशेषण", "विधेय"):
            return False  # an attribute or predicate is the participle itself: भीतः "afraid", not the noun "fear"
        own, _ = gloss.lookup(Morph(form=m.stem, lemma=m.stem, kind="stem"))
        return own == w.gloss
