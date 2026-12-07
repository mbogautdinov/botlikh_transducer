"""Make the annotation page for one text of evaluation/texts/botlikh_khabar.tsv.

Usage (from the root of the repository, after `make`):
    python3 scripts/make_annotation_page.py lamb
    python3 scripts/make_annotation_page.py happiness --analyzer bot_allclitics_analyzer

Output: evaluation/annotation/annotate_<text_id>.html, one self-contained page (data inside, no internet needed).
The page shows every analysis of every word that the transducer gives (before any disambiguation: no CG3, no ranking)
and writes the marks into a CSV table (see evaluation/annotation/README.md).

Tokenisation is the same as in evaluation/notebooks/botlikh_eval_2_texts_clitics.ipynb: punctuation is removed and the
first letter is made lower-case for the lookup; the word is shown as it is written in the text.
The Russian translation of a root is taken from the comments of the lexicons (*_lexicon.lexd, pronouns.lexd).
"""
import argparse
import html
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
TEXTS = ROOT / "evaluation" / "texts" / "botlikh_khabar.tsv"
OUT = ROOT / "evaluation" / "annotation"
TEMPLATE = OUT / "annotation_template.html"

SPLIT = re.compile(r"([\s.,;:!?…«»\"“”„()\[\]{}<>/\\–—]+)")
HAS_LETTER = re.compile(r"[^\W\d_]")
POS_TAGS = {"N", "V", "ADJ", "NUM", "PRON", "ADV", "POSTP", "PTCL", "CONJ", "INTJ", "ONOM"}
POS_RU = {"N": "noun", "V": "verb", "ADJ": "adj", "NUM": "num", "PRON": "pron", "ADV": "adv", "POSTP": "postp",
          "PTCL": "particle", "CONJ": "conj", "INTJ": "intj", "ONOM": "onom", "CLITIC": "clitic"}
LEXICONS = {  # file: (part of speech of its lemmas, lexicons whose comments are translations; None = all)
    "nouns/nouns_lexicon.lexd": ("N", None),
    "adjectives/adjectives_lexicon.lexd": ("ADJ", None),
    "numerals/numerals_lexicon.lexd": ("NUM", None),
    "verbs/verbs_lexicon.lexd": ("V", {"VStem", "VStemCl", "VInf", "VInfCl", "VLhi", "VLhiCl"}),
    "invariables/invariables_lexicon.lexd": (None, None),
    "pronouns/pronouns.lexd": (None, None),
}


def read_glosses():
    """lemma -> part of speech -> Russian translations, from the comments of the lexicons"""
    out = defaultdict(lambda: defaultdict(list))
    for f, (pos0, allowed) in LEXICONS.items():
        lex = None
        for line in (ROOT / f).read_text(encoding="utf-8").splitlines():
            m = re.match(r"LEXICON\s+(\S+)", line)
            if m:
                lex = m.group(1)
                continue
            if line.lstrip().startswith("#") or "#" not in line or ":" not in line:
                continue
            if allowed is not None and lex not in allowed:
                continue
            entry, gloss = line.split("#", 1)
            upper = entry.strip().split(":", 1)[0]
            lemma = upper.split("<", 1)[0]
            tags = re.findall(r"<([A-Z]+)>", upper)
            pos = pos0 or (tags[0] if tags else None)
            if not lemma or not pos:
                continue
            for g in [x.strip() for x in gloss.split("|")]:
                if g and not re.match(r"^-\S* \(", g) and g not in out[lemma][pos]:
                    out[lemma][pos].append(g)
    return out


