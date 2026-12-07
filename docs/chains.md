# Chains of tags, from every lexicon to the end of the word

This file lists every sequence of tags that the transducer can produce after a lemma, for every stem lexicon. It was made
from the compiled lexd patterns (2026-12-07): every entry of a stem lexicon was replaced by a dummy lemma `LEMMA`, one per
set of entry tags, and all analyses of the result were listed and folded into a tree.

How to read it:

* `LEMMA<V>` is the lemma with its part of speech; `<m> | <f> | … LEMMA` is a class prefix before the lemma.
* `><tag>` is the next morpheme, `=<tag>` is a clitic. `a | b` means ‘a or b’ at this place.
* ‘(end)’ means that the chain may stop here; ‘then’ lists what may follow.
* The heading is the name of the lexicon in the lexd files, with a short explanation in brackets; a name ending in
  `Cl` is the same lexicon for the words with a class prefix. The number is the number of complete chains.

After any of these chains, the version `bot_allclitics` allows a chain of 0-3 clitics (`=<add>`, `=<cq>` … 32 clitics of
`invariables/clitics_lexicon.lexd`), then optionally the copula `=<cop>` (да after a vowel or й, ида after a consonant or
instead of a final -а) and one more clitic. The version `bot` allows the clitics and the copula only after the invariable
words and the pronouns; `bot_noclitics` allows none. Every version also analyses one clitic written as a separate word
(`=<quot>`).

## Nouns

`nouns/nouns_lexicon.lexd`: NounH (lemmas whose entry gives the plural suffix; the tag of the suffix chooses the plural pattern, the chains are the same for all of them), NounU (no plural).

### NounH (nouns with plural) (all entries): 22 chains
- `LEMMA<N>` (end), or then:
  - `><erg> | ><gen> | ><dat> | ><sup.lat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
  - `><sup> | ><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `><pl>` (end), or then `><erg> | ><gen> | ><dat>`

### NounU (nouns without plural): 18 chains
- `LEMMA<N>` (end), or then:
  - `><erg> | ><gen> | ><dat> | ><sup.lat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
  - `><sup> | ><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`

## Verbs

`verbs/verbs_lexicon.lexd`. VStem: the bare stem (habitual, progressive, past participle …); VInf: the infinitive stem (infinitive, masdar, future, participles, negative forms); VAor and VImp: the aorist and the imperative as the dictionaries give them; VLhi: complex verbs in -лъи (ваъалъи), whose finite forms are analytic, so only the infinitive is built; VCaus and VCausAor: causatives in -ай and their aorists. A lexicon with the suffix Cl contains the verbs with a class prefix; `><CL>` after `><fut>` / `><neg.fut>` is the same class as the prefix (the future agrees with the same noun as the prefix). The prefix and the suffix of a participle are independent.

### VAor (aorist stem): 2 chains
- `LEMMA<V> ><aor> | ><cvb>`

### VAorCl (aorist stem, class): 10 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V> ><aor> | ><cvb>`

### VCaus (causatives): 141 chains
- `LEMMA<V> ><caus>` then:
  - `><is>` then:
    - `><msd>` (end), or then:
      - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
      - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
    - `><fut> | ><neg.fut> ><m> | ><f> | ><n> | ><inan.pl> | ><an.pl>`
    - `><an.fut.ptcp> | ><an.prs.ptcp> | ><inan.prs.ptcp> | ><neg.pst.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><neg.aor> | ><neg.cvb> | ><neg.prog> | ><neg.cond>`
    - `><an> | ><inan> ><is> ><neg.prs.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.fut.ptcp> ><f> | ><n> | ><inan.pl> | ><an.pl>`
  - `><inf>` (end), or then:
    - `=<aux> ><aor> | ><cvb> | ><hab> | ><imp>`
  - `><msd>` (end), or then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `=<aux> ><aor> | ><cvb> | ><hab> | ><imp>`

### VCausAor (causative aorist): 2 chains
- `LEMMA<V> ><caus.aor> | ><caus.cvb>`

