# Botlikh morphological transducer

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25494069.svg)](https://doi.org/10.5281/zenodo.25494069)

A finite-state morphological analyzer and generator for Botlikh (Andic, Nakh-Daghestanian), written in
[lexd](https://github.com/apertium/lexd) and twol and compiled with [HFST](https://hfst.github.io/), with a
disambiguation grammar in [VISL CG3](https://visl.sdu.dk/cg3.html).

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

`make` compiles three versions of the analyzer and the disambiguation grammar. The versions have the same lexicon and
differ in the treatment of clitics:

| File | Clitics |
|---|---|
| `bot_noclitics_analyzer.hfstol` | no clitics are attached to words |
| `bot_allclitics_analyzer.hfstol` | up to three clitics after a word of any part of speech, then (optionally) the copula |
| `bot_analyzer.hfstol` | clitics and the copula after invariable words and pronouns only |

All three versions analyse a clitic that is written as a separate word. The generators (`bot_generator.hfst`,
`bot_noclitics_generator.hfst`, `bot_allclitics_generator.hfst`) are built at the same time. A module can be built
alone, for example `make bot_verbs_analyzer.hfstol`. `make clean` removes the compiled files.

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

### Disambiguation

`scripts/cg_disambiguate.py` analyses a running text with `bot_allclitics_analyzer` and removes the analyses that the
context excludes. The rules (`cg3/botlikh.cg3`) are based on the grammar of Alexeyev & Verhees; each of them is
described in `cg3/cg3_rules_proposal.md`. They remove, for example, the inanimate plural agreement when the sentence
has no plural noun in the absolutive, the question clitic outside a question, the converb reading of the last verb of
a sentence and the aorist reading before the copula. The output has one line per remaining analysis and an empty
line after every sentence:

```bash
python3 scripts/cg_disambiguate.py < text.txt
python3 scripts/cg_disambiguate.py --sections 1 < text.txt   # without the cautious rules
```

### Format of the analysis

An analysis is the lemma, the tag of the part of speech and the tags of the morphemes: `lemma<POS>>tag>tag=clitic`.

* `>` is a boundary between morphemes, `=` is a boundary before a clitic: `килу<N>><apud.lat>`, `ден<PRON><I>=<add>`,
  `ваша<N>=<cop>`.
* A class prefix stands before the lemma: `<m>>бечIер<ADJ>` for вечIер, `<n>>бацIи<V>><aor>` for бацIа. The lemma of a
  word with a class marker is its class III form (б-).
* A clitic that is written as a separate word has no lemma: `=<quot>` for талу.
* Parts of speech: `N`, `V`, `ADJ`, `NUM`, `PRON`, `ADV`, `POSTP`, `PTCL`, `CONJ`, `INTJ`, `ONOM`.

All chains of tags that the transducer can produce, lexicon by lexicon, are listed in [`docs/chains.md`](docs/chains.md).

### Spelling of the input

Forms are written in lower case. The palochka can be written as `I`, `Ӏ`, `ӏ` or `1`; in the analysis it is always the
Latin `I`. A nasalised vowel of the dictionaries (`ᴴ`) can be written as `ᴴ` or `н`. Vowel length and stress are not
written.

## Structure of the repository

```
Makefile                  compiles the transducer and the CG3 grammar, runs the tests
remove_hyphen.twol        removes the morpheme boundary of the lexical side from the surface form
clitic_rl.twol            optional р > л before the clitic =ла (вукIирла // вукIилла), in bot_allclitics only
nouns/  verbs/  adjectives/  numerals/  invariables/
    *_formation.lexd      patterns and affixes, written by hand
    *_lexicon.lexd        the lexicon, generated by scripts/build_*.py (translations after #)
    *.twol                two-level rules, written by hand
    *_manual.tsv, *_closed.tsv        tables written by hand: additions to the dictionaries, closed classes
    *_auto.tsv                        the dictionary entries as read by the scripts (the input of build_*.py)
    *_review.tsv, *_skipped.tsv       entries that are not compiled or need a decision by hand
invariables/
    clitics_formation.lexd, clitics_lexicon.lexd      clitics
    copula_da.lexd, copula_ida.lexd                   the two variants of the copula
pronouns/
    pronouns.lexd, pronouns_bare.lexd, pronouns.twol  a closed class, written by hand
verbs/
    sa_verb_forms.tsv     the forms printed after the verb headwords of SA2012 (aorist, imperative ...), read from the
                          OCR of the printed dictionary: they are absent from the dictionary table
    verbs_irregular.tsv   corpus forms of irregular verbs (not compiled)
cg3/
    botlikh.cg3           the disambiguation rules
    cg3_rules_proposal.md the rules with their grammatical basis and their effect on the corpus
data/botlikh_dicts.xlsx   the dictionary table (Botlikh entries of the Comparative Andic dictionary database)
scripts/                  the scripts that build the lexicons, the disambiguation script and the evaluation scripts
tests/                    test tables, the test of the CG3 grammar and the script that runs the tests
docs/chains.md            all chains of tags, from every lexicon to the end of the word
evaluation/
    corpus/               the words of the corpus with the gold standard and the manual annotation of the analyses
    texts/                texts without glosses
    annotation/           the annotation pages for the texts without glosses
    notebooks/            the notebooks of the evaluation
    *.md, *.tsv           the results of the evaluation
```

## Lexicons

The lexicons are a part of the repository, so `make` does not need Python. To build them again from the dictionary
table and the tables written by hand:

```bash
pip install -r requirements.txt
make lexicons
```

| Script | What it does |
|---|---|
| `split_by_pos.py` | splits `data/botlikh_dicts.xlsx` into one table per part of speech (`data/pos_dicts/`) |
| `parse_invariables.py` | reads the notation of the dictionary entries of the invariable words (variants, optional segments, class markers) → `invariables/invariables_auto.tsv` |
| `parse_adjectives.py` | finds the position of the class marker and the stem of every adjective → `adjectives/adjectives_auto.tsv` |
| `build_nouns.py` | reads the lemmas, the translations and the plural suffix given in the entry (`мн.`) and writes `nouns/nouns_lexicon.lexd`; the suffix becomes a tag of the entry |
| `parse_sa_verbs.py` | reads the forms printed after the verb headwords of SA2012 from the OCR text of the dictionary → `verbs/sa_verb_forms.tsv` (needs the OCR text, which is not in the repository; the result is) |
| `parse_verbs.py` | finds the class marker, the stem, the aorist and the imperative of every verb in both dictionaries and attaches the causatives to their base verbs → `verbs/verbs_auto.tsv` |
| `build_verbs.py` | writes `verbs/verbs_lexicon.lexd`; the aorists and imperatives that the dictionaries do not give are written as commented lines, one per possible ending |
| `build_adjectives.py`, `build_invariables.py`, `build_numerals.py` | write the lexicons of the other modules from the tables |

Entries that the scripts could not read safely are not compiled; they are listed in `*_review.tsv`, `*_skipped.tsv`
and `invariables_mwe.tsv` (multiword entries). Words and forms that are not in the dictionaries are added in
`*_manual.tsv`, with the source of every row.

The other scripts are used for the disambiguation and the evaluation:

| Script | What it does |
|---|---|
| `cg_disambiguate.py` | analyses a text and applies the CG3 grammar (see [Disambiguation](#disambiguation)) |
| `corpus_words.py` | makes the table of the words of the corpus (`evaluation/corpus/botlikh_corpus_words.xlsx`) from the export of the corpus (`botlikh_corpus_merged.xlsx`); the parts of speech and a few corrections of the segmentation and the gloss were then added to the table by hand |
| `make_khabar_texts.py` | collects the texts without glosses into `evaluation/texts/botlikh_khabar.tsv` |
| `rerun_annotation.py` | analyses the words of the corpus again and carries the old manual marks over to the new analyses |
| `evaluate_cg.py` | precision and recall on the corpus with and without CG3, and the effect of every rule |
| `make_annotation_page.py` | makes a page for the manual annotation of the analyses of one text (`evaluation/annotation/`) |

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

`make test` also runs the CG3 grammar on one sentence of the corpus per rule (`tests/cg3_input.txt`) and compares the
result with `tests/cg3_expected.txt`.

The tests are written for `bot_allclitics_analyzer.hfstol` (the default). Most tests of `copula.tsv` fail for the
other two versions, which do not attach the copula to nouns.

## Evaluation

The gold standard is the [Spoken corpus of Botlikh](https://lingconlab.ru/botlikh/): 1,273 Botlikh word tokens
(743 different entries; Russian and Avar words and words with an unclear gloss are excluded). All analyses that the
transducer gives for these words were compared with the glosses of the corpus by hand
(`evaluation/corpus/botlikh_corpus_annotation_v4.xlsx`, column `correct`: 1 = right, 0 = wrong). Precision is the
share of right analyses among all analyses; recall counts a word without a right analysis as a miss.

| Version (all tokens) | Recognised | With a right analysis | Precision | Recall | F1 | Analyses per word |
|---|---|---|---|---|---|---|
| no clitics | 80.6% | 73.7% | 0.42 | 0.74 | 0.54 | 2.27 |
| all clitics | 94.6% | 88.2% | 0.34 | 0.89 | 0.49 | 2.89 |
| all clitics + CG3 | 94.6% | 88.1% | 0.45 | 0.89 | 0.60 | 2.16 |

On four texts without glosses (`evaluation/texts/botlikh_khabar.tsv`, 3,257 tokens) the version without clitics
recognises 68.4% of the tokens and the version with clitics after all words 83.9%; CG3 reduces the number of
analyses per recognised word from 3.03 to 2.07.

The detailed results are in `evaluation/`: `interim_stats_2026-12-07.md` (by part of speech, before and after the verb
module) and `cg3_stats_2026-12-07.md` (with CG3, by rule). `make eval-cg3` reproduces the numbers with CG3.

The notebooks in `evaluation/notebooks/` reproduce the first evaluation, made before the verb module (all clitics:
80.0% recognised, precision 0.39, recall 0.63): they install the tools, build the transducer from this repository and
write all tables and figures. The files with the suffix `_with_outputs` are the same notebooks after a run in Google
Colab: they show all tables and figures without running anything.

| Notebook | Content |
|---|---|
| `botlikh_eval_1_corpus_words.ipynb` | analyses of the words of the corpus, coverage, the table for the manual annotation |
| `botlikh_eval_2_texts_clitics.ipynb` | coverage and ambiguity on the texts without glosses, the two treatments of clitics |
| `botlikh_eval_3_annotation_metrics.ipynb` | precision, recall, F1 and accuracy from the manual annotation, per token and per entry, by part of speech |

## Limitations

* Verbs: the aorist and the imperative are built only where a dictionary or the corpus gives them. Not analysed:
  irregular verbs, the short progressive converb, verb forms outside the paradigms of the grammars, verbs with two
  class markers, causatives without a base verb in the dictionaries.
* Nouns: plural forms are built only for the nouns whose dictionary entry gives the plural suffix (1,907 of 6,012
  lemmas); the plural has no local cases.
* Adjectives with the class marker inside the word, local cases of adjectives and participles, and the reflexive of
  the third person are not analysed.
* A nasal vowel must be written (ᴴ or н).
* Multiword entries of the dictionaries are not compiled.
* The analyses are not ranked. CG3 removes only the analyses that the grammar excludes; 2.16 analyses per word remain
  on the corpus.
* A part of the corpus was used when the transducer was built: words and forms of the corpus that were not recognised
  were added to the lexicon and to the patterns, and the CG3 rules were measured on it.

## Data and sources

* **Dictionaries.** `data/botlikh_dicts.xlsx` is the Botlikh part of the *Comparative Andic dictionary database*
  (Moroz et al., 2025, version 0.12, <https://doi.org/10.5281/zenodo.4782876>), which is distributed under the
  Apache License 2.0. The entries come from two dictionaries: Saidova & Abusov (2012), *Ботлихско-русский словарь*
  (SA2012), and Alekseev & Azaev (2019), *Ботлихско-русский словарь* (AA2019). The grammar sketches of the two
  dictionaries and the corpus are the sources of the patterns.
* **Grammar.** Alexeyev, M., & Verhees, S. (to appear). Botlikh. In Y. Koryakov & T. Maisak (eds.), *Handbook
  of Caucasian Languages*. Vol. 2. Berlin/New York: De Gruyter Mouton. Draft version October 2024,
  <https://sverhees.github.io/site/>. The source of the verb patterns and of the disambiguation rules.
* **Corpus.** Zadykian, S., Naccarato, C., Verhees, S., & Sadakov, I. *Устный корпус ботлихского языка с. Ботлих*.
  Linguistic Convergence Laboratory, HSE University. <https://lingconlab.ru/botlikh/>
* **Texts.** Moroz, G., Naccarato, C., & Verhees, S. (2020). *Буйхалъи ххабарде* [Botlikh stories]. Linguistic
  Convergence Laboratory, HSE University. <https://sverhees.github.io/botlikh_khabar/>
* **Metrics.** Kazakova, T. B., & Moroz, G. A. (2025). *Конечные автоматы в морфологическом анализе 2024/2025*.
  <https://agricolamz.github.io/2025_morphological_transducers/>

The corpus data and the texts belong to their authors and are included here only to make the evaluation
reproducible.

## Citation

If you use the transducer, please cite it:

> Bogautdinov, M. (2026). *Botlikh morphological transducer* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25494069

The metadata are also in `CITATION.cff` (the button “Cite this repository” on GitHub).

## Licence

The code and the sources of the transducer are distributed under the MIT License (see `LICENSE`). The dictionary data
keep the licence of the Comparative Andic dictionary database (Apache License 2.0).
