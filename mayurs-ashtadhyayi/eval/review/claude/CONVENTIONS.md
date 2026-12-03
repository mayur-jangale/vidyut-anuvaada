# Reference annotation conventions: roles, heads, compounds, anvaya, English

These are the conventions for the reference annotation of kāraka roles, heads, compounds, prose
order and English that is added on top of the DCS word split. They are inferred from the two
TUNING files. Annotate as a careful Sanskrit reader would, not as any software would.

Citations: **R43** = `eval/review/claude/ramayana_bala1_041_079_A.json`, verse key 43 (id रामायण १.१.४३);
**D2** = `eval/review/claude/dev_pool_001_060_A.json`, key 2 (id महाभारत ९१३७.५). `show` prints the id.
The notes files next to them (`notes_*_A.txt`) hold the same blocks as plain text.

**Independence.** Never run the pipeline, `python -m mayur`, `eval/*.py` or any `mayur.*` analysis on
the verses you annotate. The only script you run is `scripts/annotate_tool.py` (`skeleton`, `show`,
`apply`). Open no reference file other than the two TUNING files above and your own.

---------------------------------------------------------------------------------------------------
## 1. Workflow and the notes block

    cd /home/user/vidyut-anuvaada/mayurs-ashtadhyayi && export MAYUR_DATA_DIR=$PWD/data && ulimit -v 9000000
    python scripts/annotate_tool.py skeleton --source <ramayana | samples file> --verses 101-120 --out <your.json>
    python scripts/annotate_tool.py show  --file <your.json> --verse 101-120
    python scripts/annotate_tool.py apply --file <your.json> --notes <your_notes.txt>

`show` lists the words with their index (0-based, counted across all lines of the verse). All
indices in a block are these positions. Words marked `(compound member)` are non-final compound
members in the gold split; the final member is the word that carries the case ending.

One block per verse. `# verse N` uses the skeleton key (the verse number for `--source ramayana`,
otherwise the 1-based position in the samples file). Real block (R43):

    # verse 43
    roles: 0=कर्म>3 1=अव्यय>0 2=विशेषण>0 3=पूर्वकालक्रिया>11 4=विशेषण>7 5=पूर्वकालक्रिया>11 6=अव्यय>5 7=कर्म>5 8=कर्ता>11 9=समासपूर्वपद>10 10=विशेषण>8 11=क्रिया>- 12=समासपूर्वपद>13 13=विशेषण>8
    compounds: 9,10=तत्पुरुष|शोकेन संतप्तः ; 12,13=बहुव्रीहि|आकुलानि इन्द्रियाणि यस्य सः
    anvaya: 9 10 12 13 8 0 1 2 3 7 4 5 6 11
    english: Having seen the vulture slain, and having heard that Maithilī [was] carried off, Rāghava, burning with grief, his senses agitated, lamented.
    issues: निहतम् (2) and हृताम् (4) are predicative (object complements of दृष्ट्वा / श्रुत्वा), marked विशेषण.

Field rules (the parser reads one line per field and splits it at the first `:`):
- `roles:` space-separated `index=ROLE>head`; `head` is an index or `-` (clause root). No spaces
  inside an item. **Every word gets a role**, including particles and compound members.
- `compounds:` `i,j,k=TYPE|vigraha`, several joined by ` ; `. Members contiguous, final included.
  Leave the line as `compounds:` when there are none. Never put `;` inside a vigraha.
- `anvaya:` a permutation of all indices (every index exactly once).
- `english:` required, one line.
- `issues:` optional, one line (see §7).
- Never wrap a field over two lines: a continuation line is silently lost or misread.

`apply` checks: role names (those in `mayur/terms.py`), heads in range and not self, compound
types, contiguous members, anvaya permutation, english present. It does **not** check: cycles in
heads, that each verse has a root, that समासपूर्वपद words are inside a listed compound, that a
compound final has a sentence role, or that विधेय points to a noun. Check these yourself (§9).
Re-running `apply` replaces compounds, anvaya, english and issues with the block's (empty if
absent), but a word whose role you leave out keeps its old role: always give the full roles line.

Allowed compound types: तत्पुरुष, कर्मधारय, द्वन्द्व, बहुव्रीहि, अव्ययीभाव, नञ्-तत्पुरुष, नञ्-बहुव्रीहि,
उपपद-तत्पुरुष, द्विगु, अज्ञात.