### VCausAorCl (causative aorist, class): 10 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V> ><caus.aor> | ><caus.cvb>`

### VCausCl (causatives, class): 665 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V> ><caus>` then:
  - `><is>` then:
    - `><msd>` (end), or then:
      - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
      - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
    - `><fut> | ><neg.fut> ><CL>`
    - `><an.fut.ptcp> | ><an.prs.ptcp> | ><inan.prs.ptcp> | ><neg.pst.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><neg.aor> | ><neg.cvb> | ><neg.prog> | ><neg.cond>`
    - `><an> | ><inan> ><is> ><neg.prs.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.fut.ptcp> ><f> | ><n> | ><inan.pl> | ><an.pl>`
  - `><inf>` (end), or then:
    - `=<aux> ><aor> | ><cvb> | ><hab> | ><imp>`
  - `><msd>` (end), or then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `=<aux> ><aor> | ><cvb> | ><hab> | ><imp>`

### VImp (imperative): 1 chain
- `LEMMA<V> ><imp>`

### VImpCl (imperative, class): 5 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V> ><imp>`

### VInf (infinitive stem): 118 chains
- `LEMMA<V>` then:
  - `><is>` then:
    - `><msd>` (end), or then:
      - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
      - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
    - `><fut> | ><neg.fut> ><m> | ><f> | ><n> | ><inan.pl> | ><an.pl>`
    - `><an.fut.ptcp> | ><an.prs.ptcp> | ><inan.prs.ptcp> | ><neg.pst.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><neg.aor> | ><neg.cvb> | ><neg.prog> | ><neg.cond>`
    - `><an> | ><inan> ><is> ><neg.prs.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.fut.ptcp> ><f> | ><n> | ><inan.pl> | ><an.pl>`
  - `><inf>`

### VInfCl (infinitive stem, class): 550 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V>` then:
  - `><is>` then:
    - `><msd>` (end), or then:
      - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
      - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
    - `><fut> | ><neg.fut> ><CL>`
    - `><an.fut.ptcp> | ><an.prs.ptcp> | ><inan.prs.ptcp> | ><neg.pst.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><neg.aor> | ><neg.cvb> | ><neg.prog> | ><neg.cond>`
    - `><an> | ><inan> ><is> ><neg.prs.ptcp>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><m> | ><f> | ><n> | ><inan.pl>`
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.fut.ptcp> ><f> | ><n> | ><inan.pl> | ><an.pl>`
  - `><inf>`

### VLhi (-лъи verbs): 1 chain
- `LEMMA<V> ><inf>`

### VLhiCl (-лъи verbs, class): 5 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V> ><inf>`

### VStem (bare stem): 22 chains
- `LEMMA<V>` then:
  - `><pst.ptcp>` then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><m> | ><f> | ><n> | ><inan.pl>`
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><cond> | ><opt> | ><prog> | ><proh> | ><simil>`
  - `><th> ><temp>`
  - `><hab>` (end), or then `><neg>`

### VStemCl (bare stem, class): 110 chains
- `<m> | <f> | <n> | <inan.pl> | <an.pl> LEMMA<V>` then:
  - `><pst.ptcp>` then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><m> | ><f> | ><n> | ><inan.pl>`
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><cond> | ><opt> | ><prog> | ><proh> | ><simil>`
  - `><th> ><temp>`
  - `><hab>` (end), or then `><neg>`

## Adjectives

`adjectives/adjectives_lexicon.lexd`: four lexicons by the place of the class marker.

### AdjNo (no class marker): 10 chains
- `LEMMA<ADJ>` (end), or then:
  - `><m.obl> | ><nm.obl> | ><pl.obl> ><erg> | ><gen> | ><dat>`

### AdjPre (class prefix): 20 chains
- `<an.pl> LEMMA<ADJ>` (end), or then:
  - `><pl.obl> ><erg> | ><gen> | ><dat>`
- `<f> | <n> | <inan.pl> LEMMA<ADJ>` (end), or then:
  - `><nm.obl> ><erg> | ><gen> | ><dat>`
