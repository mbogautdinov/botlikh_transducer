# Botlikh morphological transducer

A finite-state morphological analyzer and generator for Botlikh (Andic, Nakh-Daghestanian), written in
[lexd](https://github.com/apertium/lexd) and twol and compiled with [HFST](https://hfst.github.io/). A constraint grammar in
[VISL CG3](https://visl.sdu.dk/cg3.html) removes some of the analyses that the context excludes.

The transducer covers nouns, verbs, adjectives, numerals, pronouns, invariable words (adverbs, postpositions,
particles, conjunctions, interjections, onomatopoeia) and clitics, including the enclitic copula.

| Module | Lexicon |
|---|---|
| nouns | 6,012 lemmas (dictionaries, names and toponyms of the corpus) |
| verbs | 1,410 verbs (120 with a class marker, 394 complex verbs in -лъи) and 530 causatives |
| adjectives | 1,838 entries |
| invariable words | 1,393 entries |
| numerals | closed class |
| pronouns | closed class (personal, demonstrative, interrogative and other pronouns) |
| clitics | 32 clitics and the copula |

Contents: [Requirements](#requirements) · [Build](#build) · [Usage](#usage) · [Coverage](#coverage) ·
[What is not analysed and why](#what-is-not-analysed-and-why) · [How the lexicons were made and checked](#how-the-lexicons-were-made-and-checked) ·
[How the transducer is built](#how-the-transducer-is-built) · [Files of the repository](#files-of-the-repository) · [Tests](#tests) ·
[Evaluation](#evaluation) · [Limitations](#limitations) · [Data and sources](#data-and-sources)

## Requirements

* `lexd`, HFST (`hfst-twolc`, `hfst-lookup` and the other command-line tools), VISL CG3 (`vislcg3`, `cg-comp`), `make`,
  `bash`. The transducer was built with lexd 1.3.1, HFST 3.16.0 and CG3 1.4.6. On Debian and Ubuntu:

  ```bash
  sudo apt-get install hfst lexd cg3 make
  ```

  If the packages are not found, add the package repository of the Apertium project first:

  ```bash
  wget -q https://apertium.projectjj.com/apt/install-nightly.sh -O install-nightly.sh
  sudo bash install-nightly.sh
  sudo apt-get install hfst lexd cg3 make
  ```

* Python 3 for the tests and the disambiguation script (standard library only). The scripts that build the lexicons,
  the evaluation scripts and the notebooks need the packages of `requirements.txt`.

## Build

```bash
make
```

`make` compiles three versions of the analyzer and the CG3 grammar. The versions have the same lexicon and differ in
the treatment of clitics:

| File | Clitics |
|---|---|
| `bot_noclitics_analyzer.hfstol` | no clitics are attached to words |
| `bot_allclitics_analyzer.hfstol` | up to three clitics after a word of any part of speech, then (optionally) the copula |
| `bot_analyzer.hfstol` | clitics and the copula after invariable words and pronouns only |

All three versions analyse a clitic that is written as a separate word. The generators (`bot_generator.hfst`,
`bot_noclitics_generator.hfst`, `bot_allclitics_generator.hfst`) are built at the same time. A module can be built
alone, for example `make bot_nouns_analyzer.hfstol`. `make cg3` compiles only the grammar (`cg3/botlikh.cg3b`),
`make clean` removes the compiled files.

## Usage

An analyzer returns the analysis of a word form (*решиди* is the ergative of *реши* ‘year’):

```bash
$ echo "решиди" | hfst-lookup -q bot_allclitics_analyzer.hfstol
решиди	реши<N>><erg>	0.000000
```

A generator does the opposite and builds a form from its analysis:

```bash
$ echo "реши<N>><pl>" | hfst-lookup -q bot_allclitics_generator.hfst
реши<N>><pl>	реше	0.000000
```

Several words are analysed at once if every word stands on its own line. A phrase can be split with `tr`
(the phrase means ‘300 years ago’ and is taken from the Spoken corpus of Botlikh):

```bash
$ echo "гьабубешунда решиди ссеъахвала" | tr ' ' '\n' | hfst-lookup -q bot_allclitics_analyzer.hfstol
гьабубешунда	гьабубешунуда<NUM>><num>	0.000000

решиди	реши<N>><erg>	0.000000

ссеъахвала	ссеъа<ADV>=<indef>	0.000000
```

A file with one word per line is analysed in the same way:
`hfst-lookup -q bot_allclitics_analyzer.hfstol < words.txt`.

Many forms have more than one analysis; then every analysis is printed on its own line. A form that is not
recognised is returned with `+?`.

**Disambiguation.** `scripts/cg_disambiguate.py` reads a text, splits it into sentences and words, analyses the words
with `bot_allclitics_analyzer` and removes the analyses that the CG3 rules exclude. It prints one line per remaining
analysis (`word<TAB>analysis`) and an empty line after every sentence:

```bash
python3 scripts/cg_disambiguate.py < text.txt
python3 scripts/cg_disambiguate.py --sections 1 < text.txt   # without the cautious rule R9
```

### Format of the analysis

An analysis is the lemma, the tag of the part of speech and the tags of the morphemes: `lemma<POS>>tag>tag=clitic`.

* `>` is a boundary between morphemes, `=` is a boundary before a clitic: `килу<N>><apud.lat>`, `ден<PRON><I>=<add>`,
  `ваша<N>=<cop>`.
* A class prefix stands before the lemma: `<m>>бечIер<ADJ>` for вечIер, `<n>>бацIи<V>><aor>` for бацIа. The lemma of a
  word with a class marker is its class III form (б-).
* A clitic that is written as a separate word has no lemma: `=<quot>` for талу.
* Parts of speech: `N`, `V`, `ADJ`, `NUM`, `PRON`, `ADV`, `POSTP`, `PTCL`, `CONJ`, `INTJ`, `ONOM`.
* The tags follow the glosses of the Spoken corpus of Botlikh; where the corpus has no gloss, the grammar of
  Alexeyev & Verhees. The tags of the pronouns `<who>`, `<what>`, `<all>`, `<every>`, `<refl>` are ours.

### Spelling of the input

Forms are written in lower case. The palochka can be written as `I`, `Ӏ`, `ӏ` or `1`; in the analysis it is always the
Latin `I`. A nasalised vowel of the dictionaries (`ᴴ`) can be written as `ᴴ` or `н`. Vowel length and stress are not
written.

## Coverage

What the transducer builds, by part of speech. The full list of the chains of tags, from every lexicon to the end of the
word, is in [`docs/chains.md`](chains.md).

**Nouns** (`nouns/`). 6,012 lemmas. The absolutive singular of every lemma; the plural for the 1,907 lemmas whose
dictionary entry gives the plural suffix (16 suffixes: -де, -е, -балъи, -абалъи, -ибалъи, -вабалъи, -ал, -л, -ве,
-забалъи, -йабалъи, -малъи, -далъи, -дилъи, -бдалъи, -бдилъи, with the changes of the stem in `nouns.twol`). Ergative,
genitive and dative in the singular (oblique stem with the thematic vowel -а-, -и- or -у-, all three are built, or with
-щу- / -лълъи- for the nouns with the plural in -л) and in the plural. The local cases of the singular: sup (-е, -у,
-ди), sup.lat (-а), cont, apud, in, sub, apud.lat, in.lat, sub.lat, and the elative -ку / -ру after the essive
cases.

**Verbs** (`verbs/`). 1,410 verbs and 530 causatives, with and without a class prefix (agreement with the
absolutive; the letter of the marker is chosen by `verbs.twol`, including м- / н- for the nasal stems). Built:

* from the bare stem: habitual -е and its negation -евчIи, progressive converb -ата, conditional -ала, prohibitive
  -абасси, temporal converb -аруди, similative converb -ерхи, optative -ибе and -абу, past participle -а- with the
  class suffix and the oblique stems (erg, gen, dat);
* aorist and general converb (the same form, two analyses) and imperative: lexical, built only where a dictionary
  or the corpus gives the form (aorist for 752 of the 1,016 simple and iterative verbs, imperative for 534);
* from the infinitive stem: infinitive; masdar -р with erg, gen, dat and the local cases; negative aorist / converb
  -чIа, negative progressive -чIада, negative conditional -чIала; present participles (inanimate -ха-, animate -лъа-),
  animate future participle -лъа-, negative past participle -чIа-, negative present participles -хичIа-, -лъичIа-,
  all with the class suffix and the oblique stems (erg, gen, dat); inanimate future participle -хо- (without m);
  future -кIа- and negative future -чIа- / -вчIа- with the class suffix (it agrees with the class prefix);
* complex verbs in -лъи: the infinitive only (their finite forms are analytic);
* causatives -ай: infinitive, negative forms, participles, future, masdar (-айр and -ар), causative aorist / converb
  (lexical, 368 of 530), and the auxiliary мал- / малигь- written together with the causative (`=<aux>`).

**Adjectives** (`adjectives/`). 1,838 entries of four types, by the place of the class marker: no marker (513),
prefix (12), suffix (1,197), prefix and suffix (116). The class forms m, f, n, inan.pl, an.pl (the plural is a class
form); the oblique stems m.obl -щу-, nm.obl -лълъи-, pl.obl -(а)лу- / -у- with erg, gen, dat.

**Numerals** (`numerals/`). Cardinals in -да and their oblique forms (erg, gen, dat), compound hundreds and thousands,
linked forms used in compound numerals, tens, ordinals (animate -лъа- and inanimate -хо-, with class and oblique
forms), multiplicatives -цIи / -рцIи, fractionals -ркьа, collectives -ла with oblique forms, distributives
(reduplication), and the bare stem before a clitic.

**Pronouns** (`pronouns/`). Personal pronouns (I, we.excl, we.incl, you.sg, you.pl) with the ergative, the oblique
stem (dat, gen with the class marker, local cases) and the reflexive -да; the third person гьив / гьий / гьиб / гьивол;
eight demonstratives with class forms, oblique stems and local cases; гьаштуб, гьуштуб, гоштуб ‘such’ and эштуб
‘which’; энв ‘who’ and эб ‘what’ with their suppletive oblique stems; тIоргу(да) ‘all’; гьиб-гьиб ‘every’. The
bare stems эн-, гьаце-, гоце- occur only with a clitic (энкIвала).

**Invariable words** (`invariables/`). 1,393 entries: 1,086 adverbs, 51 postpositions, 77 particles, 29 conjunctions,
123 interjections, 26 onomatopoeic words and the non-inflecting part of the compound verb байбихьи игьи ‘начинать’
(`байбихьи<V>`). Adverbs with a class marker get one entry per class.

**Clitics and the copula.** 32 clitics (`invariables/clitics_lexicon.lexd`), up to three after a word, then the
copula =да (after a vowel or й) or =ида (after a consonant; a final -а of the word is dropped), and one more clitic.
A final р of the word may become л before =ла (вукIирла, вукIилла; `clitic_rl.twol`). A clitic written as a separate
word is analysed alone.

**Disambiguation** (`cg3/botlikh.cg3`). Eight rules with a grammatical basis and one cautious rule; they are described,
with the references to the grammar, in `cg3/cg3_rules_proposal.md`:

| Rule | Removes |
|---|---|
| R1b | readings with inan.pl when the sentence has no plural noun in the absolutive |
| R2 | the question clitic (cq) on a word that is not interrogative, in a sentence without a question mark |
| R3 | =да as an intensifier on a verb when the copula reading is there |
| R4 | imperative and optative with the copula |
| R5 | the converb reading of the last verb of a sentence when the aorist reading is there |
| R6 | the aorist before the copula when the converb reading is there |
| R7 | ‘numeral stem + =да’ when the numeral reading is there |
| R8 | the other readings of the free-standing copula ида |
| R9 (cautious) | the inessive -лъи before a word that can only be nominal, when the genitive reading is there |

## What is not analysed and why

The general principle of the project: a form that cannot be built by a regular pattern of the grammar is not
analysed at all, rather than analysed by an exception written for it. Every case below was a decision, with its source.

* **Irregular verbs**: ‘прийти’ (гьибгъи / гьингъви / гъи), ‘взять’ (ибхи, чи), ‘идти’ (йама, йаи), the prohibitive
  букӏасси ‘быть’. They need hand-written paradigms; the corpus forms are listed in `verbs/verbs_irregular.tsv`.
* **The short progressive converb in -а** (AV2024 table 9). It has the same form as the aorist and the imperative in
  -а and would add a third analysis to many verbs.
* **Aorists and imperatives that no source gives.** The ending is lexical (-у, -а, -ив; -а, -и, -уба ...) and cannot be
  predicted. The possible forms are written in `verbs/verbs_lexicon.lexd` as commented lines; a form attested in the
  corpus or a grammar goes to `verbs/verbs_manual.tsv` with its source.
* **Verb forms outside the paradigms of the grammars**: -ехутIу, -худа, -далъи, -лъаруй, -атакIоруди (a suffix after a
  clitic), ккичӏа, идикӏабчӏу, and the local cases of the participles and the oblique forms of the inanimate future
  participle. The super series of the masdar is not attested and is not built.
* **Verbs with two class markers, causatives without a base verb in the dictionaries** (160) and verbs whose stem
  cannot be read from the entry: listed in `verbs/verbs_skipped.tsv`.
* **A nasal vowel that is not written** (ваъа for ваᴴъа). The dictionaries write it; the input must write it as ᴴ or н.
* **The plural of the nouns whose entry does not give the suffix** (4,105 lemmas). A guess of the suffix from the end of
  the lemma is right in only 55–57 % of the dictionary entries. The plural local cases, cont.lat and lat are not built.
* **Adjectives with the class marker inside the word** (ссебитIаб, цебда), **entries cited only inside other
  entries** and **reduplicated forms**: `adjectives/adjectives_skipped.tsv`. Local cases of adjectives, adverbs derived
  from adjectives, plural suppletion and the assimilation б > м after a nasal vowel are not built.
* **Multiword entries** of all parts of speech (an entry of lexd cannot contain a space): `*_skipped.tsv`,
  `invariables/invariables_mwe.tsv`.
* **The reflexive of the third person** (гьивда), derived demonstratives (габццуб, гашту/б) and possessive forms with
  case endings.
* **Ambiguity that the grammar does not resolve** stays: n and inan.pl (the same marker б-) are always both built; the
  CG3 rules remove only what the context excludes. Adjective or participle (R10), verbs that the dictionaries give
  both with and without a class marker (R11, `verbs/verbs_review.tsv`), aorist or converb in the middle of a sentence,
  and other frequency-based choices are left for a later statistical layer.

Decisions about the analysis, not about coverage: analytic verb forms are analysed word by word; a causative keeps
the lemma of its base verb (`<caus>`); the auxiliary of the causative is a clitic `=<aux>`; the infinitive with the
copula (игьида) is `inf=cop`, as the vowels merge (AV2024 §2.5); the optative gets both suffixes -ибе and -абу for every
verb (AV2024 §3.6.5.2: ‘the same verb stem can take either suffix’); the prefix and the suffix of a participle agree
independently (the prefix with the absolutive of the relative clause, the suffix with the head).

## How the lexicons were made and checked

### Sources

The lexicons come from the Botlikh part of the *Comparative Andic dictionary database* (`data/botlikh_dicts.xlsx`),
which joins two dictionaries: Saidova & Abusov 2012 (SA2012) and Alekseev & Azaev 2019 (AA2019). The patterns come from
the grammar sketches of the two dictionaries and from the grammar of Alexeyev & Verhees (AV2024). One more source is
the OCR of the printed SA2012: after every verb headword it lists the habitual, aorist, future, imperative and converb,
which the digitised table does not have (`verbs/sa_verb_forms.tsv`, made by `scripts/parse_sa_verbs.py`).

### From the dictionary to the lexicon

Every module goes through the same steps:

1. `split_by_pos.py` splits the dictionary table into one table per part of speech (`data/pos_dicts/`, not in the
   repository).
2. A `parse_*` script reads the notation of every entry and writes one row per lemma or form to `*_auto.tsv`: the
   stress marks and the length are removed, the variants (`X//Y`), the optional parts (`form(да)`) and the class
   markers (`б=акьу` in AA2019, `б/акьу` in SA2012) are expanded, the lemma is typed (for example, the adjectives by the
   place of the class marker), and the translation is kept.
3. A `build_*` script writes `*_lexicon.lexd` from `*_auto.tsv` and the hand-written table `*_manual.tsv`. The manual
   table adds what the dictionaries do not have (names of the corpus, forms of the grammar sketches, endings attested
   in the corpus) or drops an entry; every row has its source.
4. Entries that a script cannot read safely are not compiled: they go to `*_review.tsv` (to be decided by hand) or
   `*_skipped.tsv` (with the reason).

The lexicons are a part of the repository, so `make` does not need Python. `make lexicons` writes them again; the
result is the same as the files in the repository.

### Module by module

* **Nouns** (`build_nouns.py`). Lemmas of both dictionaries are merged; the plural hint of AA2019 (‘мн. -де’) becomes a
  tag of the entry (`NounH`, one tag per suffix); lemmas without a hint go to `NounU` and get no plural. 70 hints that
  could not be read are in `nouns_review.tsv`, 213 headwords (210 multiword) in `nouns_skipped.tsv`. The genitive hint
  (‘рп.’) and the class of the nouns are not used. `nouns_manual.tsv` adds 24 names and toponyms of the corpus.
* **Verbs** (`parse_sa_verbs.py`, `parse_verbs.py`, `build_verbs.py`). The class marker of an agreeing verb is found in
  both notations and in the class forms of SA2012; the stem is the infinitive without -и (-й after a labialised
  consonant: инкуй, stem инкв-); the kind of the verb is typed (simple, complex -лъи, iterative, causative -ай). The
  aorist and the imperative are taken from AA2019 and from the SA2012 forms. A causative is attached to its base verb,
  with the class of the base. Class forms that SA2012 lists as separate headwords (вагьи, рагьи) are merged with the
  agreeing verb; 66 verbs that the dictionaries give both with and without a class marker are compiled both ways and
  listed in `verbs_review.tsv`; 727 entries are in `verbs_skipped.tsv` with the reason.
* **Adjectives** (`parse_adjectives.py`, `build_adjectives.py`). An entry is typed by the place of the class marker,
  from the notation of the dictionary (632 entries), from a list of forms in the definition (69), or from the shape of
  the cited form (-аб, -ав, -ов ... = class suffix; 1,925 entries, an inference that follows the grammar). Guesses are
  flagged in `adjectives_auto.tsv` (`--drop-guess` leaves them out).
* **Invariable words and clitics** (`parse_invariables.py`, `build_invariables.py`). One entry per word; the variants of
  the palochka and the nasal vowel are not written in the lexicon but produced by `invariables.twol`. Bound particles
  of the dictionaries (‘суфф.’) are clitic candidates; the clitic lexicon itself is written by hand
  (`clitics_closed.tsv`, from the glosses of the corpus and the grammar sketches).
* **Numerals** (`build_numerals.py`). A closed lexicon written by hand (`numerals_closed.tsv`, every row with its
  source); compound hundreds and thousands and the reduplicated distributives are expanded by formulas.
* **Pronouns.** A closed class written by hand in `pronouns/pronouns.lexd`, from the grammar sketch of SA2012 and the
  glosses of the corpus.

### Checks

* **Tests** (`tests/`): 698 forms from the grammars, the dictionaries and the corpus, each with its source; a test can
  also require that an analysis is *not* given. `make test` runs them and the CG3 test.
* **Regression.** After every change of a module, every analysis of the old generator must still be produced by the
  new one, and every new analysis must belong to the changed module.
* **Gold standard.** All analyses of the words of the Spoken corpus of Botlikh are marked by hand as right or wrong
  (`evaluation/corpus/`). After a change, `scripts/rerun_annotation.py` runs the words again and carries the old marks
  over; only new analyses are marked again.
* **Texts without glosses.** Coverage on the four stories of `evaluation/texts/` and manual annotation of their
  analyses (`evaluation/annotation/`); one story (`lamb`) is held out: the transducer is not corrected on it.

## How the transducer is built

### From the sources to the analyzers

```mermaid
flowchart LR
  subgraph sources[Sources]
    D[data/botlikh_dicts.xlsx<br/>SA2012 + AA2019]
    O[OCR of the printed SA2012]
    G[grammar sketches<br/>SA2012, AA2019, AV2024]
    C[Spoken corpus of Botlikh]
  end
  subgraph tables[Tables]
    A[*_auto.tsv]
    M[*_manual.tsv<br/>*_closed.tsv]
    S[verbs/sa_verb_forms.tsv]
  end
  subgraph lexd[lexd and twol]
    L[*_lexicon.lexd]
    F[*_formation.lexd<br/>pronouns.lexd]
    T[*.twol]
  end
  D -->|split_by_pos.py, parse_*.py| A
  O -->|parse_sa_verbs.py| S --> A
  G --> M
  C --> M
  A -->|build_*.py| L
  M -->|build_*.py| L
  G --> F
  G --> T
  L --> MOD[module generators<br/>bot_*_generator.hfst]
  F --> MOD
  T --> MOD
  MOD --> V[three analyzers]
  V --> CG[cg3/botlikh.cg3]
```

### Inside every module

A module is `*_formation.lexd` (patterns and affixes, by hand) followed by `*_lexicon.lexd` (stems, by a script); the
Makefile joins them, compiles them with lexd and composes the result with the two-level rules of the module and with
`remove_hyphen.twol`, which removes the morpheme boundary `>` from the surface form.

```mermaid
flowchart TB
  subgraph nouns[nouns]
    NH[NounH: lemmas with a plural suffix] --> NF[NounForms: sg, pl]
    NU[NounU: no plural] --> NF
    NH --> NC[NounCases: erg gen dat, local cases, pl + erg gen dat]
    NU --> NC
  end
  subgraph verbs[verbs]
    VS[VStem, VStemCl] --> VB[Bare: hab prog cond proh temp simil opt, pst.ptcp]
    VI[VInf, VInfCl] --> VIF[inf, masdar + cases, neg forms, participles, future]
    VA[VAor, VAorCl] --> VAC[aor / cvb]
    VM[VImp, VImpCl] --> VMI[imp]
    VL[VLhi, VLhiCl] --> VLI[inf]
    VC[VCaus, VCausCl] --> VCF[caus: inf, neg, participles, future, masdar, aux]
    VCA[VCausAor, VCausAorCl] --> VCAF[caus.aor / caus.cvb]
    CP[ClPre: class prefix] -.-> VS & VI & VA & VM & VL & VC & VCA
  end
  subgraph adj[adjectives]
    AN[AdjNo] --> AO[oblique stems + erg gen dat]
    AP[AdjPre] --> APF[class prefix]
    AS[AdjSuf] --> ASF[class suffix]
    APS[AdjPreSuf] --> APSF[prefix + suffix]
    APF & ASF & APSF --> AO
  end
  subgraph num[numerals]
    NUS[Unit, Ten, Hundred, Thousand, Big, One] --> NUF[cardinal, linked, ten, ordinal, fractional, collective, stem]
    NUM2[MultStem, DistrStem, DistrOne, OneOrd] --> NUF2[multiplicative, distributive, ordinal]
  end
  subgraph pron[pronouns]
    PS[PersNom, PersErg, PersObl, ThirdStem, DemStem, QualStem, WhoStem, WhatStem, AllNom, DetStem ...] --> PF[class forms, oblique stems, cases, refl]
  end
  subgraph inv[invariables]
    IL[Adv, Postp, Ptcl, Conj, Intj, Onom, VerbPart] --> IF[one form]
    CL[Clitic: 32 clitics] --> CF[clitic chains]
    CO[CopDa, CopIda] --> COF[copula]
  end
```

### From the modules to the three analyzers

```mermaid
flowchart TB
  M[six modules: nouns, verbs, adjectives,<br/>numerals, pronouns, invariables] --> W[bot_words]
  K[bot_clitics: one of 32 clitics] --> ISO[isolated clitic]
  K --> K03[chain of 0-3 clitics]
  W --> NOC[bot_noclitics]
  ISO --> NOC
  W --> H[word + 0-3 clitics<br/>optional р > л before =ла]
  K03 --> H
  H --> HC[+ copula да / ида + 0-1 clitic]
  PB[bare pronoun stems + 1-3 clitics]
  H --> ALL[bot_allclitics]
  HC --> ALL
  PB --> ALL
  ISO --> ALL
  K03 --> HOST[invariables, pronouns + 0-3 clitics<br/>bare pronoun stems + 1-3 clitics]
  HOST --> HOSTC[+ copula + 0-1 clitic]
  W -->|nouns, verbs, adjectives, numerals| BOT[bot]
  HOST --> BOT
  HOSTC --> BOT
  ISO --> BOT
```

Each of the three generators is inverted into an analyzer (`hfst-invert`) and converted to the lookup format
(`hfst-fst2fst -O`).

### Disambiguation

```mermaid
flowchart LR
  T[text] -->|cg_disambiguate.py: sentences, words| A[bot_allclitics_analyzer]
  A -->|readings in CG3 format| CG[vislcg3 + cg3/botlikh.cg3]
  CG -->|section 1: R1b-R8<br/>section 2: R9| R[remaining readings]
```

## Files of the repository

Compiled files (`*.hfst`, `*.hfstol`, `cg3/*.cg3b`) are not in the repository. The column **Made by** says whether a
file is written by hand or by a script; **Needed for** says what uses it. **Review** marks the files that should be
looked at before the next release, with the reason.

### Root

| File | What it is | Made by | Needed for | Review |
|---|---|---|---|---|
| `Makefile` | the build: modules, clitics, copula, three analyzers, CG3, tests | hand | build | the local copy is the version before the verbs; `Makefile.verbs` replaces it |
| `Makefile.verbs` | the current Makefile (with verbs, `clitic_rl`, CG3) | hand | build | rename to `Makefile` |
| `remove_hyphen.twol` | one rule: the morpheme boundary `>` is removed from the surface form | hand | build (every module) | the name is misleading: it removes `>`, not a hyphen |
| `clitic_rl.twol` | optional р > л before the clitic =ла, on the border `{CB}` of the word and its clitics | hand | build (`bot_allclitics`) | |
| `requirements.txt` | Python packages: pandas, openpyxl (scripts), matplotlib (notebooks) | hand | lexicons, evaluation | |
| `.gitignore` | compiled files, `data/pos_dicts/`, results of the notebooks | hand | git | add `cg3/*.cg3b` |
| `LICENSE` | MIT | hand | | the local copy still has the placeholder `[AUTHOR'S FULL NAME]` (the GitHub copy has the name) |
| `README.md` | this file | hand | documentation | |

### `nouns/`, `verbs/`, `adjectives/`, `numerals/`, `invariables/`

| File | What it is | Made by | Needed for | Review |
|---|---|---|---|---|
| `nouns/nouns_formation.lexd` | patterns: plural suffixes, cases, local cases | hand | build | |
| `nouns/nouns_lexicon.lexd` | lexicons `NounH` (1,907, with plural tags) and `NounU` (4,105), translation after `#` | `build_nouns.py` | build | |
| `nouns/nouns.twol` | stem changes before the plural suffixes and cases ({P}, {B}, {V}, {Y}, {Z}, {J}{I}), palochka, nasal | hand | build | |
| `nouns/nouns_auto.tsv` | one row per lemma: gloss, sources, headword, plural and genitive hints | `build_nouns.py` | inspection | |
| `nouns/nouns_manual.tsv` | 24 lemmas of the corpus (names, toponyms, words), with source | hand | lexicons | |
| `nouns/nouns_review.tsv` | 70 plural hints that could not be read | `build_nouns.py` | to decide by hand | |
| `nouns/nouns_skipped.tsv` | 213 headwords not compiled (210 multiword) | `build_nouns.py` | inspection | |
| `verbs/verbs_formation.lexd` | patterns of the verb, affix lexicons, class prefix and suffix | hand | build | |
| `verbs/verbs_lexicon.lexd` | 14 stem lexicons (VStem … VCausAorCl); unknown aorists and imperatives as commented lines | `build_verbs.py` | build | |
| `verbs/verbs.twol` | class markers {CM} / {CMn}, -а- > -о- before m, denasalisation, у > и after й, masdar of -уй verbs | hand | build | |
| `verbs/sa_verb_forms.tsv` | forms printed after the SA2012 verb headwords, from the OCR | `parse_sa_verbs.py` (needs the OCR text, not in the repository) | lexicons | |
| `verbs/verbs_auto.tsv` | one row per verb or causative: class, stem, infinitive, aorist, imperative, causative aorist, sources | `parse_verbs.py` | lexicons | |
| `verbs/verbs_manual.tsv` | dropped verbs and endings attested in the corpus, with source | hand | lexicons | |
| `verbs/verbs_review.tsv` | 66 verbs given both with and without a class marker (both compiled) | `parse_verbs.py` | to decide by hand | yes: choose one variant per verb (R11) |
| `verbs/verbs_skipped.tsv` | 727 entries not compiled, with the reason | `parse_verbs.py` | inspection | |
| `verbs/verbs_irregular.tsv` | 17 corpus forms of irregular verbs (not compiled) | hand | future hand-written paradigms | |
| `adjectives/adjectives_formation.lexd` | four patterns by the place of the class marker, oblique stems, cases | hand | build | |
| `adjectives/adjectives_lexicon.lexd` | lexicons `AdjNo`, `AdjPre`, `AdjSuf`, `AdjPreSuf` | `build_adjectives.py` | build | |
| `adjectives/adjectives.twol` | -алу- / -лу-, -а- > -о- before m, -хоб, palochka, nasal | hand | build | |
| `adjectives/adjectives_auto.tsv` | typed entries with evidence and flags | `parse_adjectives.py` | lexicons | |
| `adjectives/adjectives_manual.tsv` | 6 entries of the grammar sketches and the dictionaries, with source | hand | lexicons | |
| `adjectives/adjectives_review.tsv` | 9 entries cited only inside other entries | `parse_adjectives.py` | to decide by hand | |
| `adjectives/adjectives_skipped.tsv` | 221 entries not compiled (cited only, multiword, internal marker, reduplication) | `build_adjectives.py` | inspection | |
| `numerals/numerals_formation.lexd` | patterns of cardinals, ordinals, multiplicatives, fractionals, collectives, distributives | hand | build | |
| `numerals/numerals_closed.tsv` | the closed lexicon of the numerals, with sources | hand | lexicons | |
| `numerals/numerals_lexicon.lexd` | the lexicon, with compound hundreds and thousands expanded | `build_numerals.py` | build | |
| `numerals/numerals_expanded.tsv` | the same lexicon as a table | `build_numerals.py` | inspection only | could be removed |
| `numerals/numerals.twol` | -а- > -о- before m, palochka | hand | build | |
| `invariables/invariables_formation.lexd` | one pattern: the seven lexicons of invariable words | hand | build | |
| `invariables/invariables_lexicon.lexd` | lexicons `Adv`, `Postp`, `Ptcl`, `Conj`, `Intj`, `Onom`, `VerbPart` | `build_invariables.py` | build | |
| `invariables/invariables.twol` | palochka and nasal variants on the surface | hand | build (invariables, clitics) | |
| `invariables/invariables_auto.tsv` | one row per surface form of the dictionary entries | `parse_invariables.py` | lexicons | |
| `invariables/invariables_manual.tsv` | 29 additions and corrections, with source | hand | lexicons | |
| `invariables/invariables_expanded.tsv` | every surface variant that went into the lexicon | `build_invariables.py` | inspection only (the tests do not read it, although the script says so) | could be removed |
| `invariables/invariables_review.tsv` | 9 entries whose notation could not be interpreted | `parse_invariables.py` | to decide by hand | |
| `invariables/invariables_mwe.tsv` | 43 multiword entries (not compiled) | `build_invariables.py` | inspection | |
| `invariables/clitic_candidates_from_dictionary.tsv` | 2 bound particles of the dictionaries (‘суфф.’) | `parse_invariables.py` | inspection | could be removed (both are already in the clitic lexicon) |
| `invariables/clitics_closed.tsv` | the 32 clitics with glosses and sources | hand | lexicons | |
| `invariables/clitics_formation.lexd` | one pattern: one clitic | hand | build | |
| `invariables/clitics_lexicon.lexd` | lexicon `Clitic` | `build_invariables.py` | build | |
| `invariables/copula_da.lexd`, `copula_ida.lexd` | the two forms of the copula | hand | build | |

### `pronouns/`, `cg3/`, `data/`, `scripts/`, `tests/`, `docs/`

| File | What it is | Made by | Needed for | Review |
|---|---|---|---|---|
| `pronouns/pronouns.lexd` | patterns and stems of all pronouns (closed class) | hand | build | |
| `pronouns/pronouns_bare.lexd` | bare stems that occur only with a clitic (эн-, гьаце-, гоце-) | hand | build | |
| `pronouns/pronouns.twol` | palochka | hand | build | |
| `cg3/botlikh.cg3` | the CG3 grammar (R1b–R9) | hand | disambiguation | |
| `cg3/cg3_rules_proposal.md` | the rules with their grammatical basis, measurements and decisions | hand | documentation | |
| `data/botlikh_dicts.xlsx` | the Botlikh rows of the Comparative Andic dictionary database | export | lexicons | |
| `scripts/split_by_pos.py` | dictionary table → one table per part of speech | | lexicons | |
| `scripts/parse_invariables.py`, `build_invariables.py` | invariable words and clitics | | lexicons | |
| `scripts/parse_adjectives.py`, `build_adjectives.py` | adjectives | | lexicons | |
| `scripts/build_nouns.py` | nouns | | lexicons | |
| `scripts/build_numerals.py` | numerals | | lexicons | |
| `scripts/parse_sa_verbs.py`, `parse_verbs.py`, `build_verbs.py` | verbs | | lexicons | |
| `scripts/cg_disambiguate.py` | hfst-lookup → CG3 → analyses; tokenizer for plain text | | disambiguation | |
| `scripts/corpus_words.py` | export of the corpus → table of the words of the corpus | | evaluation | |
| `scripts/make_khabar_texts.py` | the four stories → `evaluation/texts/botlikh_khabar.tsv` | | evaluation | |
| `scripts/rerun_annotation.py` | new analyses of the gold standard, old marks carried over | | evaluation | |
| `scripts/evaluate_cg.py` | metrics with and without CG3, per rule | | evaluation | |
| `scripts/make_annotation_page.py` | annotation page for one story | | evaluation | |
| `tests/*.tsv` | test tables (form, analysis, expected, source) | hand | `make test` | |
| `tests/run_tests.py` | runs the test tables | hand | `make test` | |
| `tests/cg3_input.txt`, `cg3_expected.txt` | one corpus sentence per CG3 rule and the expected output | `evaluate_cg.py` run, checked by hand | `make test` | |
| `docs/chains.md` | all chains of tags from every lexicon to the end of the word | a one-off script (not in the repository), from the compiled lexd | documentation | make it again after a change of the patterns |

### `evaluation/`

| File | What it is | Made by | Needed for | Review |
|---|---|---|---|---|
| `corpus/botlikh_corpus_merged.xlsx` | export of the Spoken corpus of Botlikh | export | `corpus_words.py` | |
| `corpus/botlikh_corpus_words.xlsx` | one row per word of the corpus, with part of speech (by hand) | `corpus_words.py` + hand | evaluation | |
| `corpus/botlikh_corpus_annotation.xlsx` | the first manual annotation (before the verbs); its sheet `words` is the input of the newer scripts | hand | evaluation | |
| `corpus/botlikh_corpus_annotation.tsv` | the same annotation as a table | | notebook 3 | |
| `corpus/botlikh_corpus_annotation_v4.xlsx` | the current manual annotation (with verbs) | `rerun_annotation.py` + hand | evaluation | |
| `corpus/botlikh_corpus_annotation_v2.xlsx`, `_v2_checked.xlsx`, `_v3.xlsx` | intermediate versions of the annotation | | none | could be removed |
| `texts/botlikh_khabar.tsv` | the four stories without glosses | `make_khabar_texts.py` | evaluation, annotation | |
| `annotation/annotation_template.html` | template of the annotation page | hand | `make_annotation_page.py` | |
| `annotation/annotate_brick.html` | annotation page of the pilot story | `make_annotation_page.py` | annotation | made with the analyzer of 2026-12-07; make it again after changes |
| `annotation/README.md` | how to annotate, the split of the stories | hand | annotation | |
| `interim_stats_2026-12-07.md` | metrics before and after the verb module | a one-off script (not in the repository) | documentation | |
| `cg3_stats_2026-12-07.md`, `cg3_metrics.tsv`, `cg3_rules.tsv` | metrics with CG3 | `evaluate_cg.py` | documentation | |
| `notebooks/` | three evaluation notebooks (and their copies with outputs) | hand | evaluation | missing in the local copy; they measure the state before the verbs and read the first annotation |

## Tests

```bash
make test
```

or, for one table or for another version of the transducer:

```bash
python3 tests/run_tests.py tests/nouns.tsv
python3 tests/run_tests.py --fst bot_analyzer.hfstol
```

Every table in `tests/` has four columns: `form`, `analysis`, `expected` and `source`. With `expected = yes` the
analysis must be among the analyses of the form (other analyses may be present); with `expected = no` it must not be
among them. The script prints the number of passed tests for every table and lists the tests that failed.

| Table | Tests | Forms |
|---|---|---|
| `nouns.tsv` | 64 | plural and case forms from the grammar sketch of AA2019, the dictionaries and the corpus |
| `verbs.tsv` | 96 | forms from the grammar of Alexeyev & Verhees, the dictionaries and the corpus |
| `adjectives.tsv` | 63 | class and case forms from the grammar sketches of SA2012 and AA2019; nine forms are constructed by analogy |
| `numerals.tsv` | 150 | forms from the dictionaries, the grammar sketches and the corpus |
| `pronouns.tsv` | 200 | forms from the grammar sketch, the dictionaries and the corpus |
| `invariables.tsv` | 106 | words from the grammar sketches and the dictionaries |
| `clitics_rl.tsv` | 3 | the assimilation р > л before =ла (SA2012) and the unassimilated forms of the dictionaries and the corpus |
| `copula.tsv` | 16 | forms with the copula from the corpus; three forms with the wrong variant of the copula must not be analysed |
| `cg3_input.txt` | 9 sentences | one sentence of the corpus per CG3 rule; the output must be `cg3_expected.txt` |

The tests are written for `bot_allclitics_analyzer.hfstol` (the default). Most tests of `copula.tsv` fail for the
other two versions, which do not attach the copula to nouns.

## Evaluation

The gold standard is the [Spoken corpus of Botlikh](https://lingconlab.ru/botlikh/): 1,273 Botlikh word tokens
(743 different entries; Russian and Avar words and words with an unclear gloss are excluded). All analyses that the
transducer gives for these words were compared with the glosses of the corpus by hand (column `correct`: 1 = right,
0 = wrong). Precision is the share of right analyses among all analyses; recall counts a word without a right
analysis as a miss.

Current state, with clitics after all words, per token (`evaluation/cg3_stats_2026-12-07.md`):

| Version | Recognised | With a right analysis | Precision | Recall | F1 | Analyses per word |
|---|---|---|---|---|---|---|
| without CG3 | 94.6% | 88.2% | 0.338 | 0.887 | 0.490 | 2.89 |
| with CG3 | 94.6% | 88.1% | 0.453 | 0.886 | 0.599 | 2.16 |

Before the verb module the same version recognised 80.0% of the tokens (precision 0.39, recall 0.63;
`evaluation/interim_stats_2026-12-07.md`). On the four stories without glosses (`evaluation/texts/botlikh_khabar.tsv`,
3,257 tokens) the version with clitics recognises 83.9% of the tokens (66.2% before the verbs); CG3 reduces the
number of analyses per recognised word from 3.03 to 2.07.

`make eval-cg3` reproduces the numbers with CG3. The notebooks in `evaluation/notebooks/` reproduce the evaluation of
the state before the verb module: they install the tools, build the transducer from this repository and write all
tables and figures; the files with the suffix `_with_outputs` are the same notebooks after a run in Google Colab.

| Notebook | Content |
|---|---|
| `botlikh_eval_1_corpus_words.ipynb` | analyses of the words of the corpus, coverage, the table for the manual annotation |
| `botlikh_eval_2_texts_clitics.ipynb` | coverage and ambiguity on the texts without glosses, the two treatments of clitics |
| `botlikh_eval_3_annotation_metrics.ipynb` | precision, recall, F1 and accuracy from the manual annotation, per token and per entry, by part of speech |

## Limitations

* The aorist and the imperative of a verb are built only where a source gives them.
* Plural forms are built only for the nouns whose dictionary entry gives the plural suffix (1,907 of 6,012 lemmas).
* Multiword entries of the dictionaries are not compiled.
* The analyses are not ranked; CG3 removes only what the grammar excludes, and 2.16 analyses per word remain.
* A part of the corpus was used when the transducer was built: words and forms of the corpus that were not recognised
  were added to the lexicon and to the patterns, and the CG3 rules were measured on it. The numbers on the corpus are
  therefore optimistic; the held-out story `lamb` is meant for an independent measurement.

## Data and sources

* **Dictionaries.** `data/botlikh_dicts.xlsx` is the Botlikh part of the *Comparative Andic dictionary database*
  (Moroz et al., 2025, version 0.12, <https://doi.org/10.5281/zenodo.4782876>), which is distributed under the
  Apache License 2.0. The entries come from two dictionaries: Saidova & Abusov (2012), *Ботлихско-русский словарь*
  (SA2012), and Alekseev & Azaev (2019), *Ботлихско-русский словарь* (AA2019). The grammar sketches of the two
  dictionaries and the corpus are the sources of the patterns.
* **Grammar.** Alexeyev, M., & Verhees, S. (to appear). Botlikh. In Y. Koryakov & T. Maisak (eds.), *Handbook
  of Caucasian Languages*. Vol. 2. Berlin/New York: De Gruyter Mouton. Draft version October 2024,
  <https://sverhees.github.io/site/>. The source of the verb patterns and of the CG3 rules (AV2024).
* **Corpus.** Zadykian, S., Naccarato, C., Verhees, S., & Sadakov, I. *Устный корпус ботлихского языка с. Ботлих*.
  Linguistic Convergence Laboratory, HSE University. <https://lingconlab.ru/botlikh/>
* **Texts.** Moroz, G., Naccarato, C., & Verhees, S. (2020). *Буйхалъи ххабарде* [Botlikh stories]. Linguistic
  Convergence Laboratory, HSE University. <https://sverhees.github.io/botlikh_khabar/>
* **Metrics.** Kazakova, T. B., & Moroz, G. A. (2025). *Конечные автоматы в морфологическом анализе 2024/2025*.
  <https://agricolamz.github.io/2025_morphological_transducers/>

The corpus data and the texts belong to their authors and are included here only to make the evaluation
reproducible.

## Licence

The code and the sources of the transducer are distributed under the MIT License (see `LICENSE`). The dictionary data
keep the licence of the Comparative Andic dictionary database (Apache License 2.0).