---------------------------------------------------------------------------------------------------
## 2. Compounds

- Every non-final member: `समासपूर्वपद>final`, pointing to the **final member** of the whole
  compound, never to the next member (all 214 members in the two files). D5: `0..3=समासपूर्वपद>4`;
  D36: members 8..13 all `>14`.
- The final member carries the role of the whole compound in the sentence (R43 शोकसंतप्तः:
  `10=विशेषण>8`; R49 वानरराजेन: `2=कर्ता>7`; bahuvrīhi finals are विशेषण of the noun they describe).
- A word outside the compound may depend on a member (sāpekṣa): D5 महात्मनः `14=सम्बन्ध>15` (तनुरुह).
  R55 तद्राज्ये: तत् `8=सम्बन्ध>9`, listed as no compound.
- **Type = the outermost relation** between the last member and everything before it. Inner
  compounds are named in parentheses inside the vigraha.
- **Vigraha** = laukika vigraha in Devanagari with case endings, as a reader would gloss it:
  - तत्पुरुष: governing case + final: `कालेन चोदितः` (R41), `वानराणां राजा` (R49), `धर्मे निपुणा` (R46),
    `रामेण सहितः` (R53), prādi `अतिशयेन दारुणम्` (D23), `सुष्ठु प्रतिष्ठितः` (D45).
  - कर्मधारय: qualifier + noun in agreement: `महान् कपिः` (R53), `कृतं युगम्` (R73);
    upamāna-KDh `हेम इव पिङ्गलः` (R54).
  - बहुव्रीहि: relative form agreeing with the referent: `महान्तौ बाहू यस्य सः` (R45),
    `आकुलानि इन्द्रियाणि यस्य सः` (R43), `मुक्ता लज्जा यया सा` (D23), `आयते लोचने यस्याः ताम्` (D23),
    `वरः दत्तः यस्मै सः` (D58); with स/सह: `गन्धर्वैः सह वर्तमानाः` (D2); comparison
    `अर्णवस्य आकारः इव आकारः यस्य तम्` (D21).
  - द्वन्द्व: `पुत्राश्च पौत्राश्च` (R78), `कामः च मन्युः च` (D16); samāhāra `शाखाः च स्कन्धः च (समाहारः)` (D45).
  - उपपद-तत्पुरुष: `पापं हन्ति इति` (R77), `वातात् जायते इति` (R73), `आत्मानं जानाति इति` (D48).
  - द्विगु: `दशानां योजनानां समाहारः` (R51). नञ्-तत्पुरुष: `न संकीर्णम्` (D22).
  - Nested: `शतं योजनानि (शतयोजनम्) विस्तीर्णः` (R57); `दुर्भिक्षात् भयं (दुर्भिक्षभयम्), तेन वर्जितः` (R71);
    `वृष्णीनाम् अन्धकानां च (द्वन्द्व) पुरम्` (D33); `भीष्मार्जुनयोः (भीष्मः च अर्जुनः च, द्वन्द्व) समागमः` (D60).
- **Prefixes the gold split off as separate words** (स/सह of a सह-bahuvrīhi, सु, अति, नञ् अ/अन्, आ of
  आकण्ठ): treat as a compound member (`समासपूर्वपद>final`) and list the compound
  (D2 सगन्धर्वाः, D21 सहपूर्वजः, D22 असंकीर्णम्, D23 अतिदारुणम्, D25 सुमहामतिः, D36 सकुटुम्बकः, आकण्ठ...).
  Note the split in `issues`. A real separate word stays separate: D35 `सह परस्त्रिया` (§4.6).
- Words the gold keeps whole (धर्मचारिणी R46, कृतकृत्य R68, पादाङ्गुष्ठ R51, शस्त्रभृत् D32) get **no**
  compound entry; mention them in `issues` only if useful.
- If the gold wrongly marks a word as a compound member, annotate it as a separate word and say so
  (D40: gold एतद्वश्यायाः, annotated एतत् `2=कर्म>0`). Duplicated gold tokens are all treated as members
  of the one word (D29 भर्तृवल्लभतया: 7..11 `समासपूर्वपद>12`).

