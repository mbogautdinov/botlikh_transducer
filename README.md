# Botlikh morphological transducer

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25494069.svg)](https://doi.org/10.5281/zenodo.25494069)

A finite-state morphological analyzer and generator for Botlikh (Andic, Nakh-Daghestanian), written in
[lexd](https://github.com/apertium/lexd) and twol and compiled with [HFST](https://hfst.github.io/), with a
disambiguation grammar in [VISL CG3](https://visl.sdu.dk/cg3.html).

| Module | Lexicon |
|---|---|
| nouns | 6,012 lemmas |
| verbs | 1,410 verbs and 530 causatives |
| adjectives | 1,838 entries |
| invariable words | 1,393 entries |
| numerals, pronouns | closed classes |
| clitics | 32 clitics and the copula |

A detailed description of the project and of every file of the repository is in [`docs/`](docs/):
[`README_internal.md`](docs/README_internal.md) (coverage, decisions, how the lexicons were made, diagrams of the
build) and [`chains.md`](docs/chains.md) (all chains of tags, lexicon by lexicon).

## Requirements

lexd, HFST, VISL CG3 and `make`; Python 3 for the tests and the disambiguation script. On Debian and Ubuntu:

```bash
sudo apt-get install hfst lexd cg3 make
```

If the packages are not found, add the nightly package repository of Apertium first
(`wget -q https://apertium.projectjj.com/apt/install-nightly.sh && sudo bash install-nightly.sh`).

## Build

```bash
make
```

The main analyzer is `bot_allclitics_analyzer.hfstol`: it attaches up to three clitics and the copula to a word of
any part of speech. `make` also builds two other versions, `bot_noclitics_analyzer.hfstol` (no clitics) and
`bot_analyzer.hfstol` (clitics after invariable words and pronouns only), the generators (`*_generator.hfst`) and the
CG3 grammar. `make test` runs the tests.

## Usage

```bash
$ echo "решиди" | hfst-lookup -q bot_allclitics_analyzer.hfstol
решиди	реши<N>><erg>	0.000000

$ echo "реши<N>><pl>" | hfst-lookup -q bot_allclitics_generator.hfst
реши<N>><pl>	реше	0.000000
```

Several words are analysed at once if every word stands on its own line
(`hfst-lookup -q bot_allclitics_analyzer.hfstol < words.txt`). A form with several analyses is printed once per
analysis; a form that is not recognised gets `+?`.

**Disambiguation.** `scripts/cg_disambiguate.py` analyses a running text and removes the analyses that the context
excludes, with the rules of `cg3/botlikh.cg3` (based on the grammar of Alexeyev & Verhees and described in
`cg3/cg3_rules_proposal.md`):

```bash
python3 scripts/cg_disambiguate.py < text.txt
```

**Format of the analysis.** `lemma<POS>>tag>tag=clitic`: `>` separates morphemes, `=` a clitic, and a class prefix
stands before the lemma (`<m>>бечIер<ADJ>` for вечIер). The lemma of a word with a class marker is its class III form
(б-). Forms are written in lower case; the palochka can be `I`, `Ӏ`, `ӏ` or `1`, a nasal vowel `ᴴ` or `н`.

## Evaluation

| Version | Recognised | With a right analysis | Precision | Recall | F1 | Analyses per word |
|---|---|---|---|---|---|---|
| no clitics | 80.6% | 73.7% | 0.42 | 0.74 | 0.54 | 2.27 |
| all clitics | 94.6% | 88.2% | 0.34 | 0.89 | 0.49 | 2.89 |
| all clitics + CG3 | 94.6% | 88.1% | 0.45 | 0.89 | 0.60 | 2.16 |

All analyses of the 1,273 Botlikh tokens of the [Spoken corpus of Botlikh](https://lingconlab.ru/botlikh/) were
compared by hand with the glosses of the corpus; the details and the evaluation on unglossed texts are in
`evaluation/`.

## Limitations

The aorist and the imperative of a verb and the plural of a noun are built only where a dictionary or the corpus
gives them. Irregular verbs, multiword entries and a few rarer forms are not analysed, and the analyses are not
ranked. A part of the corpus was used when the transducer was built, so the numbers above are optimistic.

## Data and sources

* **Dictionaries.** `data/botlikh_dicts.xlsx` is the Botlikh part of the *Comparative Andic dictionary database*
  (Moroz et al., 2025, version 0.12, <https://doi.org/10.5281/zenodo.4782876>, Apache License 2.0), with entries from
  Saidova & Abusov (2012) and Alekseev & Azaev (2019), *Ботлихско-русский словарь*.
* **Grammar.** Alexeyev, M., & Verhees, S. (to appear). Botlikh. In Y. Koryakov & T. Maisak (eds.), *Handbook
  of Caucasian Languages*. Vol. 2. De Gruyter Mouton. Draft version October 2024, <https://sverhees.github.io/site/>.
* **Corpus.** Zadykian, S., Naccarato, C., Verhees, S., & Sadakov, I. *Устный корпус ботлихского языка с. Ботлих*.
  Linguistic Convergence Laboratory, HSE University. <https://lingconlab.ru/botlikh/>
* **Texts.** Moroz, G., Naccarato, C., & Verhees, S. (2020). *Буйхалъи ххабарде* [Botlikh stories]. Linguistic
  Convergence Laboratory, HSE University. <https://sverhees.github.io/botlikh_khabar/>

The corpus data and the texts belong to their authors and are included only to make the evaluation reproducible.

## Citation

> Bogautdinov, M. (2026). *Botlikh morphological transducer* (Version 1.0.0) [Computer software]. Zenodo.
> https://doi.org/10.5281/zenodo.25494069

The metadata are also in `CITATION.cff` (the button “Cite this repository” on GitHub).

## Licence

MIT (see `LICENSE`). The dictionary data keep the licence of the Comparative Andic dictionary database (Apache License
2.0).
