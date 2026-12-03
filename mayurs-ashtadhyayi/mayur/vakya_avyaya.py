"""Where indeclinables (अव्यय) attach (part of mayur.vakya).

An indeclinable has no case ending (2.4.82 अव्ययादाप्सुपः), so no kāraka role says where it belongs; each
class of particle (निपात, 1.4.57 चादयोऽसत्त्वे) and adverb has its own place. The classes are closed lists
(the class is the rule); where a particle attaches follows the reference files' convention, said so below.

* ``particle_head`` (first pass, vakya.assign_roles): enclitics to the word they follow, negation to what it
  negates, the rest to the nearest verbal form of the half-verse.
* ``postposition_objects`` (vakya.assign_roles): the accusative of प्रति/अनु (1.4.90, 2.3.8).
* ``settle`` (karaka_links.license_words, on the final clause roles): comparison, quotation, companion,
  co-ordinating तथा, correlatives, तु, connectives, copula, and particles of nominal clauses.

Where the reference is not consistent the majority is followed and the rest stays wrong: an enclitic after
another (च एव, च अपि, एव च) goes to the word before both in four cases and to the first enclitic in four
(a tie: the word before is kept); हि goes to the predicate in four cases of six; प्रति goes to the verb with its
accusative कर्म of प्रति in two cases of three; च after an adjective goes to that adjective, once to its noun.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional

from mayur.anvaya import pick as _pick
from mayur.model import Word
from mayur.shabdabodha import PRATHAMA, lemma_class

# Particles of the whole sentence (वै, हि, ह, किल, खलु, स्म, नु): they stand second in the clause but
# say something of its action, so they go to its predicate, not to the word they lean on (reference
# convention: वै, ह, स्म and four of six हि attach to the verb).
SENTENCE = {"वै", "हि", "ह", "किल", "खलु", "स्म", "नु"}


def particle_head(words: list[Word], i: int, verbs: list[int], verbals: list[int],
                  region: dict[int, int]) -> Optional[int]:
    """First pass (vakya.assign_roles): च/वा/एव/अपि … join the word they follow (skipping other enclitics;
    the sentence particles in SENTENCE excepted); नाम after a particle goes where that particle goes; न/मा
    go to what they negate; other particles to the nearest verbal form of their half-verse (finite,
    absolutive or participle), else to a verb of their clause. ``settle`` revisits them by class."""
    from mayur.vakya import ENCLITIC, NEGATION

    if words[i].form == "नाम" and i > 0 and words[i - 1].line == words[i].line and words[i - 1].role == "अव्यय" \
            and words[i - 1].morph is not None and words[i - 1].morph.kind == "avyaya":
        return words[i - 1].head  # मा नाम … भवेत्: after a particle नाम strengthens it and goes where it goes
    if words[i].form in ENCLITIC and words[i].form not in SENTENCE and i > 0:
        j = i - 1
        while j > 0 and words[j].form in ENCLITIC and words[j].line == words[i].line:
            j -= 1
        return j
    if words[i].form in NEGATION:
        negated = negation_head(words, i)
        if negated is not None:
            return negated
    return _verbal_head(words, i, verbs, verbals, region)


def _verbal_head(words: list[Word], i: int, verbs: list[int], verbals: list[int],
                 region: dict[int, int]) -> Optional[int]:
    """The nearest verbal form of the particle's half-verse (its clause when the half-verse has two finite
    verbs), else a finite verb of its region, else the predicate of the next half-verse; None leaves it to
    the nominal-clause rules (vakya_nominal._attach_verbless)."""
    from mayur.vakya import CONNECTIVE, PREDICATE_KRT, _segment
    from mayur.vakya_clause import _connective_head

    line = words[i].line
    if _segment(words, i) is not None:
        return _segment(words, i)
    verbal_in_line = any(words[j].line == line for j in verbs + verbals)
    near = [j for j, w in enumerate(words) if j != i and w.line == line and not w.in_compound
            and (j in verbs or j in verbals or (w.morph is not None and w.morph.kind == "subanta" and w.morph.krt in PREDICATE_KRT
                                                and not (verbal_in_line and lemma_class(w.morph.lemma) == "noun")))]
    # (ददौ नित्यम् वित्तम्: beside a verb, a participle that has become a noun is no predicate)
    near = _main_actions(words, near)
    if words[i].form in CONNECTIVE:
        near = _connective_head(words, i, near, verbs, verbals)
    if near:
        return min(near, key=lambda j: (abs(j - i), j < i))
    pool = [v for v in verbs if region[words[v].line] == region[line]]
    if pool:
        return _pick(pool, words, i)
    return _next_predicate(words, i)


def _main_of(words: list[Word], j: int) -> int:
    """ततः छित्त्वा … मार्गमाणः: an absolutive's action comes before the main one (3.4.21 समानकर्तृकयोः
    पूर्वकाले), so a connective that marks the next event of the narrative goes on to the action the
    absolutive depends on."""
    seen = {j}
    while words[j].morph is not None and words[j].morph.krt in ("क्त्वा", "ल्यप्") and words[j].head is not None \
            and words[j].head not in seen:
        j = words[j].head
        seen.add(j)
    return j


def _next_predicate(words: list[Word], i: int) -> Optional[int]:
    """ततः वानरराजेन वैरानुकथनम् प्रति | रामाय आवेदितम्: a particle in a half-verse with no verbal and no verb in
    its region belongs to the clause that the next half-verse completes: it goes to that half-verse's
    finite verb, else to its nominative kṛt predicate (vakya_clause.line_predicate)."""
    from mayur.shabdabodha import is_finite
    from mayur.vakya_clause import line_predicate

    nxt = [j for j, w in enumerate(words) if w.line == words[i].line + 1]
    finite = [j for j in nxt if is_finite(words[j].morph)]
    if finite:
        return finite[0]
    return line_predicate(words, nxt[0]) if nxt else None


def _main_actions(words: list[Word], near: list[int]) -> list[int]:
    """An adverb says how, when or where the action of its clause happens (क्रियाविशेषण): a participle in an
    oblique case qualifies the noun it agrees with (समानाधिकरण), so it is passed over when the half-verse has
    a finite verb, an absolutive or infinitive, or a nominative kṛt (ददौ नित्यम् वित्तम्, तथा … संतुष्टैस्
    पूजितस्). With nothing else it may still take the adverb."""
    def oblique(j: int) -> bool:
        m = words[j].morph
        return m is not None and m.kind == "subanta" and m.vibhakti not in (PRATHAMA, None)
    main = [j for j in near if not oblique(j)]
    return main if main else near


def _next_word(words: list[Word], i: int) -> Optional[int]:
    """The next word of the half-verse that is neither a particle nor a compound member (a compound counts
    by its final member)."""
    j = i + 1
    while j < len(words) and words[j].line == words[i].line and (
            words[j].in_compound or (words[j].morph is not None and words[j].morph.kind == "avyaya")):
        j += 1
    return j if j < len(words) and words[j].line == words[i].line else None


def negation_head(words: list[Word], i: int) -> Optional[int]:
    """न/मा negate what follows them in their clause (नञ्, a निपात 1.4.57; मा with the verb, 3.3.175 माङि लुङ्):
    the finite verb after it, quoted speech included (मा … भवेत् इति), else a nominative kṛt predicate; a
    second न/मा before the verb begins a clause of its own (न वातजम् भयम् … | न अप्सु मज्जन्ति). With no verb
    of its own it denies the nominative right after it (न संशयस्, न अतः पुण्यतरम् दानम्), unless that word is
    the agent of a verb of the half-verse. None: no rule applies (the general one for particles decides)."""
    from mayur.vakya import NEGATION, PREDICATE_KRT
    from mayur.shabdabodha import is_finite, karta_agrees

    line = words[i].line
    stop = next((j for j in range(i + 1, len(words)) if words[j].line == line and words[j].form in NEGATION),
                len(words))
    own = [j for j in range(i + 1, stop) if words[j].line == line and is_finite(words[j].morph)]
    own = own or [j for j in range(i + 1, stop) if words[j].line == line and not words[j].in_compound
                  and words[j].morph is not None and words[j].morph.kind == "subanta"
                  and words[j].morph.krt in PREDICATE_KRT and words[j].morph.vibhakti == PRATHAMA]
    if own:
        return own[0]
    nxt = _next_word(words, i)
    if nxt is None or nxt >= stop or words[nxt].morph is None or words[nxt].morph.kind != "subanta" \
            or words[nxt].morph.vibhakti != PRATHAMA:
        return None
    finite = [v for v, w in enumerate(words) if w.line == line and is_finite(w.morph)]
    return None if any(karta_agrees(words[nxt].morph, words[v].morph) for v in finite) else nxt


def _particles(words: list[Word]) -> list[int]:
    """Indices of the indeclinables that took the role अव्यय (the इति of quoted speech among them)."""
    return [i for i, w in enumerate(words) if w.role == "अव्यय" and w.morph is not None and w.morph.kind == "avyaya"
            and not w.in_compound]


def _verbless_line(words: list[Word], line: int) -> bool:
    """A half-verse with no finite verb, no absolutive or infinitive and no kṛt predicate (क्रिया)."""
    from mayur.shabdabodha import is_finite, is_nonfinite

    return not any(w.line == line and (is_finite(w.morph) or is_nonfinite(w.morph) or w.role == "क्रिया")
                   for w in words)


def nominal_clause_head(words: list[Word], i: int) -> Optional[int]:
    """In a nominal clause (no verb, अस्ति understood) the predicate stands for the verb: a particle or adverb
    of such a half-verse goes to the nominative predicate (विधेय) after it (अत्र अपि प्रधानाङ्गम् राजा;
    यत् च न अन्यमनाः रामः), else to the subject, the root of the clause (तत्त्वम् एव अत्र मे गतिः). The
    reference attaches them so; Pāṇini gives no rule for where a निपात belongs."""
    from mayur.vakya import ENCLITIC, NEGATION

    w = words[i]
    if (w.form in ENCLITIC and w.form not in SENTENCE) or w.form in NEGATION or w.form == "इति" \
            or not _verbless_line(words, w.line):
        return None
    mates = [j for j, x in enumerate(words) if x.line == w.line and not x.in_compound and x.morph is not None
             and x.morph.vibhakti == PRATHAMA]
    after = [j for j in mates if j > i and words[j].role == "विधेय"]
    roots = [j for j in mates if words[j].role == "कर्ता" and words[j].head is None]
    return after[0] if after else _pick(roots, words, i) if roots else None


# तसिल् ablatives of pronouns (5.3.7 पञ्चम्यास्तसिल्): अतस् 'than this, after this', इतस्, ततस्, यतस्, कुतस्
ABLATIVE_ADVERB = {"अतस्", "इतस्", "ततस्", "यतस्", "कुतस्"}
# words that take the ablative of what they are compared with or differ from: अन्य, इतर, ऋते, आरात् and the
# words of direction and time (2.3.29 अन्यारादितरर्तेदिक्छब्दाञ्चूत्तरपदाजाहियुक्ते), and the distinguished
# (2.3.42 पञ्चमी विभक्ते); comparatives by suffix (5.3.57 तरप्, ईयसुन्; 5.3.60-64 श्रेयस्, ज्यायस् …)
DIFFERENCE = {"अन्य", "इतर", "ऋते", "आरात्", "पूर्व", "पर", "अपर", "उत्तर", "दक्षिण", "अवर", "विशिष्ट",
              "भिन्न", "अधिक", "श्रेयस्", "ज्यायस्", "भूयस्", "प्रेयस्", "कनीयस्"}


def compared_head(words: list[Word], i: int) -> Optional[int]:
    """न अतः पुण्यतरम् दानम्, वीर्याणि अतः परम्: a तसिल् ablative right before a comparative or a word of
    difference is the standard of comparison of that word (2.3.42, 2.3.29), not an adverb of the verb."""
    j = i + 1
    if words[i].form not in ABLATIVE_ADVERB or j >= len(words) or words[j].line != words[i].line \
            or words[j].in_compound or words[j].morph is None or words[j].morph.kind != "subanta":
        return None
    m = words[j].morph
    names = {m.lemma, m.stem}
    comparative = any(n.endswith(("तर", "ईयस्")) for n in names if n)
    return j if comparative or names & DIFFERENCE else None


def quote_head(words: list[Word], i: int) -> Optional[int]:
    """इति closes the words quoted before it (इति, a निपात 1.4.57, of the end of what is said or named): it
    goes to their predicate, a finite verb or a nominative kṛt before it in its half-verse (दृष्टा सीता इति),
    else to the quoted word itself (पद्मकूटम् इति ख्यातम् 'known as Padmakūṭa'), not to the verb of saying
    or naming that follows or goes before."""
    from mayur.shabdabodha import is_finite
    from mayur.vakya import PREDICATE_KRT

    if words[i].form != "इति" or i == 0 or words[i - 1].line != words[i].line or words[i - 1].morph is None:
        return None
    before = [j for j in range(i) if words[j].line == words[i].line and not words[j].in_compound
              and (is_finite(words[j].morph) or (words[j].morph is not None and words[j].morph.kind == "subanta"
                                                 and words[j].morph.krt in PREDICATE_KRT
                                                 and words[j].morph.vibhakti == PRATHAMA))]
    from mayur.vakya_link import SPEECH

    said = [j for j in before if (words[j].morph.root or "") in SPEECH]  # उवाच … धर्मस् इति: saying is no quote
    before = [j for j in before if not said or j > said[-1]]
    return before[-1] if before else i - 1


WITH = {"सह", "साकम्", "सार्धम्", "समम्"}  # 2.3.19 सहयुक्तेऽप्रधाने: they take the तृतीया of the companion
REACH = 2  # words, as karaka_links.UPAPADA_REACH


def companion_head(words: list[Word], i: int) -> Optional[int]:
    """सह परस्त्रिया, तया समम्: सह and its synonyms mark the instrumental beside them as the companion, the
    subordinate partner of the action (2.3.19). When that instrumental took a role of the verb (beside a passive
    verb: नरः सह स्त्रिया दृश्यते), the particle goes to it, as the reference attaches it. When licensing already
    made the instrumental the सम्बन्ध of the particle (सीतया सह गच्छति), the particle governs it and keeps its
    verb: attaching it to its own dependent would make a cycle."""
    if words[i].form not in WITH:
        return None
    near = [j for j in range(max(0, i - REACH), min(len(words), i + REACH + 1))
            if j != i and words[j].line == words[i].line and not words[j].in_compound
            and words[j].morph is not None and words[j].morph.kind == "subanta" and words[j].morph.vibhakti == "तृतीया"]
    if not near or any(words[j].head == i for j in near):
        return None
    return min(near, key=lambda j: (abs(j - i), j < i))


def likewise_head(words: list[Word], i: int) -> Optional[int]:
    """उपलब्धिः च तथा ख्यातिः, अश्वमेधशतैः … तथा बहुसुवर्णकैः: तथा between nominals of one case, with no
    finite verb of its own after it, joins the next one to the earlier ones as च does (समुच्चय) and goes to
    that nominal (to the noun an agreeing word before it qualifies: तथा अन्ये च अपि राक्षसाः). Otherwise it
    is the adverb of manner 'so' and goes to its verb (तथा एव … प्रतिपद्यते)."""
    from mayur.shabdabodha import is_finite

    if words[i].form != "तथा":
        return None
    j = _next_word(words, i)
    if j is None or words[j].morph is None or words[j].morph.kind != "subanta" or not words[j].morph.vibhakti \
            or any(k > i and w.line == words[i].line and is_finite(w.morph) for k, w in enumerate(words)):
        return None
    case = words[j].morph.vibhakti
    if not any(not w.in_compound and w.morph is not None and w.morph.kind == "subanta" and w.morph.vibhakti == case
               for w in words[:i]):
        return None
    h = words[j].head
    if words[j].role == "विशेषण" and h is not None and h > j and words[h].line == words[j].line:
        return h
    return j


def correlative_head(words: list[Word], i: int) -> Optional[int]:
    """यदा … संसृजेत तदा … कार्या: the correlative adverb belongs to the main clause, so it goes to the first
    predicate after it that is not the verb of its relative (यत्तदोर्नित्यसम्बन्धः; 8.1.66 names the relative
    clause subordinate). यथा कृतयुगे तथा: a relative adverb with no verb before its correlative goes to it."""
    from mayur.vakya_link import CORRELATIVE_ADVERB

    form, line = words[i].form, words[i].line
    if form in CORRELATIVE_ADVERB:
        nxt = next((j for j in range(i + 1, len(words)) if words[j].line == line
                    and words[j].form in CORRELATIVE_ADVERB[form]), None)
        between = range(i + 1, nxt) if nxt is not None else ()
        if nxt is not None and not any(words[j].role == "क्रिया" for j in between) and _verbless_line(words, line):
            return nxt
        return None
    relatives = [j for j in range(i) if words[j].form in CORRELATIVE_ADVERB
                 and form in CORRELATIVE_ADVERB[words[j].form] and words[j].head is not None]
    if not relatives or words[relatives[-1]].head != words[i].head:
        return None
    own = words[relatives[-1]].head
    main = [j for j in range(i + 1, len(words)) if words[j].role == "क्रिया" and j != own and not words[j].in_compound]
    return main[0] if main else None


def contrast_head(words: list[Word], i: int) -> Optional[int]:
    """तु sets the topic of its clause against what went before (nipāta 1.4.57): it goes to the agent of its
    half-verse (राघवः प्रत्ययार्थम् तु …), of its own clause when the half-verse has a predicate, the one nearest
    it (सौमित्रिः तु … जगाम; not जाने अहम् … शक्यम् तु किम् मम); with no agent, to the phrase it follows, the
    noun that phrase qualifies (दशमे अहनि तस्मिन् तु). (Reference convention; choice of the nearest by position.)"""
    if words[i].form != "तु" or i == 0 or words[i - 1].line != words[i].line:
        return None
    line = words[i].line
    preds = [j for j, w in enumerate(words) if w.line == line and w.role == "क्रिया" and not w.in_compound]
    own = min(preds, key=lambda j: (abs(j - i), j > i)) if preds else None
    agents = [j for j, w in enumerate(words) if w.line == line and w.role == "कर्ता" and (own is None or w.head == own)]
    if agents:
        return _pick(agents, words, i)
    j, h = i - 1, words[i - 1].head
    if words[j].role == "विशेषण" and h is not None and words[h].line == line and words[h].morph is not None \
            and words[h].morph.kind == "subanta":
        return h
    return j


def connective_head(words: list[Word], i: int) -> Optional[int]:
    """ततः छित्त्वा … मार्गमाणः: a connective left on an absolutive goes on to the action the absolutive
    depends on (3.4.21; see _main_of), now that licensing has given the absolutive its governor."""
    from mayur.vakya import CONNECTIVE

    h = words[i].head
    if words[i].form not in CONNECTIVE or h is None:
        return None
    main = _main_of(words, h)
    return main if main != h else None


PARTICIPLE = {"क्त", "क्तवतु", "शतृ", "शानच्", "चानश्"}


def copula_head(words: list[Word], i: int) -> Optional[int]:
    """सुग्रीवः शङ्कितः च आसीत् नित्यम्: beside the copula (अस्, भू: it only says that the subject is so) an
    adverb qualifies what is predicated, the participle that is the विधेय of the clause ('was always
    doubtful'), not the copula itself. Particles of other classes keep their own rules."""
    from mayur.shabdabodha import COPULA
    from mayur.vakya import CONNECTIVE, ENCLITIC, NEGATION

    w, h = words[i], words[i].head
    if w.form in ENCLITIC | NEGATION | SENTENCE | CONNECTIVE or w.form == "इति" or h is None \
            or words[h].morph is None or words[h].morph.kind != "tinanta" or words[h].morph.root not in COPULA:
        return None
    preds = [j for j, x in enumerate(words) if x.line == w.line and x.role == "विधेय" and not x.in_compound
             and x.morph is not None and x.morph.krt in PARTICIPLE and x.morph.vibhakti == PRATHAMA]
    return _pick(preds, words, i) if preds else None


CLASS_RULES = (compared_head, quote_head, companion_head, likewise_head, correlative_head, contrast_head,
               connective_head, copula_head)


def postposition_objects(words: list[Word], notes: list[str]) -> None:
    """वैरानुकथनम् प्रति, वालिवधम् प्रति: प्रति and अनु standing after an accusative are कर्मप्रवचनीय (1.4.90) and
    govern it (2.3.8 कर्मप्रवचनीययुक्ते द्वितीया); the reference marks that accusative कर्म of the particle and
    the particle अव्यय of the verb. The particle's own head is left as the general rule set it."""
    from mayur.karaka_rules import KARMAPRAVACANIYA

    for i in _particles(words):
        j = i - 1
        if words[i].form not in KARMAPRAVACANIYA or j < 0 or words[j].line != words[i].line or words[j].in_compound \
                or words[j].morph is None or words[j].morph.kind != "subanta" or words[j].morph.vibhakti != "द्वितीया":
            continue
        words[j] = replace(words[j], role="कर्म", head=i)
        notes.append(f"{words[j].form}: द्वितीया with the कर्मप्रवचनीय {words[i].form} (1.4.90, 2.3.8)")


def _below(words: list[Word], j: int, i: int) -> bool:
    """Word ``j`` depends on word ``i``, directly or through others (attaching ``i`` to it would be a cycle)."""
    seen = set()
    while j is not None and j not in seen:
        if j == i:
            return True
        seen.add(j)
        j = words[j].head
    return False


def settle(words_in: list[Word], notes: list[str]) -> list[Word]:
    """New words with the particles re-attached by their class (the class rules first, then the nominal clause).
    Run by karaka_links.license_words once the clause roles are final (kṛt predicates promoted, the subjects of
    nominal clauses set) and before the clauses are linked."""
    words = list(words_in)
    for i in _particles(words):
        head = next((h for h in (rule(words, i) for rule in CLASS_RULES) if h is not None), None)
        head = head if head is not None else nominal_clause_head(words, i)
        if head is not None and head != words[i].head and not _below(words, head, i):
            words[i] = replace(words[i], head=head)
            notes.append(f"{words[i].form}: अव्यय attached to {words[head].form} by its class (vakya_avyaya)")
    return words