---------------------------------------------------------------------------------------------------
## 3. Roles and their heads

Roles are assigned by **kāraka meaning**, not by surface case: in a passive the nominative patient
is कर्म and the instrumental agent कर्ता.

| role | use it for | head |
|---|---|---|
| क्रिया | finite verb; a participle, क्तवतु, gerundive or infinitive that is the only predicate of its clause (R47 पूजितः, संगतः; R70 अवाप्तवान्; D18 कार्या; D40 शक्यम्; D45 विमर्दितुम्); lexicalised adjective used as predicate (R45 स्वर्गतः) | `-` for a main-clause root; otherwise the word its clause depends on (§4.9, §4.12) |
| कर्ता | agent: nominative subject of an active or intransitive verb/participle; instrumental agent of a passive verb or participle (R47 शबर्या>पूजितः, D13 तेन>पूजितः, R68 सर्वदैवतैः>पूजितः); instrumental प्रयोज्यकर्ता of a causative (R42 मायाविना>अपवाह्य); subject of a verbless clause (head `-`) | its verb/participle |
| कर्म | object; nominative patient of a passive (R47 रामः>पूजितः, D35 नरः>प्राप्यते, D43 रावणः>श्रूयते, D59 रथः>विधीयताम्) or gerundive (D18 इष्टिः>कार्या); goal of motion (R41 पदम्>जगाम, R56 दिशः, D32 अयोध्याम्); accusative प्रयोज्यकर्ता (R65 नलम्>अकारयत्); both objects of ब्रू (D53); object of a desiderative adjective (R56 जनकात्मजाम्>दिदृक्षुः); noun governed by प्रति/ऋते (R49, R62) | its verb, participle, absolutive, infinitive, adjective or postposition |
| करण | every non-agent instrumental: means (R51 पादाङ्गुष्ठेन), accompaniment (R47 हनुमता>संगतः, R70 भ्रातृभिः>सहितः), cause (R54 नादेन, D29 तया), respect (R45 रूपेण>विकृतम्, R50 वीर्येण>शङ्कितः), with प्रमुच्यते (R77) | the verb/participle/adjective it completes |
| सम्प्रदान | dative recipient/addressee (R49 रामाय>आवेदितम्, R62 रामाय>आख्यातुम्, D18 अग्नये>कार्या); dative with नमः (D48 ते>नमः); genitive used for the dative of the person told (R46 अस्य>कथयामास); ते with शप् (D46) | verb (or नमः) |
| अपादान | every ablative: source (R69 देवताभ्यः>प्राप्य), "on the word of" (R48 वचनात्>समागतः), the feared (D6 मत्कोपात्>बिभेषि), cause/manner (D24 वेगात्, R49 प्रणयात्) | verb/absolutive |
| अधिकरण | locative of place, time, sphere (R47 तीरे>संगतः, R50 राघवे>शङ्कितः, D2 मासि मासि both >verb, D30 अग्रे>तस्थौ); both parts of a locative absolute (§4.8) | verb, participle or adjective |
| सम्बन्ध | genitive depending on a noun (R42 रामस्य>भार्याम्), on a compound member (D5), object genitive of a verbal noun (D38 तेषाम्>करणम्), genitive of interest (D37), genitive with a predicate adjective/participle (D12 तयोः>आयत्तम्, D15 शराणाम्>अनृणः), genitive agent of a gerundive (D40 मम>शक्यम्) | the governing word |
| विशेषण | attribute: adjective, attributive participle, demonstrative, numeral, apposition, epithet, bahuvrīhi final, relative pronoun used with a noun (D3 यः>नरः); accusative object complement (§4.3) | the noun qualified; with no noun, the finite verb (R44 मार्गमाणः>संददर्श) or the participle predicate (D54) |
| विधेय | predicate nominal of a verbless clause or of a copula (R71, R72 अविधवाः>नार्यः, R50 शङ्कितः>सुग्रीवः); nominative complement of a passive verb of making/hearing (D22 असंकीर्णम्, D43 पराजितः, D59 सज्जः) | the **noun it is predicated of**, never the verb |
| पूर्वकालक्रिया | absolutive (क्त्वा/ल्यप्) | the verb whose agent it shares (R59: three absolutives >मर्दयामास); `-` if that verb is outside the verse, other absolutives chained to it (R74 इष्ट्वा>दत्त्वा>-) |
| तुमर्थ | infinitive of purpose or with अर्ह्/शक् (R62 आख्यातुम्>आयात्, D10 वीक्षितुम्>प्राविशत्, D4 भवितुम्>अर्हति, D46 शङ्कितुम्>अर्हसि) | governing verb; if it is outside the verse, the infinitive is `क्रिया>-` (D45) |
| सम्बोधन | vocative (R46 राघव, D2 जनेश्वर, D8 महाबाहो, D52 मारिष) | the verb of the clause it addresses (inside a quote: the quoted verb, R46 >अभिगच्छ) |
| अव्यय | indeclinables, particles, adverbs, postpositions; adverbial accusatives: R42 दूरम्, R51 प्रत्ययार्थम्, दशयोजनम्, R76 time durations, R74 विधिपूर्वकम्, D39 सत्वरम्, D51 परम्; किम् as "why" or question marker (D23, D6) | §4.5 |
| समासपूर्वपद | non-final compound member | the compound's final member |
| भावलक्षण | defined in `terms.py` but **never used** in the tuning files; do not use it (locative absolutes take अधिकरण, §4.8). This is a choice. | — |

