"""Which verbal governs each accusative phrase (part of mayur.vakya).

An accusative phrase is the कर्म of a verbal that can take one (कर्तुरीप्सिततमं कर्म 1.4.49, कर्मणि द्वितीया
2.3.2): a finite verb of its clause, an absolutive or infinitive (3.4.21, 3.3.10), or a participle that
expresses its agent (शतृ, शानच्, क्तवतु: 3.4.67). When a clause holds several such verbals and several
accusative phrases, the phrases are placed together, not one after the other in text order: each verbal
takes one कर्म, and among the placements the one is taken that (in this order) leaves fewest phrases without a
governor, keeps most links inside their half-verse and has the shortest links (सन्निधि, proximity). These are
choices among the links the rules allow, not rules of the grammar. मार्गमाणस् वने सीताम् राक्षसम् संददर्श:
सीताम् goes with the participle and राक्षसम् with the verb (shorter, not crossing); समाश्वास्य च वैदेहीम्
मर्दयामास तोरणम्: वैदेहीम् with the absolutive, since the verb has its own object after it.

Phrases are placed in four tiers, each with the verbals the earlier ones left free:
0. अस्मद्/युष्मद्, which name the speaker and the one addressed; a noun of their case beside them names them
   again (त्वाम् राजानम् नमामि: apposition, vakya_personal) and does not take their verbal;
1. a phrase that names a thing (``_names_thing``): a noun, a pronoun standing alone (तान् आदाय), a relative
   pronoun (यत्, which opens a clause of its own and never determines the noun beside it: शेषम् यत् त्वम्
   अर्हसि), or a phrase whose head other words qualify and that is no participle (चिरप्रविष्टम् तम् कान्तम्);
2. a lone adjective or numeral (सर्वम्), a pronoun standing beside an accusative noun (मृगम् एव तत्, पुष्पकम्
   तत्), or a phrase headed by a participle (गाहमानम् युध्यमानम्): it points to a noun named elsewhere or is
   used adverbially, so it never takes a verbal from a noun (वृत्तान्तम् सर्वम् आचख्यौ: वृत्तान्तम् is the कर्म);
3. a noun of time or distance (2.3.5 कालाध्वनोरत्यन्तसंयोगे: दशयोजनम्), an accusative of extent, not a कर्म.

A phrase is a conjunct of a coordination only when it is of tier 0 or 1. Phrases joined by च/वा (A B च, A च B
च) or by तथा before the last (A B तथा C) are one coordination, whatever the gender of each (which keeps them
apart as agreement groups): a conjunct left without a governor
takes the role and the governor of its conjunct (रामः सीताम् लक्ष्मणम् च ददर्श: both are the कर्म of ददर्श).
Where the conjuncts found verbals of their own on both sides of the coordination, both links stand
(निवेदयित्वा अभिज्ञानम् प्रवृत्तिम् च निवेद्य च: च joins the two absolutive clauses); where those verbals all
stand on one side, the coordination is one कर्म, of the verbal nearest to it (सीताम् च रामम् च दृष्ट्वा जगाम:
both are the कर्म of दृष्ट्वा). A phrase left over is handled as before: a further कर्म of the nearest verbal
when it is joined by च/वा (then its conjuncts with it) or the verbal is द्विकर्मक (1.4.51), else an orphan that
a verb of another half-verse may take (``vakya_clause.wanting_object``) or that qualifies the कर्म standing
beside it (``qualified_neighbour``).
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from mayur.model import Word

Cost = tuple[int, int, int, int]  # (phrases without a governor, links across half-verses, length, links back)
NONE: Cost = (0, 0, 0, 0)


def _pair_cost(words: list[Word], head: int, gov: int) -> Cost:
    return 0, int(words[gov].line != words[head].line), abs(gov - head), int(gov < head)


def _add(a: Cost, b: Cost) -> Cost:
    return tuple(x + y for x, y in zip(a, b))  # type: ignore[return-value]


def _components(cands: list[list[int]]) -> list[list[int]]:
    """Phrases that compete for a governor, directly or through another phrase (indices into ``cands``)."""
    parent = list(range(len(cands)))

    def find(k: int) -> int:
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    owner: dict[int, int] = {}
    for k, govs in enumerate(cands):
        for g in govs:
            if g in owner:
                parent[find(k)] = find(owner[g])
            owner.setdefault(g, k)
    out: dict[int, list[int]] = {}
    for k in range(len(cands)):
        out.setdefault(find(k), []).append(k)
    return list(out.values())


def _best(words: list[Word], heads: list[int], cands: list[list[int]], part: list[int]) -> dict[int, Optional[int]]:
    """Exact search over one component: each governor once; least cost (see ``Cost``)."""
    memo: dict[tuple[int, frozenset], tuple[Cost, tuple]] = {}

    def go(k: int, used: frozenset) -> tuple[Cost, tuple]:
        if k == len(part):
            return NONE, ()
        key = (k, used)
        if key not in memo:
            rest, plan = go(k + 1, used)
            best = (_add((1, 0, 0, 0), rest), (None,) + plan)  # this phrase left without a governor
            for g in cands[part[k]]:
                if g not in used:
                    rest, plan = go(k + 1, used | {g})
                    cost = _add(_pair_cost(words, heads[part[k]], g), rest)
                    if cost < best[0]:
                        best = (cost, (g,) + plan)
            memo[key] = best
        return memo[key]
    return dict(zip(part, go(0, frozenset())[1]))


SEARCH_LIMIT = 12  # verbals in one component beyond which the phrases are placed one by one (long prose)


def _greedy(words: list[Word], heads: list[int], cands: list[list[int]], part: list[int]) -> dict[int, Optional[int]]:
    """Text order, each phrase taking the cheapest verbal still free."""
    used: set[int] = set()
    out: dict[int, Optional[int]] = {}
    for k in part:
        free = [g for g in cands[k] if g not in used]
        out[k] = min(free, key=lambda g: _pair_cost(words, heads[k], g)) if free else None
        used.update(g for g in [out[k]] if g is not None)
    return out


def place_objects(words: list[Word], heads: list[int], cands: list[list[int]]) -> list[Optional[int]]:
    """For each accusative phrase (its head and the free verbals it may take), the verbal that takes it as
    कर्म, or None when every verbal it could take went to another phrase."""
    out: list[Optional[int]] = [None] * len(heads)
    for part in _components(cands):
        many = len({g for k in part for g in cands[k]}) > SEARCH_LIMIT
        for k, g in (_greedy if many else _best)(words, heads, cands, part).items():
            out[k] = g
    return out


Phrase = tuple[list[int], int, list[int], list[int]]  # (members, head, verbals it may take, conjuncts of the head)


def _names_thing(words: list[Word], phrase: Phrase) -> bool:
    """The phrase names a thing and can be a conjunct of a coordination (see the module doc)."""
    from mayur.karaka_rules import KALA_ADHVA
    from mayur.shabdabodha import FIRST_PERSON, PRONOUNS, SECOND_PERSON, lemma_class

    group, head = phrase[0], phrase[1]
    m = words[head].morph
    if m.lemma in FIRST_PERSON | SECOND_PERSON:
        return True
    if m.lemma in KALA_ADHVA:
        return False
    noun = not m.krt and lemma_class(m.lemma) not in ("adjective", "pronoun")  # (a rare noun has no class)
    if len(group) == 1 and (m.lemma in PRONOUNS or lemma_class(m.lemma) == "pronoun"):
        return m.lemma == "यद्" or not _beside_noun(words, head)  # तान् आदाय: alone it names what it refers to
    return noun or (len(group) > 1 and not m.krt)  # (गाहमानम् युध्यमानम्: participles qualify)


def _beside_noun(words: list[Word], i: int) -> bool:
    """An accusative noun stands right before or after word ``i`` (particles skipped): पुष्पकम् तत्,
    इदम् अयोध्याम्. A pronoun there points to that noun (a determiner), even where the analyses differ."""
    from mayur.shabdabodha import lemma_class

    for step in (-1, 1):
        j = i + step
        while 0 <= j < len(words) and words[j].line == words[i].line and words[j].morph is not None \
                and words[j].morph.kind == "avyaya" and not words[j].morph.krt:
            j += step
        if 0 <= j < len(words) and words[j].line == words[i].line and not words[j].in_compound \
                and words[j].morph is not None and words[j].morph.vibhakti == "द्वितीया" and not words[j].morph.krt \
                and lemma_class(words[j].morph.lemma) == "noun":
            return True
    return False


CONJUNCTION = ("च", "वा")


def _accusative_noun(w: Word) -> bool:
    m = w.morph
    return m is not None and m.kind == "subanta" and m.vibhakti == "द्वितीया" and not m.krt


def coordinated(words: list[Word], group: list[int]) -> bool:
    """The phrase is a conjunct of a च/वा coordination: च/वा follows a word of it (A च B च), or follows a run of
    accusative words right after it in its half-verse, compound members included (A B च: सीताम् लक्ष्मणम् च)."""
    if any(k + 1 < len(words) and words[k + 1].form in CONJUNCTION for k in group):
        return True
    last = max(group)
    j = last + 1
    while j < len(words) and words[j].line == words[last].line and (words[j].in_compound
                                                                     or _accusative_noun(words[j])):
        j += 1
    return j < len(words) and words[j].line == words[last].line and words[j].form in CONJUNCTION


PASSED_OVER = ("एव", "अपि", "तु", "हि", "वै", "इव")  # particles between an orphan and the phrase it qualifies


def _next_word(words: list[Word], i: int, step: int) -> Optional[int]:
    """The word after (``step`` 1) or before (-1) word ``i`` in its half-verse: compound members (after it) and
    PASSED_OVER particles skipped. None at the end of the half-verse."""
    j = i + step
    while 0 <= j < len(words) and (words[j].in_compound and step > 0 or words[j].form in PASSED_OVER):
        j += step
    return j if 0 <= j < len(words) and words[j].line == words[i].line else None


def qualified_neighbour(words: list[Word], group: list[int], head: int) -> Optional[int]:
    """An accusative phrase left with no governor (an orphan) that stands right beside the phrase that took a
    verbal as कर्म, in its half-verse: the head of that phrase. The orphan names no second कर्म; it points to the
    same thing (समानाधिकरण), so it qualifies it, विशेषण, and agrees with it in number (मृगम् एव तत् … ददर्श;
    वृत्तान्तम् सर्वम् आचख्यौ, where the analyses differ in gender and so make two agreement groups). Not a
    relative pronoun, which opens a clause of its own (``_names_thing``), nor अस्मद्/युष्मद्, whose apposition is
    vakya_personal's and beside which a second accusative may be a second कर्म (माम् ग्रामम् गमयति, 1.4.52).
    Never beside the कर्म of a verb that takes two (1.4.51, 1.4.52: रामः शिष्यं ग्रामं गमयति), and only if the
    orphan has an analysis in the neighbour's gender (सर्वम् may be masculine beside वृत्तान्तम्; सीताम् and मधुरम्
    cannot qualify वाक्यम् or सीताम्)."""
    from mayur.karaka import two_objects
    from mayur.shabdabodha import FIRST_PERSON, SECOND_PERSON

    for j in (_next_word(words, min(group), -1), _next_word(words, max(group), 1)):
        if j is None or j in group or words[j].morph is None or words[j].morph.vibhakti != "द्वितीया":
            continue
        k = j if words[j].role == "कर्म" else words[j].head if words[j].role == "विशेषण" else None
        m = words[k].morph if k is not None and words[k].role == "कर्म" else None
        if m is not None and m.kind == "subanta" and m.vibhakti == "द्वितीया" and m.vacana == words[head].morph.vacana \
                and m.lemma not in FIRST_PERSON | SECOND_PERSON | {"यद्"} and _can_agree(words[head], words[k]) \
                and not (words[k].head is not None and two_objects(words[words[k].head].morph)):
            return k
    return None


def _can_agree(orphan: Word, neighbour: Word) -> bool:
    """The two forms can be read in one case, number and gender: the chosen reading of each, or a reading of the
    form the lexicon gives and the corpus attests, matches the other (the corpus tags सर्वम् neuter beside a
    masculine noun and पुष्पकम् masculine beside तत्; सीताम् is attested only as a feminine, so मधुरम् does not
    qualify it). A pronoun (सर्वनाम, 1.1.27) takes the gender of the noun it qualifies, so it always can."""
    from mayur import freq, lexicon
    from mayur.shabdabodha import PRONOUNS
    from mayur.vakya_predicate import REFERENT_SARVANAMA

    if orphan.morph is not None and orphan.morph.lemma in PRONOUNS | REFERENT_SARVANAMA:
        return True

    def keys(w: Word) -> set:
        attested = [a for a in lexicon.padas(w.form) if freq.analysis_count(a) > 0]
        return {(a.vibhakti, a.vacana, a.linga) for a in [w.morph, *attested]
                if a is not None and a.kind == "subanta" and a.vibhakti == "द्वितीया"}
    return bool(keys(orphan) & keys(neighbour))


LAST_CONJUNCT = "तथा"  # A B तथा C: तथा stands before the last conjunct


def _adjacent(words: list[Word], a: list[int], b: list[int]) -> bool:
    """Phrase ``b`` follows ``a`` in its half-verse with only compound members, च/वा or तथा between."""
    lo, hi = max(a), min(b)
    return lo < hi and words[lo].line == words[hi].line and all(
        words[j].in_compound or words[j].form in CONJUNCTION + (LAST_CONJUNCT,) for j in range(lo + 1, hi))


def _closed(words: list[Word], last: list[int]) -> bool:
    """A run of phrases ending in phrase ``last`` is a coordination: च/वा follows it (A B च) or तथा stands right
    before it, compound members skipped (A B तथा C: सर्पान् कुशाग्राणि तथा उदपानम्)."""
    before = min(last) - 1
    while before > 0 and words[before].in_compound:
        before -= 1
    return max(last) + 1 < len(words) and words[max(last) + 1].form in CONJUNCTION or \
        before >= 0 and words[before].form == LAST_CONJUNCT


def _units(words: list[Word], phrases: list[Phrase]) -> list[list[int]]:
    """Phrases (indices) of one coordination: a run of adjacent phrases that name things (``_names_thing``)
    closed by च/वा or तथा (``_closed``: A B च, A च B च, A B तथा C); every other phrase stands alone. In text
    order."""
    order = sorted(range(len(phrases)), key=lambda k: min(phrases[k][0]))
    units: list[list[int]] = []
    for k in order:
        run = units[-1] if units else []
        if run and _names_thing(words, phrases[k]) and _names_thing(words, phrases[run[-1]]) \
                and _adjacent(words, phrases[run[-1]][0], phrases[k][0]):
            units[-1] = run + [k]
        else:
            units.append([k])
    out: list[list[int]] = []
    for run in units:
        out += [run] if len(run) > 1 and _closed(words, phrases[run[-1]][0]) else [[k] for k in run]
    return out


def _fallback(words: list[Word], phrase: Phrase, joined: bool) -> Optional[int]:
    """A phrase with no free verbal: a further कर्म of the nearest one when joined by च/वा (``joined``: A च B च)
    or when that verbal is द्विकर्मक (1.4.51 अकथितं च), else None (an orphan)."""
    from mayur.anvaya import pick
    from mayur.karaka_rules import DVIKARMAKA

    group, head, govs, _ = phrase
    if not govs:
        return None
    near = pick(govs, words, head)
    return near if joined or coordinated(words, group) or words[near].morph.root in DVIKARMAKA else None


def _link(words: list[Word], phrase: Phrase, verb: int, notes: list[str]) -> list[Word]:
    """The phrase as कर्म of ``verb``: a new list."""
    group, head, _, conjuncts = phrase
    out = list(words)
    out[head] = replace(out[head], role="कर्म", head=verb)
    for j in group:  # रामम् लक्ष्मणम् च: a conjunct shares the governor; other members qualify the head
        if j != head:
            out[j] = replace(out[j], role="कर्म", head=verb) if j in conjuncts else \
                replace(out[j], role="विशेषण", head=head)
    if conjuncts:
        notes.append(f"{out[head].form} and {', '.join(out[j].form for j in conjuncts)}: joined by च/वा, "
                     f"the same कर्म")
    return out


def _tier(words: list[Word], phrase: Phrase) -> int:
    """0: अस्मद्/युष्मद्; 1: the phrase names a thing; 2: a lone qualifier; 3: a noun of time or distance
    (see the module doc)."""
    from mayur.karaka_rules import KALA_ADHVA
    from mayur.shabdabodha import FIRST_PERSON, SECOND_PERSON

    m = words[phrase[1]].morph
    if m.lemma in FIRST_PERSON | SECOND_PERSON:
        return 0
    if m.lemma in KALA_ADHVA:
        return 3
    return 1 if _names_thing(words, phrase) else 2


def _choose(words: list[Word], phrases: list[Phrase], taken: set[int]) -> list[Optional[int]]:
    """The governor of each phrase, tier by tier (``_tier``), each with the verbals earlier tiers left free;
    ``taken`` (a local set) grows."""
    chosen: list[Optional[int]] = [None] * len(phrases)
    for level in range(4):
        tier = [k for k, p in enumerate(phrases) if _tier(words, p) == level]
        got = place_objects(words, [phrases[k][1] for k in tier], [[g for g in phrases[k][2] if g not in taken]
                                                                   for k in tier])
        for k, g in zip(tier, got):
            chosen[k] = g
        taken.update(g for g in got if g is not None)
    return chosen


def _one_side(phrases: list[Phrase], unit: list[int], verbs: list[Optional[int]]) -> Optional[int]:
    """The one governor of a coordination whose conjuncts found different verbals all on one side of it: the
    one nearest to it (सीताम् च रामम् च दृष्ट्वा जगाम: the coordination is one कर्म, of दृष्ट्वा); None when they
    found one verbal, none, or verbals on both sides (then च may join two clauses, ``_unit_verbs``)."""
    found = sorted({v for v in verbs if v is not None})
    lo = min(j for k in unit for j in phrases[k][0])
    hi = max(j for k in unit for j in phrases[k][0])
    if len(unit) < 2 or len(found) < 2:
        return None
    if all(v > hi for v in found):
        return found[0]
    return found[-1] if all(v < lo for v in found) else None


def _unit_verbs(words: list[Word], phrases: list[Phrase], unit: list[int], chosen: list[Optional[int]],
                taken: set[int], notes: list[str]) -> list[Optional[int]]:
    """The governor of each conjunct of ``unit``: its own; else that of its nearest conjunct that has one; with
    none placed, a further governor of the last conjunct (``_fallback``) for all."""
    placed = [k for k in unit if chosen[k] is not None]
    one = _one_side(phrases, unit, [chosen[k] for k in placed])
    if one is not None:
        taken.difference_update(chosen[k] for k in placed if chosen[k] != one)
        return [one] * len(unit)
    if placed:
        return [chosen[k] if chosen[k] is not None else
                chosen[min(placed, key=lambda p: abs(phrases[p][1] - phrases[k][1]))] for k in unit]
    rep = phrases[unit[-1]]
    verb = _fallback(words, rep, len(unit) > 1)
    if verb is not None:
        notes.append(f"{words[rep[1]].form}: further कर्म of {words[verb].form} (choice: nearest governor)")
        taken.add(verb)
    return [verb] * len(unit)


def place_all(words: list[Word], phrases: list[Phrase], has_karma: set[int], orphans: list[tuple[list[int], int]],
              notes: list[str]) -> tuple[list[Word], set[int], list[tuple[list[int], int]]]:
    """Link every accusative phrase to its governor (see module doc). Governors already holding a कर्म
    (``has_karma``) are not free. Returns the new words, the governors holding a कर्म after it, and the
    orphans (``orphans`` and the phrases left unplaced here)."""
    taken, left = set(has_karma), list(orphans)
    chosen = _choose(words, phrases, taken)
    out = list(words)
    for unit in _units(words, phrases):
        verbs = _unit_verbs(out, phrases, unit, chosen, taken, notes)
        for k, verb in zip(unit, verbs):
            if verb is None:
                left.append((phrases[k][0], phrases[k][1]))
            else:
                out = _link(out, phrases[k], verb, notes)
        if len(unit) > 1 and any(chosen[k] is None and v is not None for k, v in zip(unit, verbs)):
            notes.append(f"{', '.join(out[phrases[k][1]].form for k in unit)}: joined by च/वा, each the कर्म of "
                         f"{', '.join(dict.fromkeys(out[v].form for v in verbs if v is not None))}")
    return out, taken, left