- `<m> LEMMA<ADJ>` (end), or then:
  - `><m.obl> ><erg> | ><gen> | ><dat>`

### AdjPreSuf (prefix and suffix): 20 chains
- `<an.pl> LEMMA<ADJ>` (end), or then:
  - `><pl.obl> ><erg> | ><gen> | ><dat>`
- `<f> | <n> | <inan.pl> LEMMA<ADJ>` (end), or then:
  - `><nm.obl> ><erg> | ><gen> | ><dat>`
- `<m> LEMMA<ADJ>` (end), or then:
  - `><m.obl> ><erg> | ><gen> | ><dat>`

### AdjSuf (class suffix): 14 chains
- `LEMMA<ADJ>` then:
  - `><an.pl>` (end), or then:
    - `><pl.obl> ><erg> | ><gen> | ><dat>`
  - `><m> | ><f> | ><n> | ><inan.pl>`
  - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`

## Numerals

`numerals/numerals_lexicon.lexd`; the tags in square brackets are the tags of the entries that select the patterns (th_j, th_ji, th_0: the ordinal stem is built with -й-, -йи- or without a suffix; short: the short stem of 10 (гьацI-); ordonly: the stem occurs only in ordinals (гьакьудазару-); shorth: the short stem of a compound hundred before -да (гьакьубешунда); hyph: a compound hundred written with a hyphen in AA2019 (инлIи-бешунуда)).

### Big (compound hundreds, thousands) with tags [shorth]: 7 chains
- `LEMMA<NUM> ><num>` (end), or then:
  - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`

### Big (compound hundreds, thousands) with tags [th_j]; [th_j,hyph]: 41 chains
- `LEMMA<NUM>` then:
  - `><th>` then:
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><lnk>`

### Big (compound hundreds, thousands) with tags [th_j,ordonly]: 33 chains
- `LEMMA<NUM> ><th>` then:
  - `><an.ord>` then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><f> | ><n>` (end), or then:
      - `><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><m>` (end), or then:
      - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><inan.ord>` (end), or then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><f> | ><n>` (end), or then:
      - `><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><m>` (end), or then:
      - `><m.obl> ><erg> | ><gen> | ><dat>`

### DistrOne (distributive ‘one’): 7 chains
- `LEMMA<NUM><distr> ><m> | ><f> | ><n> | ><inan.pl> | ><an.pl> | ><an> | ><inan>`

### DistrStem (distributive stems): 3 chains
- `LEMMA<NUM><distr> ><num>` (end), or then `><an> | ><inan>`

### Hundred (hundred): 41 chains
- `LEMMA<NUM>` then:
  - `><th>` then:
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><lnk>`

### MultStem (multiplicative stems) (all entries): 2 chains
- `LEMMA<NUM> ><mult>` (end), or then `><num>`

### One (‘one’): 20 chains
- `LEMMA<NUM>` then:
  - `><f> | ><n> | ><inan.pl>` (end), or then:
    - `><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><an.pl>` (end), or then:
    - `><pl.obl> ><erg> | ><gen> | ><dat>`
  - `><m>` (end), or then:
    - `><m.obl> ><erg> | ><gen> | ><dat>`

### OneOrd (ordinal ‘first’): 17 chains
- `LEMMA<NUM> ><th> ><inan.ord>` (end), or then:
  - `><an.pl>` (end), or then:
    - `><pl.obl> ><erg> | ><gen> | ><dat>`
  - `><f> | ><n>` (end), or then:
    - `><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><m>` (end), or then:
    - `><m.obl> ><erg> | ><gen> | ><dat>`

### Ten (ten) with tags [short]: 1 chain
- `LEMMA<NUM> ><lnk>`

### Ten (ten) with tags [th_j]: 52 chains
- `LEMMA<NUM>` then:
  - `><fract> | ><lnk>`
  - `><th>` then:
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><col>` (end), or then:
      - `><m.obl> | ><nm.obl> | ><pl.obl> ><erg> | ><gen> | ><dat>`