---------------------------------------------------------------------------------------------------
## 4. Decisions to make the same way

### 4.1 Roots (head `-`)
Each independent clause has exactly one root: its finite verb; else its participle, gerundive or
infinitive predicate (`क्रिया>-`); else, in a verbless clause, its subject (`कर्ता>-`). A verse may have
several roots (R45 ददाह, स्वर्गतः; R47 पूजितः, संगतः; D46 three). Also `-`: an absolutive whose finite
verb is in the next verse (R74 दत्त्वा), and the relative pronoun of a verbless relative clause whose
main clause is in another verse (D31 यः).

### 4.2 Head of a nominal group
- Noun heads; adjectives, participles, numerals (R52 सप्त>सालान्) and demonstratives are विशेषण>noun,
  even when far apart (R45 तम्>कबन्धम्).
- **Proper name heads** over the common noun/title in apposition, whatever the order: R47 रामः
  (दशरथात्मजः विशेषण), R54 सुग्रीवः (हरिवरः), R57 सम्पातेः (गृध्रस्य), R58/R62/R66 लङ्काम् (पुरीम्),
  R66 विभीषणम् (राक्षसेन्द्रम्), D23 दशरथः (राजा), D41 भानुम् (देवम्), D58 लवणः (तनयः, दानवः). `नाम` after a
  name: `अव्यय>name` (R45, D58). (Minority, do not follow: R42/R44 गृध्रं जटायुषम्, D20 पुत्रं शृङ्गिणम्,
  D56 सुतां भद्राम्, where the common noun heads.)
- Demonstrative + noun: noun heads (R53 सः>कपिः, D27 सः>वनस्पतिः, D36 सः>हरिशर्मा). Personal pronoun
  heads over सः and titles (D8 अहम्; सः, भर्ता >अहम्).
- Pronoun with only epithets (bahuvrīhi or metaphorical titles), no noun: the **pronoun heads**
  (R46 सः ← महातेजाः, शत्रुसूदनः; R56 सः ← वानरर्षभः, दिदृक्षुः; R63 सः ← अमेयात्मा).
- No noun at all: the first substantivised adjective/participle heads, the rest are विशेषण to it
  (D16 मूढाः; D24 विवर्धता ← बलवता; D10 प्रिया; D58 युद्धशौण्डेन). सर्व + तद् without noun: सर्वम् heads (R48).
- A list of names of one entity: the first heads, the rest विशेषण (D11). Coordinated distinct
  nouns each take the same role to the verb (R52 सालान्, गिरिम्, रसातलम् all कर्म>बिभेद; D26 three कर्ता).

### 4.3 विधेय vs विशेषण; verbless clauses; the copula
- Verbless clause: subject `कर्ता>-`, predicate(s) `विधेय>subject`: R77 इदम् ← पवित्रम्, पापघ्नम्, पुण्यम्,
  संमितम्; D4 दानम् ← पुण्यतरम्; D39 राजा ← प्रधानाङ्गम्; D40 तत्त्वम् ← गतिः. (A verbless यत् content clause hangs its
  subject on the main verb: D57 रामः कर्ता>भाषितम्, अन्यमनाः विधेय>रामः.)
  Subject = the referential term (pronoun, name, noun with demonstrative); predicate = what is said of it.
