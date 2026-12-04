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

The phrases are placed in three tiers, each with the verbals the earlier ones left free: अस्मद्/युष्मद्
first, which name the speaker and the one addressed (a noun of their case beside them names them again: त्वाम्
राजानम् नमामि, apposition, vakya_personal, and does not take their verbal); then every other phrase; last a
noun of time or distance (2.3.5 कालाध्वनोरत्यन्तसंयोगे: दशयोजनम्), an accusative of extent, not a कर्म.

A phrase is a conjunct of a coordination only when it names a thing (``_names_thing``): अस्मद्/युष्मद्, a noun,
a pronoun standing alone (तान् आदाय), or a phrase whose head other words qualify and that is no participle
(चिरप्रविष्टम् तम् कान्तम्); not a lone adjective, numeral or participle, a pronoun beside an accusative noun
(पुष्पकम् तत्), or a noun of time or distance. Phrases joined by च/वा (A B च, A च B च) are one coordination,
whatever the gender of each (which keeps them apart as agreement groups): a conjunct left without a governor
takes the role and the governor of its conjunct (रामः सीताम् लक्ष्मणम् च ददर्श: both are the कर्म of ददर्श).
Where the conjuncts found verbals of their own on both sides of the coordination, both links stand
(निवेदयित्वा अभिज्ञानम् प्रवृत्तिम् च निवेद्य च: च joins the two absolutive clauses); where those verbals all
stand on one side, the coordination is one कर्म, of the verbal nearest to it (सीताम् च रामम् च दृष्ट्वा जगाम:
both are the कर्म of दृष्ट्वा). A phrase left over is handled as before: a further कर्म of the nearest verbal
when it is joined by च/वा (then its conjuncts with it) or the verbal is द्विकर्मक (1.4.51), else an orphan that
a verb of another half-verse may take (``vakya_clause.wanting_object``).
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
        return not _beside_noun(words, head)  # तान् आदाय: a pronoun alone names what it refers to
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


def _adjacent(words: list[Word], a: list[int], b: list[int]) -> bool:
    """Phrase ``b`` follows ``a`` in its half-verse with only compound members or च/वा between."""
    lo, hi = max(a), min(b)
    return lo < hi and words[lo].line == words[hi].line and all(
        words[j].in_compound or words[j].form in CONJUNCTION for j in range(lo + 1, hi))


def _units(words: list[Word], phrases: list[Phrase]) -> list[list[int]]:
    """Phrases (indices) of one coordination: a run of adjacent phrases that name things (``_names_thing``)
    whose last one is followed by च/वा (A B च, A च B च); every other phrase stands alone. In text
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
        last = phrases[run[-1]][0]
        closed = max(last) + 1 < len(words) and words[max(last) + 1].form in CONJUNCTION
        out += [run] if len(run) > 1 and closed else [[k] for k in run]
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
    """0: अस्मद्/युष्मद्; 2: a noun of time or distance; 1: every other phrase (see the module doc)."""
    from mayur.karaka_rules import KALA_ADHVA
    from mayur.shabdabodha import FIRST_PERSON, SECOND_PERSON

    m = words[phrase[1]].morph
    if m.lemma in FIRST_PERSON | SECOND_PERSON:
        return 0
    return 2 if m.lemma in KALA_ADHVA else 1


def _choose(words: list[Word], phrases: list[Phrase], taken: set[int]) -> list[Optional[int]]:
    """The governor of each phrase, tier by tier (``_tier``), each with the verbals earlier tiers left free;
    ``taken`` (a local set) grows."""
    chosen: list[Optional[int]] = [None] * len(phrases)
    for level in range(3):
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