### Thousand (thousand): 41 chains
- `LEMMA<NUM>` then:
  - `><th>` then:
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><lnk>`

### Unit (units 2–9) with tags [th_0]: 95 chains
- `LEMMA<NUM><stem>`
- `LEMMA<NUM>` then:
  - `><fract>`
  - `><ten.lnk>` (end), or then `><num>`
  - `><ten>` then:
    - `><num>` (end), or then:
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><lnk>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><col>` (end), or then:
      - `><m.obl> | ><nm.obl> | ><pl.obl> ><erg> | ><gen> | ><dat>`
  - `><an.ord>` then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><f> | ><n>` (end), or then:
      - `><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><m>` (end), or then:
      - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><inan.ord>` (end), or then:
    - `><an.pl>` (end), or then:
      - `><pl.obl> ><erg> | ><gen> | ><dat>`
    - `><f> | ><n>` (end), or then:
      - `><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><m>` (end), or then:
      - `><m.obl> ><erg> | ><gen> | ><dat>`

### Unit (units 2–9) with tags [th_j]; [th_ji,th_j]: 95 chains
- `LEMMA<NUM><stem>`
- `LEMMA<NUM>` then:
  - `><fract>`
  - `><th>` then:
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
  - `><ten.lnk>` (end), or then `><num>`
  - `><ten>` then:
    - `><num>` (end), or then:
      - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><an.ord>` then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><inan.ord>` (end), or then:
      - `><an.pl>` (end), or then:
        - `><pl.obl> ><erg> | ><gen> | ><dat>`
      - `><f> | ><n>` (end), or then:
        - `><nm.obl> ><erg> | ><gen> | ><dat>`
      - `><m>` (end), or then:
        - `><m.obl> ><erg> | ><gen> | ><dat>`
    - `><lnk>`
  - `><num>` (end), or then:
    - `><m.obl> | ><nm.obl> ><erg> | ><gen> | ><dat>`
    - `><col>` (end), or then:
      - `><m.obl> | ><nm.obl> | ><pl.obl> ><erg> | ><gen> | ><dat>`

## Pronouns

`pronouns/pronouns.lexd` (stems and patterns in one file). The bare stems of `pronouns/pronouns_bare.lexd` (WhoBare эн-, DemBare гьаце-, гоце-) have no chains of their own: they occur only with 1-3 clitics.

### AllLong (‘all’, long stem): 3 chains
- `LEMMA<PRON><all> ><pl.obl> ><erg> | ><gen> | ><dat>`

### AllNom (‘all’): 1 chain
- `LEMMA<PRON><all>`

### DemStem (demonstratives) with tags []: 53 chains
- `LEMMA<PRON><dem>` then:
  - `><m> | ><f> | ><n> | ><inan.pl> | ><an.pl>`
  - `><nm.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `><m.obl> | ><pl.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat> | ><gen><an.pl> | ><gen><f> | ><gen><m>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`

### DemStem (demonstratives) with tags [simple]: 54 chains
- `LEMMA<PRON><dem>` then:
  - `><m> | ><f> | ><n> | ><inan.pl> | ><an.pl> | ><in.lat>`
  - `><nm.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `><m.obl> | ><pl.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat> | ><gen><an.pl> | ><gen><f> | ><gen><m>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`

### DetStem (‘every’): 20 chains
- `LEMMA<PRON><every>` then:
  - `><an.pl>` (end), or then:
    - `><pl.obl> ><erg> | ><gen> | ><dat>`
  - `><f> | ><n> | ><inan.pl>` (end), or then:
    - `><nm.obl> ><erg> | ><gen> | ><dat>`
  - `><m>` (end), or then:
    - `><m.obl> ><erg> | ><gen> | ><dat>`

### PersErg (personal, ergative): 2 chains
- `LEMMA<PRON><I><erg>` (end), or then `><refl>`

### PersNom (personal pronouns) with tags []: 2 chains
- `LEMMA<PRON><I>` (end), or then `><refl>`