- Existential "there is (no) X": X is `कर्ता>-` with no विधेय (R73 भयम्, D15 संशयः, D27 तीर्थम्).
  नमः + dative: नमः `कर्ता>-`, dative `सम्प्रदान>नमः` (D48, D50).
- With a finite copula (अस्, भू): copula `क्रिया`, subject `कर्ता>copula`, predicate `विधेय>subject`
  (R50 सुग्रीवः ← शङ्कितः, आसीत्; R72 नार्यः ← अविधवाः, भविष्यन्ति; D12; D15 अहम् ← अनृणः, अस्मि; D55 सा ← आरूढा, भवेत्).
- Attributes inside the same clause stay विशेषण (R72 पतिव्रताः>नार्यः beside विधेय अविधवाः).
- Nominative complement of a passive verb of making/hearing/naming: `विधेय>the nominative`
  (D22 असंकीर्णम्>चातुर्वर्ण्यम् with कृतम्; D43 पराजितः>रावणः with श्रूयते; D59 सज्जः>रथः); a name with इति:
  `विधेय` (D47 पद्मकूटम्, इति>पद्मकूटम्).
- Accusative object complement with an active verb or absolutive: `विशेषण>the object`
  (R43 निहतम्, हृताम्; R63 प्रदक्षिणम्>रामम्; R66 राक्षसेन्द्रम्>विभीषणम्). D33 निष्पुरुषान् used विधेय: minority.

### 4.4 Participles as predicates; passives
- Attributive participle: `विशेषण>noun` (R41 कालचोदितः>रावणः, D2 ब्राह्मणसेवितम्>तीर्थम्). Its own
  arguments attach to it (R44 वने, सीताम् >मार्गमाणः; R58 अशोकवनिकाम्>गताम्).
- Participle qualifying the unexpressed subject of a finite verb: `विशेषण>finite verb`
  (R44 मार्गमाणः, R52 जनयन्, R64 सुग्रीवसहितः, D6 विप्रमोहिता, D13 पूजितः, दक्षिणामुखः, D46 पश्यन्ती).
- Participle as the only predicate of a clause: `क्रिया` (R47, R48 समागतः, R49 आवेदितम्, D8 गतः, D21
  अवतीर्णः, D39 कृतः, क्षिप्तः, हता ...). Intransitive/कर्तरि क्त: the nominative is कर्ता (R48 रामः,
  D8 अहम्). Passive: nominative = कर्म, instrumental = कर्ता (R47, D58). Impersonal भावे क्त: R50
  प्रतिज्ञातम्, D39 उक्तम् (`क्रिया`, instrumental कर्ता).
- Exception: a verbless descriptive clause built from a series of state predicates (participles
  mixed with adjectives) keeps them all `विधेय>subject` (R71 मुदितः, तुष्टः, पुष्टः, वर्जितः beside धार्मिकः;
  D31 युक्तः). A single eventive participle with its own agent/cause is क्रिया (R67 तुष्टम्, with करण कर्मणा).

### 4.5 Particles and adverbs
- **च, वा, एव, अपि**: head = the word immediately before it (63 of 64 च; every एव/अपि outside a stack), whatever that
  word's role (R43 गृध्रं च: `1=अव्यय>0`; R44 तेनैव: एव>तेन; R60 सुतानपि: अपि>सुतान्; D20 तं च: च>तम्).
  Stacked चैव/चापि: both to the host word (R48, R52, R65, D53 चाप्य) — see §8.
- **तु**: the word (or head of the phrase) it follows (R51 राघवः तु, D25 सौमित्रिस्तु, D40 शक्यं तु,
  D60 तस्मिंस्तु>अहनि).
- **हि**: the clause root (D12 >आयत्तम्, D22 >प्रत्यानीताः, D29 >अस्यति, D42 >समभिवर्तते; D28 root noun).
  Exception kept: D6 को हि (हि>कः).