def parse_analysis(a):
    """'<n>>бацIи<V>><aor>' -> lemma, part of speech, display parts [(text, kind)], kind: lemma | gram | sep.
    The part-of-speech tag is not shown inside the gloss (it is shown as a badge); a tag that follows the lemma or
    another tag without a boundary is joined with a dot (ден<PRON><I> -> ден.I, кIеда<NUM><stem> -> кIеда.stem)."""
    parts, lemma, pos = [], "", None
    for tok in re.findall(r"<[^>]+>|[=>]|[^<>=]+", a):
        if tok in (">", "="):
            if not (parts and parts[-1][1] == "sep"):
                parts.append(("-" if tok == ">" else "=", "sep"))
            elif tok == "=":
                parts[-1] = ("=", "sep")
        elif tok.startswith("<"):
            t = tok[1:-1]
            if t in POS_TAGS and pos is None:
                pos = t
                continue
            if parts and parts[-1][1] in ("lemma", "gram"):
                parts.append((".", "sep"))
            parts.append((t, "gram"))
        else:
            lemma = tok
            if parts and parts[-1][1] in ("lemma", "gram"):
                parts.append(("-", "sep"))
            parts.append((tok, "lemma"))
    while parts and parts[-1][1] == "sep":
        parts.pop()
    if pos is None and a.startswith("="):
        pos = "CLITIC"
    return lemma, pos, parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text_id")
    ap.add_argument("--analyzer", default="bot_allclitics_analyzer")
    a = ap.parse_args()

    texts = pd.read_csv(TEXTS, sep="\t")
    t = texts[texts["text_id"] == a.text_id].sort_values("sentence_nr")
    if t.empty:
        raise SystemExit("no text " + a.text_id + "; texts: " + ", ".join(texts["text_id"].unique()))

    sentences, forms = [], []
    for r in t.itertuples():
        pieces, n = [], 0
        for piece in SPLIT.split(str(r.botlikh)):
            if not piece:
                continue
            core = piece.strip("-")
            if not SPLIT.fullmatch(piece) and core and HAS_LETTER.search(core):
                n += 1
                lead = piece[: len(piece) - len(piece.lstrip("-"))]
                trail = piece[len(lead) + len(core):]
                if lead:
                    pieces.append({"text": lead})
                form = core[:1].lower() + core[1:]
                pieces.append({"text": core, "token": n, "form": form})
                forms.append(form)
                if trail:
                    pieces.append({"text": trail})
            else:
                pieces.append({"text": piece})
        sentences.append({"nr": int(r.sentence_nr), "ru": str(r.russian), "pieces": pieces})

    fst = ROOT / (a.analyzer + ".hfstol")
    uniq = list(dict.fromkeys(forms))
    out = subprocess.run(["hfst-lookup", "-q", str(fst)], input="\n".join(uniq) + "\n",
                         capture_output=True, text=True, check=True).stdout
    res = defaultdict(list)
    for line in out.splitlines():
        p = line.split("\t")
        if len(p) >= 2 and not p[1].endswith("+?") and p[1] not in res[p[0]]:
            res[p[0]].append(p[1])

    glosses = read_glosses()
    words = {}
    for f in uniq:
        an = []
        for x in sorted(res.get(f, [])):
            lemma, pos, parts = parse_analysis(x)
            tr = glosses.get(lemma, {}).get(pos, []) if lemma else []
            an.append({"raw": x, "lemma": lemma, "pos": pos or "", "pos_ru": POS_RU.get(pos, pos or ""),
                       "parts": parts, "tr": "; ".join(tr[:4])})
        words[f] = an

    data = {"text_id": a.text_id, "title": t["title"].iloc[0], "title_ru": t["title_ru"].iloc[0],
            "analyzer": a.analyzer, "sentences": sentences, "words": words}
    page = TEMPLATE.read_text(encoding="utf-8")
    page = page.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    page = page.replace("__TITLE__", html.escape(f"Разметка: {data['title_ru']}"))
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"annotate_{a.text_id}.html"
    target.write_text(page, encoding="utf-8")
    n_tok = sum(1 for s in sentences for p in s["pieces"] if "token" in p)
    print(target, "|", len(sentences), "sentences,", n_tok, "tokens,", sum(1 for f in forms if words[f]), "with analyses")


if __name__ == "__main__":
    main()
