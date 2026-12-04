"""Clause predicates of half-verses without a finite verb (part of mayur.vakya).

A half-verse (or prose sentence) with no finite verb can still be a clause of its own when a
nominative kṛt (क्त, क्तवतु, कृत्य) predicates of its subject: सारसेन … राजा जले क्षिप्तः. Such a kṛt is the
governor of the absolutives and instrumentals of its half-verse, as a finite verb would be.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from mayur.karaka_rules import GATI_AKARMAKA
from mayur.model import Morph, Word
from mayur.anvaya import pick as _pick
from mayur.shabdabodha import PRATHAMA, is_case, is_finite

KRT_PREDICATE = ("क्त", "क्तवतु", "तव्य", "अनीयर्", "यत्", "ण्यत्", "क्यप्")
# roots that take no object (a list, not a rule; with GATI_AKARMAKA the roots of 3.4.72)
AKARMAKA = frozenset({"भू", "अस्", "स्था", "शी", "आस्", "जन्", "वृत्", "जीव्", "मृ", "वस्", "स्वप्", "नश्", "रुह्",
                      "जॄ", "भा", "शुभ्", "राज्", "दीप्", "हस्", "रुद्", "क्रुध्", "लज्ज्", "मुद्", "सिध्", "पत्",
                      "श्वस्", "तुष्", "हृष्", "शम्"})


def _predicate_like(words: list[Word], j: int) -> bool:
    w = words[j]
    m = w.morph
    return m is not None and not w.in_compound and not (j > 0 and words[j - 1].in_compound) \
        and is_case(m, PRATHAMA) and m.krt in KRT_PREDICATE


def agent_line(words: list[Word], line: int) -> bool:
    """A half-verse with no finite verb whose nominatives belong to the agent of the active finite verb of the
    next or the previous half-verse (कर्ता by agreement, 1.4.105–108, 2.3.46): either they name it and that
    half-verse has no subject of its own (सः महाकपिः तेन विश्वस्तः । … जगाम), or they are only qualifiers with
    no subject among them (पूजितः सर्वदैवतैः । … रामः … प्रमुमोद). Its kṛt (विश्वस्तः, पूजितः) then qualifies
    that agent (समानाधिकरण) and is not the predicate of a clause of its own. Qualifiers must agree with the agent
    named in the other half-verse; with no agent named anywhere, a neuter singular kṛt is left alone, since it may
    be impersonal (भावे: तेन उक्तम्)."""
    from mayur.shabdabodha import agrees, karta_agrees
    mates = [j for j, w in enumerate(words) if w.line == line]
    if any(is_finite(words[j].morph) for j in mates):
        return False
    noms = [j for j in mates if not words[j].in_compound and is_case(words[j].morph, PRATHAMA)]
    mine = [j for j in noms if _subject(words, j)]
    for w in words:
        vm = w.morph
        if abs(w.line - line) != 1 or not is_finite(vm) or vm.prayoga not in (None, "कर्तरि") \
                or vm.purusha not in (None, "प्रथमपुरुष") or not any(karta_agrees(words[j].morph, vm) for j in noms) \
                or not all(karta_agrees(words[j].morph, vm) for j in mine):  # (सः अहम् … गतः: अहम् is the subject
            continue  # of its own kṛt, the verb's agent is another)
        own = [j for j, o in enumerate(words) if o.line == w.line and not o.in_compound and is_case(o.morph, PRATHAMA)
               and karta_agrees(o.morph, vm) and _subject(words, j)]
        if mine and not own:
            return True
        if not mine and own and all(agrees(words[j].morph, words[own[0]].morph) for j in noms):
            return True
        if not mine and not own and not any(words[j].morph.linga == "नपुंसकलिङ्ग" and words[j].morph.vacana == "एकवचन"
                                            for j in noms):
            return True
    return False


def _subject(words: list[Word], j: int) -> bool:
    """A noun or pronoun (कश्चित् too) that can name the agent."""
    from mayur.shabdabodha import lemma_class
    from mayur.vakya_nominal import can_be_subject

    return can_be_subject(words, j) or lemma_class(words[j].morph.lemma) == "pronoun"


def line_predicate(words: list[Word], i: int) -> Optional[int]:
    """The nominative kṛt predicate of word ``i``'s half-verse when that half-verse has no finite
    verb (choice among several: the last one, where the predicate of a clause usually stands) and does not
    hold the agent of a neighbouring finite verb (``agent_line``)."""
    line = words[i].line
    mates = [j for j, w in enumerate(words) if w.line == line]
    if any(is_finite(words[j].morph) for j in mates) or agent_line(words, line):
        return None
    preds = [j for j in mates if j != i and _predicate_like(words, j)]
    return preds[-1] if preds else None


def kta_near(words: list[Word], i: int) -> Optional[int]:
    """The क्त within two words of the instrumental ``i`` whose agent or instrument it names (2.3.18
    कर्तृकरणयोस्तृतीया). A क्त in the instrumental itself qualifies the word (जर्जरीकृतेन … सारसेन: समानाधिकरण)
    and governs nothing of it; a क्त that ends a compound (विषसंसृष्टम्) holds its own instrument or agent in
    the compound (2.1.32 कर्तृकरणे कृता बहुलम्), so a free क्त within reach is taken first (त्वया … भाषितम्).
    An agreeing क्त is passed over only when another governs: a क्त within reach or the क्त predicate of the
    half-verse (``line_predicate``); otherwise it is kept, as before."""
    near = [j for j in range(max(0, i - 2), min(len(words), i + 3))
            if j != i and words[j].morph is not None and words[j].morph.krt == "क्त" and words[j].morph.kind == "subanta"]
    other = [j for j in near if words[j].morph.vibhakti != words[i].morph.vibhakti]
    pred = line_predicate(words, i)
    if not other and (pred is None or words[pred].morph.krt != "क्त"):
        other = near
    free = [j for j in other if not (j > 0 and words[j - 1].in_compound)]
    return _pick(free or other, words, i)


def wanting_object(words: list[Word], i: int, verbs: list[int], has_karma: set[int]) -> Optional[int]:
    """An accusative left without a governor in its own clause: the nearest active finite verb of the
    verse, in another half-verse, that has no कर्म yet and whose root is not intransitive (कर्तुरीप्सिततमं
    कर्म 1.4.49, कर्मणि द्वितीया 2.3.2): प्राविशत् … देवसद्म तत्. Nearest is a choice, not a rule."""
    free = [v for v in verbs if v not in has_karma and words[v].line != words[i].line
            and words[v].morph.prayoga in (None, "कर्तरि") and (words[v].morph.root or "") not in AKARMAKA]
    return min(free, key=lambda v: (abs(v - i), v < i)) if free else None


def antecedent_verb(words: list[Word], group: list[int], verbs: list[int], has_karma: set[int]) -> Optional[int]:
    """An accusative orphan standing right before a relative pronoun (यद्) is its antecedent: it belongs to the main
    clause, not to the relative one (यत्तदोर्नित्यसम्बन्धः: धनम् यत् इच्छसि ददामि, "I give the wealth you want"). The
    nearest other finite verb of its half-verse that still wants a कर्म takes it (1.4.49, 2.3.2), or None."""
    j = max(group) + 1
    rel = words[j] if j < len(words) and words[j].line == words[max(group)].line else None
    if rel is None or rel.morph is None or rel.morph.lemma != "यद्" or rel.head is None:
        return None
    own = rel.head if rel.head in verbs else words[rel.head].head
    free = [v for v in verbs if v != own and v not in has_karma and words[v].line == rel.line
            and words[v].morph.prayoga in (None, "कर्तरि") and (words[v].morph.root or "") not in AKARMAKA]
    return min(free, key=lambda v: (abs(v - j), v < j)) if free else None


def agent_expressed(m: Morph) -> bool:
    """A क्त of a root of motion or an intransitive root, agreeing with a subject, is कर्तरि (3.4.72):
    the agent is expressed by the suffix (अभिहित), so a तृतीया beside it is no agent (2.3.1 अनभिहिते,
    2.3.18): सुग्रीवेण समागतः 'met with Sugrīva' is करण (or सहार्थ), not 'met by Sugrīva'. A neuter
    singular may be भावे (गतम् अनेन) and is left to the general rule."""
    root = m.root or ""
    if m.krt != "क्त" or not (root in GATI_AKARMAKA or root in AKARMAKA):
        return False
    return not (m.linga == "नपुंसकलिङ्ग" and m.vacana == "एकवचन")


def fearing(m: Morph) -> bool:
    """A क्त of a root of fearing (1.4.25 भीत्रार्थानां भयहेतुः: भीत, त्रस्त, शङ्कित) agreeing with a subject names
    the one who fears; a तृतीया beside it is the cause of the fear (2.3.23 हेतौ), labelled करण, not an agent. A
    neuter singular may be भावे (तेन शङ्कितम्) and is left to the general rule."""
    from mayur.karaka_rules import BHI_ARTHA

    if m.krt != "क्त" or (m.root or "") not in BHI_ARTHA:
        return False
    return not (m.linga == "नपुंसकलिङ्ग" and m.vacana == "एकवचन")


def _connective_head(words: list[Word], i: int, near: list[int], verbs: list[int], verbals: list[int]) -> list[int]:
    """ततः, अथ: the next event of the narrative is the main action, not an absolutive that precedes it
    (3.4.21 पूर्वकाले) nor a participle qualifying the agent. Main action: a finite verb of the half-verse;
    a kṛt with its own agent in the तृतीया (सारसेन … क्षिप्तः, 2.3.18, 3.4.70); a finite verb of the next
    half-verse; else the nearest verbal as for other particles."""
    line = words[i].line
    finite = [j for j in near if j in verbs]
    with_agent = [j for j in near if j not in verbals and any(w.head == j and w.role == "कर्ता" for w in words)]
    later = [v for v in verbs if words[v].line == line + 1]
    return finite or with_agent or ([_pick(later, words, i)] if later else near)


def chain_absolutives(words_in: list[Word], notes: list[str]) -> list[Word]:
    """An absolutive left without a main action (no finite verb or kṛt predicate took it: the sentence goes on in
    the next verse) depends on the next absolutive or infinitive after it: क्त्वा names the earlier of two actions
    of one agent (3.4.21 समानकर्तृकयोः पूर्वकाले), and the later one here is that verbal: … इष्ट्वा … दत्त्वा. The
    last of the chain keeps no head. Returns a new list."""
    words = list(words_in)
    for i, w in enumerate(words):
        if w.head is not None or w.role != "पूर्वकालक्रिया" or w.morph is None:
            continue
        later = [j for j in range(i + 1, len(words)) if words[j].morph is not None and words[j].morph.kind == "avyaya"
                 and words[j].morph.krt in ("क्त्वा", "ल्यप्", "तुमुन्") and not words[j].in_compound]
        if later:
            words[i] = replace(w, head=later[0])
            notes.append(f"{w.form}: earlier action of {words[later[0]].form} (3.4.21); no main verb in the text")
    return words


def _attach_orphans(words: list[Word], orphans: list[tuple[list[int], int]], verbs: list[int], has_karma: set[int],
                    notes: list[str]) -> list[Word]:
    """Accusative phrases left without a governor in their clause: कर्म of a verb in another half-verse
    that still wants one (vakya_clause.wanting_object), or, as the antecedent of a relative pronoun, of the main
    verb of its half-verse (``antecedent_verb``); a phrase joined by च/वा may also be a further कर्म of a
    verb that has one (शमीकम् च … तान् च ददर्श: A च B च, A B च, the objects share the verb); else, standing beside
    the phrase that took a verbal, it qualifies that phrase (vakya_object.qualified_neighbour); else a lone neuter
    adjective is an adverb of the nearest action (``adverbial_orphan``); else unlinked.
    Returns a new list (``has_karma`` is the caller's local set and grows)."""
    from mayur.vakya_object import coordinated, qualified_neighbour

    out = list(words)
    for group, head in orphans:
        verb = wanting_object(out, head, verbs, has_karma)
        verb = verb if verb is not None else antecedent_verb(out, group, verbs, has_karma)
        if verb is None and coordinated(out, group):
            verb = wanting_object(out, head, verbs, set())
        noun = qualified_neighbour(out, group, head) if verb is None else None
        if noun is not None:
            out = [replace(w, role="विशेषण", head=noun) if j in group else w for j, w in enumerate(out)]
            notes.append(f"{out[head].form}: beside {out[noun].form}, the कर्म, it qualifies it (समानाधिकरण)")
            continue
        action = adverbial_orphan(out, group, head, verbs) if verb is None else None
        if action is not None:
            out[head] = replace(out[head], role="अव्यय", head=action)
            notes.append(f"{out[head].form}: क्रियाविशेषण of {out[action].form}, the neuter accusative as an adverb")
            continue
        if verb is None:
            notes.append(f"{out[head].form}: accusative with no verb left to govern it")
        else:
            has_karma.add(verb)
            notes.append(f"{out[head].form}: कर्म of {out[verb].form} in the other half-verse (1.4.49, 2.3.2)")
        out[head] = replace(out[head], role="कर्म" if verb is not None else "", head=verb)
        for j in group:
            if j != head:
                out[j] = replace(out[j], role="विशेषण", head=head)
    return out


VERBAL_AVYAYA = ("क्त्वा", "ल्यप्", "तुमुन्")


def adverbial_orphan(words: list[Word], group: list[int], head: int, verbs: list[int]) -> Optional[int]:
    """An accusative orphan that is one neuter singular word naming no thing (a lone adjective: दूरम्, बहुविधम्) is
    an adverb of the action, क्रियाविशेषण (vārttika क्रियाविशेषणानां कर्मत्वं नपुंसकत्वं च; the reference files tag it
    अव्यय, as the corpus does): the nearest finite verb, absolutive or infinitive of its half-verse, or None. A
    numeral counts a noun and is no adverb."""
    from mayur.vakya_nominal import NUMERAL
    from mayur.vakya_object import _names_thing

    m = words[head].morph
    if len(group) > 1 or m.linga != "नपुंसकलिङ्ग" or m.vacana != "एकवचन" or m.krt or m.lemma in NUMERAL \
            or _names_thing(words, (group, head, [], [])):
        return None
    near = [j for j, w in enumerate(words) if w.line == words[head].line and not w.in_compound and (
        j in verbs or w.morph is not None and w.morph.kind == "avyaya" and w.morph.krt in VERBAL_AVYAYA)]
    return min(near, key=lambda j: (abs(j - head), j < head)) if near else None


QUOTE_PARTICLES = {"च", "वा", "एव", "अपि", "हि", "तु", "वै"}


def quoted_krt(words: list[Word], group: list[int]) -> Optional[int]:
    """दृष्टा सीता इति: a nominative phrase of one half-verse closed by इति (particles skipped) that holds a kṛt
    predicate (क्त, क्तवतु, कृत्य) is a sentence of its own, the words reported; इति marks their end. Returns
    that kṛt, or None (also when there are several). (Its link to the verb of saying is कर्म, 1.4.49.)"""
    last = max(group)
    j = last + 1
    while j < len(words) and words[j].line == words[last].line and words[j].form in QUOTE_PARTICLES:
        j += 1
    if j >= len(words) or words[j].form != "इति" or len({words[k].line for k in group}) > 1:
        return None
    preds = [k for k in group if _predicate_like(words, k)]
    return preds[0] if len(preds) == 1 else None  # (several kṛt: a list of sentences, not one)


def quote_clause(words_in: list[Word], group: list[int], pred: int, verbs: list[int],
                 notes: list[str]) -> list[Word]:
    """Links of a reported kṛt sentence (``quoted_krt``), a new list: the kṛt is its predicate (क्रिया), attached
    to the nearest finite verb; the noun it agrees with is its subject (कर्ता, which ``karaka_links`` turns into
    कर्म for a transitive क्त, 3.4.70); other words qualify that noun."""
    from mayur.vakya_nominal import can_be_subject

    words = list(words_in)
    nouns = [k for k in group if k != pred and can_be_subject(words, k)]
    subject = _pick(nouns, words, pred) if nouns else None
    words[pred] = replace(words[pred], role="क्रिया", head=_pick(verbs, words, pred))
    for k in group:
        if k != pred:
            words[k] = replace(words[k], role="कर्ता" if k == subject else "विशेषण",
                               head=pred if k == subject or subject is None else subject)
    notes.append(f"{words[pred].form} … इति: reported words, a sentence of their own with {words[pred].form} "
                 f"as predicate")
    return words