- **ह, स्म, वै**: the verb (R44, R68, D7 ह; D55 स्म; D18, D22 वै). किल: its host (D18 >तदा).
- **न** (and मा): the word it negates: by default the verb (R72, D6, D8, D33, D37, D46, D49; D55 मा>भवेत्);
  a negated participle or predicate: that word (D43 न पराजितः; D4 न ... पुण्यतरम्; D57 न ... अन्यमनाः);
  existential verbless clause: the root noun (R73 न ... भयम्, D15 न संशयः).
- **इव**: its standard of comparison, the word before (D52 मार्गमाणः इव>मार्गमाणः).
- **इति**: the root of the quoted clause (R46 >अभिगच्छ, R63 >दृष्टा, D49 >अस्ति, D55 >भवेत्); after a name,
  the name (D47).
- Connectives and time/place adverbs (ततः, अथ, तदा, तत्र, अत्र, पुनः, पश्चात्, तावत्, यतः): the verb of
  their clause (R44 ततः>संददर्श; D39 अथ>each main verb; D10 तावत्, अत्र >प्राविशत्; D39 यतः>जनयन्ति).
  Inside a participial or absolutive phrase they attach to that verb form (R58 तत्र>समासाद्य,
  R52 तदा>जनयन्, D56 तत्र>चङ्क्रम्यमाणौ).
- tasil adverbs: `अव्यय>verb` (D41 दक्षिणतः, उत्तरतः; R63 तत्त्वतः). अतः of comparison >the comparative
  (D4 अतः>पुण्यतरम्); अतः परम् "after this": अतः>परम्, परम्>verb (D51).
- तथा "likewise" introducing an item: >that item (D11 >ख्यातिः, D58 >राक्षसाः, R74 >सुवर्णकैः);
  तथा/एवम् of manner: >verb (R68 तथा>पूजितः, D42 तथैव>प्रतिपद्यते, D27 एवम्>ख्यातः).
- Adverbs modifying an adjective or participle attach to it (D31 सदा>युक्तः, R50 नित्यम्>शङ्कितः).

### 4.6 Prepositions and postpositions
- **प्रति, ऋते** (karmapravacanīya): governed noun `कर्म>postposition`, postposition `अव्यय>verb`
  (R49 वैरानुकथनं प्रति; R50 वालिवधं प्रति; R62 सीताम् कर्म>ऋते, ऋते>दग्ध्वा). D31 attached प्रति to the noun: minority.
- **सह, समम्** as separate words with the instrumental: instrumental `करण>verb`, सह/समम् `अव्यय>the
  instrumental` (D35 सह परस्त्रिया, तया समम्). सहित is an adjective: `करण>सहितः`, सहितः विशेषण (R70).
- **अनु, विना** (no tuning example): follow प्रति — noun `>postposition` with कर्म for an accusative,
  the case role (करण, अपादान) for other cases; postposition `अव्यय>verb`. Say so in `issues`.
- Verbal prefixes are part of the verb in the gold; DCS-split अति/सु/स are compound members (§2).

### 4.7 Genitives and other cases
- Genitive: `सम्बन्ध>the word it depends on` (§3). It goes to the verb only as सम्प्रदान when it stands
  for the dative of the person addressed (R46 अस्य>कथयामास).
- A genitive in apposition to another genitive is `विशेषण` (R57 गृध्रस्य>सम्पातेः).
- Every non-agent instrumental is करण, every ablative अपादान, every locative अधिकरण (§3).

### 4.8 Locative absolutes
Predicate participle (or adjective) of the absolute: `अधिकरण>main verb`; its subject noun:
`अधिकरण>participle`; the noun's attributes and genitives as usual; the participle's object
`>participle`. D23 कैकेय्याम्>वदत्याम् (gold form)>उवाच (अतिदारुणम् कर्म>वदत्याम्); D24 अम्भसि>मन्थिते>समभवत्
(अर्णवस्य सम्बन्ध>अम्भसि); D38 अमात्येषु>भिन्नेषु, योधेषु>विमुखेषु, both >भविष्यति.

### 4.9 Relative–correlative and other subordinate clauses
- Relative pronoun takes its role inside its clause (D20 ये कर्ता>बभूवुः; D44 येन कर्ता>मथितः); with a
  noun it is `विशेषण>noun` and the noun takes the role (D3 यः>नरः, नरः कर्ता>विमुञ्चेत; D35 यः>नरः).