### PersNom (personal pronouns) with tags [erg0]: 16 chains
- `LEMMA<PRON><we.excl> | LEMMA<PRON><we.excl><erg> | LEMMA<PRON><we.incl> | LEMMA<PRON><we.incl><erg> | LEMMA<PRON><you.pl> | LEMMA<PRON><you.pl><erg> | LEMMA<PRON><you.sg> | LEMMA<PRON><you.sg><erg>` (end), or then `><refl>`

### PersObl (personal, oblique stem): 125 chains
- `LEMMA<PRON><I><obl> | LEMMA<PRON><we.excl><obl> | LEMMA<PRON><we.incl><obl> | LEMMA<PRON><you.pl><obl> | LEMMA<PRON><you.sg><obl>` then:
  - `><apud.lat> | ><in.lat> | ><sub.lat>`
  - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `><gen> | ><dat> | ><gen><an.pl> | ><gen><f> | ><gen><inan.pl> | ><gen><m> | ><gen><n>` (end), or then `><refl>`

### QualStem (‘such’, ‘which’): 10 chains
- `LEMMA<PRON><such> | LEMMA<PRON><which> ><m> | ><f> | ><n> | ><inan.pl> | ><an.pl>`

### ThirdObl (3rd person, oblique stem): 48 chains
- `LEMMA<PRON><dem>` then:
  - `><nm.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`
  - `><m.obl> | ><pl.obl>` then:
    - `><erg> | ><gen> | ><dat> | ><apud.lat> | ><in.lat> | ><sub.lat> | ><gen><an.pl> | ><gen><f> | ><gen><m>`
    - `><cont> | ><apud> | ><in> | ><sub>` (end), or then `><el>`

### ThirdStem (3rd person): 5 chains
- `LEMMA<PRON><dem> ><m> | ><f> | ><n> | ><inan.pl> | ><an.pl>`

### WhatObl (‘what’, oblique stem): 3 chains
- `LEMMA<PRON><what><obl> ><erg> | ><gen> | ><dat>`

### WhatStem (‘what’): 2 chains
- `LEMMA<PRON><what> ><n> | ><inan.pl>`

### WhoObl (‘who’, oblique stem): 7 chains
- `LEMMA<PRON><who><obl> ><erg> | ><dat> | ><gen><an.pl> | ><gen><f> | ><gen><inan.pl> | ><gen><m> | ><gen><n>`

### WhoStem (‘who’): 3 chains
- `LEMMA<PRON><who> ><m> | ><f> | ><an.pl>`

## Invariable words

`invariables/invariables_lexicon.lexd`. An adverb or particle with a class marker has one entry per class, with the class tag after the part of speech.

### Adv (adverbs): 5 chains
- `LEMMA<ADV> | LEMMA<ADV><an.pl> | LEMMA<ADV><f> | LEMMA<ADV><m> | LEMMA<ADV><n>`

### Conj (conjunctions): 5 chains
- `LEMMA<CONJ> | LEMMA<CONJ><an.pl> | LEMMA<CONJ><f> | LEMMA<CONJ><m> | LEMMA<CONJ><n>`

### Intj (interjections): 5 chains
- `LEMMA<INTJ> | LEMMA<INTJ><an.pl> | LEMMA<INTJ><f> | LEMMA<INTJ><m> | LEMMA<INTJ><n>`

### Onom (onomatopoeia): 1 chain
- `LEMMA<ONOM>`

### Postp (postpositions): 5 chains
- `LEMMA<POSTP> | LEMMA<POSTP><an.pl> | LEMMA<POSTP><f> | LEMMA<POSTP><m> | LEMMA<POSTP><n>`

### Ptcl (particles): 5 chains
- `LEMMA<PTCL> | LEMMA<PTCL><an.pl> | LEMMA<PTCL><f> | LEMMA<PTCL><m> | LEMMA<PTCL><n>`

### VerbPart (part of a compound verb): 1 chain
- `LEMMA<V>`

