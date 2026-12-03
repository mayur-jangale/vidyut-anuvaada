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
1. a phrase that names a thing: its head is a noun, or a word that is no participle and that other words
   qualify (चिरप्रविष्टम् तम् कान्तम्);
2. a lone adjective or numeral (दूरम्), a pronoun standing beside an accusative noun (पुष्पकम् तत्), or a
   phrase headed by a participle (गाहमानम् युध्यमानम्): it points to a noun named elsewhere or is used
   adverbially, so it never takes a verbal from a noun (a pronoun standing alone, तान् आदाय, names what it
   refers to and is placed with the nouns);
3. a noun of time or distance (2.3.5 कालाध्वनोरत्यन्तसंयोगे: दशयोजनम्), an accusative of extent, not a कर्म.
A phrase left over is handled as before: a further कर्म of the nearest verbal when it is joined by च/वा or
the verbal is द्विकर्मक (1.4.51), else an orphan that a verb of another half-verse may take
(``vakya_clause.wanting_object``).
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


def _tier(words: list[Word], phrase: Phrase) -> int:
    """0: अस्मद्/युष्मद्; 1: the phrase names a thing; 2: a lone qualifier; 3: a noun of time or distance
    (see the module doc)."""
    from mayur.karaka_rules import KALA_ADHVA
    from mayur.shabdabodha import FIRST_PERSON, PRONOUNS, SECOND_PERSON, lemma_class

    group, head = phrase[0], phrase[1]
    m = words[head].morph
    if m.lemma in FIRST_PERSON | SECOND_PERSON:
        return 0
    if m.lemma in KALA_ADHVA:
        return 3
    noun = not m.krt and lemma_class(m.lemma) not in ("adjective", "pronoun")  # (a rare noun has no class)
    if len(group) == 1 and (m.lemma in PRONOUNS or lemma_class(m.lemma) == "pronoun"):
        return 2 if _beside_noun(words, head) else 1  # तान् आदाय: a pronoun alone names what it refers to
    return 1 if noun or (len(group) > 1 and not m.krt) else 2  # (गाहमानम् युध्यमानम्: participles qualify)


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


def _fallback(words: list[Word], phrase: Phrase) -> Optional[int]:
    """A phrase with no free verbal: a further कर्म of the nearest one when joined by च/वा (A च B च) or when
    that verbal is द्विकर्मक (1.4.51 अकथितं च), else None (an orphan)."""
    from mayur.anvaya import pick
    from mayur.karaka_rules import DVIKARMAKA

    group, head, govs, _ = phrase
    if not govs:
        return None
    near = pick(govs, words, head)
    coordinated = any(k + 1 < len(words) and words[k + 1].form in ("च", "वा") for k in group)
    return near if coordinated or words[near].morph.root in DVIKARMAKA else None


def _link(words: list[Word], phrase: Phrase, verb: int, notes: list[str]) -> None:
    group, head, _, conjuncts = phrase
    words[head] = replace(words[head], role="कर्म", head=verb)
    for j in group:  # रामम् लक्ष्मणम् च: a conjunct shares the governor; other members qualify the head
        if j != head:
            words[j] = replace(words[j], role="कर्म", head=verb) if j in conjuncts else \
                replace(words[j], role="विशेषण", head=head)
    if conjuncts:
        notes.append(f"{words[head].form} and {', '.join(words[j].form for j in conjuncts)}: joined by च/वा, "
                     f"the same कर्म")


def place_all(words: list[Word], phrases: list[Phrase], has_karma: set[int], orphans: list[tuple[list[int], int]],
              notes: list[str]) -> None:
    """Link every accusative phrase to its governor (in place; see module doc). Governors already holding a
    कर्म (``has_karma``) are not free; those taken here are added to it. Unplaced phrases go to ``orphans``."""
    chosen: list[Optional[int]] = [None] * len(phrases)
    for level in range(4):  # see _tier
        tier = [k for k, p in enumerate(phrases) if _tier(words, p) == level]
        got = place_objects(words, [phrases[k][1] for k in tier],
                            [[g for g in phrases[k][2] if g not in has_karma] for k in tier])
        for k, g in zip(tier, got):
            chosen[k] = g
        has_karma.update(g for g in got if g is not None)
    for phrase, verb in zip(phrases, chosen):
        if verb is None:
            verb = _fallback(words, phrase)
            if verb is None:
                orphans.append((phrase[0], phrase[1]))
                continue
            notes.append(f"{words[phrase[1]].form}: further कर्म of {words[verb].form} (choice: nearest governor)")
            has_karma.add(verb)
        _link(words, phrase, verb, notes)