- The relative clause's verb is `क्रिया>` the **correlative** if expressed (D3 विमुञ्चेत>सः; D20 बभूवुः>तान्;
  D35 प्राप्यते>सः), else the **antecedent** (D44 मथितः>नेत्रम्; D39 रक्षितः>सारसः; D12 गतम्>सर्वम्), else
  the **main verb** (R77 पठेत्>प्रमुच्यते, correlative सः unexpressed).
- यदा/यत् "if"/यथा clauses: verb `क्रिया>main clause root`; the conjunction `अव्यय>its own clause verb`
  (D18 यदा>संसृजेत>कार्या, तदा>कार्या; D33 यत्>आचरिष्याम>प्राप्स्याम). Verbless correlative: D49 यथा>आत्थ>एवम्;
  R73 यथा>तथा, कृतयुगे अधिकरण>यथा, तथा>the preceding root. Content यत् "that": `अव्यय>its predicate` (D57).
- Conditional copula स्यात् "should he be": `क्रिया>the main verb` (R79).

### 4.10 Absolutives and infinitives
Absolutive `पूर्वकालक्रिया>` the finite verb (or participle predicate) of the clause, even when the
main verb is passive (D39 उपसृत्य>क्षिप्तः). Several absolutives each go to the main verb directly
(R59, R60). Their own objects, locatives, instrumentals attach to them (R55 वालिनम्, आहवे >हत्वा).
Infinitive `तुमर्थ>` its governor; its object attaches to it (R62 प्रियम्>आख्यातुम्).

### 4.11 Vocatives
`सम्बोधन>` the verb of the clause addressed (D2, D8 the second clause's verb, D57 >भाषितम्). In a
verbless clause point to its root (D28 used `-`: avoid). Dependents of the vocative attach to it
(D32 शस्त्रभृताम्>वर; D8 compound महाबाहो).

### 4.12 Quoted speech and thought
The quoted clause's root is `क्रिया>` the verb of saying/thinking (R46 अभिगच्छ>कथयामास; R63 दृष्टा>न्यवेदयत्
with सीता कर्म>दृष्टा; D23 तुदसि>उवाच; D37 three clauses >उवाच; D59 विधीयताम्>प्राह). A verbless quote is
headed by its root noun with its role (D39 सारसः कर्ता>उक्तम्) or adverb (D49 एवम् अव्यय>अब्रवीत्). The
narrative frame of a speaker line also goes to उवाच (D49 अब्रवीत्>उवाच). An इति-clause of apprehension
goes to the main verb (D55 भवेत्>आरोहति); a participle "thinking" can govern the quote (D9 स्यात्,
अनुभूयते >चिन्तयन्). A thought with no verb of saying is its own root (D25 वक्ष्यामि>-).

### 4.13 Two or more clauses; ellipsis
Coordinated finite verbs are separate roots. A shared subject or object attaches to the **first**
verb (D7 विहगाः>प्रानृत्यन्; D17 जलम्>पपुः). Gapped clauses attach their words to the verb they share
(D12 क्षत्रियः>स्यात्; D39 काचित्, पतिम् >जनयन्ति; D58 राक्षसाः>हतः). Coordinated subjects of a verbless
clause: the second is `कर्ता>first` (D28 प्राणायामः>धारणा). Note gaps in `issues`.

---------------------------------------------------------------------------------------------------
## 5. Anvaya (prose order)

Write the order in which a teacher would read the verse out as prose:
- Per clause: connective/time adverb (ततः, अथ, तदा) → vocative → subject with its attributes before
  it → instrumental/ablative/locative adjuncts → absolutive phrases (their arguments, then the
  absolutive) → object with attributes before it → verb last; ह/स्म after the verb.
  R41: `14 6 7 9 10 5 2 3 4 0 1 11 12 13 8` = तदा कालचोदितः सहमरीचः रावणः तु तत् वाक्यम् अनादृत्य तस्य
  आश्रमपदम् जगाम.
- Attributes and genitives precede their head (R47 दशरथात्मजः रामः; R42 रामस्य भार्याम्). Predicative
  complements follow their noun (R43 गृध्रम् च निहतम् दृष्ट्वा; D33 ज्ञातीन् निष्पुरुषान् कृत्वा).
- Compound members stay together and in order. च/एव/अपि/तु directly after their host.
- Passive: agent first (R49 ततः दुःखितेन च वानरराजेन रामाय ... सर्वम् आवेदितम्).
- Relative clause with a correlative comes first (D3, D12, D20); a relative clause on an antecedent
  without correlative follows the main clause (D39, D44).
- Quote with इति before the verb of saying (R46, R63, D55); a quote after an उवाच-frame or without
  इति follows the verb (D23, D37, D49, D59).
- Several independent clauses: in verse order.

## 6. English

One line, faithful and close to the Sanskrit, readable. Square brackets for anything supplied: an
unexpressed subject or object ("[he]", "[them]"), the copula ("[was]"), words missing from the
gold split (R61, R71, R73). Names with IAST diacritics (Rāma, Sītā, Hanumān). Direct speech in
double quotes. Keep epithets and the passive where the Sanskrit has it ("was told by", R49). End
with "…" when the sentence continues into the next verse (D31). No commentary in this line.

## 7. Issues

One line, optional. Cite words by index in parentheses. Record: gold errors (wrong case, gender,
number, person, lemma or form, e.g. R41, R46, D3); words missing from or duplicated in the gold
split (R61, D29); split prefixes treated as compound members (D2); conventions applied in an
unusual spot (R42 causative agent; R74 root in next verse); alternative readings and "uncertain"
(D5, D30). Always annotate the gold token as it is, with your reading in the English (D40 तत्त्वम्).

---------------------------------------------------------------------------------------------------
## 8. Where the tuning files disagree: what to follow

Each line below is a choice; the guide picks the majority across both files.

| topic | R file | D file | follow |
|---|---|---|---|
| gold-split prefixes स/सह/सु/अति/नञ्/आ | `अव्यय>next word`, no compound (R41, R67, R71, R78: 6) | `समासपूर्वपद` + compound (19, D1–D54) | **compound member** |
| time/distance accusatives | `अव्यय` (R51, R76) | `कर्म` (D13 रात्रिम्), `अधिकरण` (D55 तत्क्षणम्) | **अव्यय** (8 adverbial accusatives vs 2) |
| प्रति + accusative | noun `कर्म>प्रति`, प्रति `>verb` (R49, R50; ऋते R62) | प्रति `>noun`, noun `>governor` (D31) | **R (3 vs 1)** |
| accusative object complement | `विशेषण` (R43×2, R63, R66) | `विधेय` (D33) | **विशेषण** |
| stacked चैव / चापि / एव च | both `>host` (R48, R52, R65) | chained (D28, D31, D53 चैव, D58) and both `>host` (D53 चाप्य) | tie 4:4 → **both >host** |
| name vs common noun in apposition | noun heads (R42, R44); name heads (R47, R53, R54, R57, R58, R60, R62, R66) | name heads (D23, D24, D41, D58); noun heads (D20, D56) | **name heads** (16 vs 4) |
| participle predicate in verbless clause | क्रिया (R67) / विधेय (R71) | क्रिया (≈20) / विधेय (D31) | **क्रिया**, except lists of states (§4.4) |
| agent of a passive participle | करण once (R53 तेन>विश्वस्तः), else कर्ता (R68) | कर्ता (D13, D16, D43) | **कर्ता** |
| तु | to the subject after an absolutive (R41) | the word before (D25, D40) | **the word/phrase before** |
| vocative in a verbless verse | — | `-` (D28) | **the clause root** |
| locative absolute role | — | अधिकरण (D23, D24, D38), भावलक्षण unused | **अधिकरण** |

## 9. Checklist before `apply`

1. Every index 0..n-1 has a role; no head equals its own index; no cycles; each verse has ≥ 1 root.
2. Every `(compound member)` word is in a compound entry (or overridden with a note), and every
   समासपूर्वपद points to its compound's final member; every final member has a sentence role.
3. Passive verbs/participles: patient कर्म, instrumental agent कर्ता.
4. विधेय points to a noun; विशेषण of an unexpressed subject points to the verb.
5. Every particle has the head given in §4.5; every vocative points to a verb or root.
6. anvaya contains every index once; english is one line; no field wraps.
7. Run `apply` and fix every reported problem; then `show` and re-read the verse against your notes.
