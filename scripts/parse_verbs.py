"""Type the verb entries of both dictionaries and write the table for the lexd builder (scripts/build_verbs.py).

Usage (from the root of the repository):  python3 scripts/parse_verbs.py

Input : data/botlikh_dicts.xlsx       the dictionary table (pos = verb), SA2012 and AA2019
        verbs/sa_verb_forms.tsv       the forms printed after the verb headwords of SA2012 (scripts/parse_sa_verbs.py);
                                      they are absent from the digitised table and were read from the OCR of the print
Output: verbs/verbs_auto.tsv          one row per verb (lemma + class + stem + aorist + imperative), and one row per
                                      causative attached to its base verb
        verbs/verbs_skipped.tsv       entries that are not compiled, with the reason
        verbs/verbs_review.tsv        verbs that are both with and without a class marker (the dictionaries differ):
                                      both are compiled; to be decided by hand (verbs/verbs_manual.tsv)

Sources of the morphology: SA2012 pp. 554-556, AA2019 pp. 531-532, Alexeyev & Verhees (draft 2024, AV2024) section 3.6.
  - The citation form is the infinitive: stem + -и, -й after a labialized consonant (инкв- : инкуй), -лъи for the
    complex verbs whose finite forms are analytic (ваъалъи: вукIе, вукIа ...); these have the infinitive only.
  - The class marker of the agreeing verbs: AA2019 writes it before '=' (б=ацIи), SA2012 marks the entry as agreeing
    and separates the marker by '/' (б/ацI/и, гьеа/б/иш/и), or prints a class I headword with the class forms in
    brackets (ВИНЩИ (йинщи II, мищи мн. II, нищи мн. I ...)). The lemma is given in the class III form.
  - Nasal stems: the markers of class III and of the human plural are м-, н- and the vowel loses its nasality
    (AV2024 2.5: w-ãʔ-a, m-aʔ-a); the nasal vowel is written ᴴ (AA2019) or н (SA2012) in the other classes.
  - The aorist / general converb (-у, -а, -ив) and the imperative (-а, -и, irregular -уба ...) are lexical: they are
    taken from the dictionaries (SA2012 list of forms; AA2019 'псв'), nothing is guessed.
  - Causatives (-ай, 'понуд. от X') are attached to the base verb, as in the corpus (щард-а=мал-е spread-caus=aux-hab).
    Iteratives ('многокр.') are verbs of their own.
"""
import csv
import re
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from parse_invariables import gloss_of  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VERBS = ROOT / "verbs"
MARKERS = "бвйрмн"
VOWELS = "аеиоуэыюя"
CONS = "бвгджзклмнпрстфхцчшщъьI"


def norm(s):
    """dictionary spelling -> lexicon spelling: no stress marks, lower case, palochka = Latin I, no soft hyphen"""
    s = unicodedata.normalize("NFC", str(s)).replace("́", "").replace("̀", "").replace("­", "")
    s = s.replace("Ӏ", "I").replace("ӏ", "I")
    s = s.replace("I", "").lower().replace("", "I").replace("ё", "е")
    return s.strip()


def ocr(s):
    """a form of the SA2012 list (OCR): -б/-6 for -о, й for a stressed и"""
    s = norm(s).replace("i", "I").replace("6", "о").strip()
    return s


def key(s):
    """spelling key: the nasal vowel ᴴ (AA2019) = н (SA2012), no boundaries"""
    return re.sub(r"[/\\=]", "", s).replace("ᴴ", "н")


# ---------------------------------------------------------------------------
# class marker and stem of one dictionary lemma
# ---------------------------------------------------------------------------

def split_class(raw, agreeing, sa_class_forms):
    """-> (pre, marker, rest, nasal) or None. pre + marker + rest is the lemma as written (marker of any class)."""
    if "=" in raw:                                        # AA2019: б=ацIи, в=аᴴъи
        m, rest = raw.split("=", 1)
        if m not in MARKERS:
            return None
        return "", m, rest.replace("\\", "").replace("/", ""), m in "мн" or "ᴴ" in rest[:3]
    segs = raw.replace("\\", "").split("/")
    if agreeing:                                          # SA2012 with the mark 'agreeing'
        idx = [i for i, x in enumerate(segs) if x in MARKERS]
        if len(idx) == 1:
            i = idx[0]
            m, rest = segs[i], "".join(segs[i + 1:])
        else:
            # marker written together with the stem: ссе/букк/и, гьеада/букк/и, ре/ццат/ай, ракIвара/мугъ/и
            cand = [i for i, x in enumerate(segs) if x[:1] in MARKERS and len(x) > 1]
            cand.sort(key=lambda i: "бмвр".find(segs[i][0]) if segs[i][0] in "бмвр" else 9)
            if len(idx) > 1 or not cand:
                return None
            i = cand[0]
            m, rest = segs[i][0], segs[i][1:] + "".join(segs[i + 1:])
        pre = "".join(segs[:i])
        return pre, m, rest, m in "мн"
    if sa_class_forms:                                    # SA2012 class I headword with class forms in brackets
        lemma = "".join(segs)
        if lemma[0] not in MARKERS:
            return None
        words = [norm(w).replace("i", "I") for w in re.findall(r"[^\s,;.]+", sa_class_forms)]
        words = [w.lstrip("-") for w in words]
        others = [w for w in words if w[:1] in MARKERS and w[0] != lemma[0]]
        if not others:
            return None
        nasal = any(w[0] in "мн" for w in others)
        return "", lemma[0], lemma[1:], nasal
    return None


def nasal_rest(rest, marker):
    """the lexical stem of a nasal verb has ᴴ after its first vowel: SA2012 writes н there (винщи), the м/н forms
    write nothing (мищи, м/ис/ай)"""
    if "ᴴ" in rest:
        return rest
    m = re.match(rf"^([^{VOWELS}]*[{VOWELS}])н(?=[^{VOWELS}])", rest)
    if m and marker in "вйб":
        return m.group(1) + "ᴴ" + rest[m.end():]
    m = re.match(rf"^([^{VOWELS}]*[{VOWELS}])", rest)
    if m and marker in "мн":
        return m.group(1) + "ᴴ" + rest[m.end():]
    return None


# ---------------------------------------------------------------------------
# forms of the dictionaries
# ---------------------------------------------------------------------------

def bare_stem(inf):
    """infinitive -> bare stem: -и after a consonant; -уй after a consonant = labialized stem (инкуй: инкв-)"""
    if re.search(rf"[{CONS}]уй$", inf):
        return inf[:-2] + "в"
    if inf.endswith("и") and len(inf) > 1:
        return inf[:-1]          # also a stem in a vowel: ба-и 'read' (баата, баила in the corpus)
    return None


def suffix_of(form, stem, rest_variants):
    """one form of a list -> the part after the stem: '-у' -> 'у'; full form 'вукIа' -> 'а' (any class marker)"""
    f = ocr(form).replace(" ", "")
    if not f:
        return ""
    if f.startswith("-"):
        return f[1:]
    for v in rest_variants:
        if f.startswith(v):
            return f[len(v):]
    if f[0] in MARKERS + "й":
        for v in rest_variants:
            if f[1:].startswith(v):
                return f[1 + len(v):]
    return f                     # a bare suffix written without '-' (е, а, о)


def aor_suffix(s, stem=""):
    if re.search(rf"[{CONS}]в$", stem) and s in ("ва", "во"):      # labialized stem: -ва = в + а (инкв-а)
        s = s[1:]
    s = s.replace("б", "о") if s in ("б",) else s
    if s == "в":
        s = "ив"
    return s if s in ("у", "а", "ив", "о") else None


def imp_suffix(s):
    s = re.sub(r"^й", "и", s)                 # OCR: и́ printed as й
    if s in ("а", "и", "уба", "уби", "ба", "ма", "уй"):
        return s
    return None


def aa_forms(definition):
    s = norm(definition)
    m = re.search(r"нпв\s*([^,;]+?)\s*,\s*псв\s*([^\s,;:)(/]+)", s)
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", "")


# ---------------------------------------------------------------------------

def main():
    d = pd.read_excel(ROOT / "data" / "botlikh_dicts.xlsx").fillna("")
    v = d[d["pos"] == "verb"].drop_duplicates("id_word")
    sa = pd.read_csv(VERBS / "sa_verb_forms.tsv", sep="\t", dtype=str).fillna("")
    sa["key"] = sa["headword"].map(lambda h: key(re.sub(r"(?<=[аеиоуэыюяй])[iI1-9]+$", "", norm(h)).replace("i", "I")))
    sa_by_key = {}
    for r in sa.itertuples():
        sa_by_key.setdefault(r.key, []).append(r)

    entries, skipped = [], []
    for r in v.itertuples():
        src = "AA2019" if str(r.reference).startswith("Alek") else "SA2012"
        gloss = gloss_of(r.meaning_ru, r.definition)
        defin = norm(r.definition)
        for raw in norm(r.lemma).split("//"):
            raw = raw.strip()
            if not raw:
                continue
            if re.search(r"[\s()?:]", raw):
                skipped.append((raw, src, "multiword or unclear spelling", gloss))
                continue
            k0 = key(raw)
            hits = sa_by_key.get(k0, []) if src == "SA2012" else []
            cls = split_class(raw, r.agreeing == "agreeing", "; ".join(h.class_forms for h in hits if h.class_forms))
            if cls is None and ("=" in raw or r.agreeing == "agreeing"):
                skipped.append((raw, src, "class marker position unclear", gloss))
                continue
            if cls and re.search(rf"-[{MARKERS}]", cls[2]):
                skipped.append((raw, src, "two class markers (compound verb)", gloss))
                continue
            if cls:
                pre, mk, rest, nasal = cls
                if nasal:
                    rest = nasal_rest(rest, mk)
                    if rest is None:
                        skipped.append((raw, src, "nasal stem: the nasal vowel is not found", gloss))
                        continue
                lemma = pre + ("м" if nasal else "б") + rest.replace("ᴴ", "")
                lex_pre, lex_rest = pre, rest
            else:
                nasal = False
                lemma = raw.replace("/", "").replace("\\", "")
                lex_pre, lex_rest = "", lemma
            # kind
            # -лъи as a suffix of its own: ваъа/лъи (SA2012), ваъа\\лъи (AA2019), or an unsegmented lemma with a vowel
            # before -лъи; малълъ/и, б/атIалъ/и are stems in -лъ- + -и
            if re.search(r"[/\\]лъи$", raw) or (not re.search(r"[/\\]", raw) and re.search(rf"[{VOWELS}]лъи$", lemma)):
                kind = "lhi"
            elif lemma.endswith("ай"):                      # -а-й: the causative infinitive (AV2024 3.6.7)
                kind = "causative"
            elif "многокр" in defin:
                kind = "iterative"
            else:
                kind = "simple"
            base = ""
            mb = re.search(r"понуд\.\s*от\s+([^\s;,.]+)", defin)
            if mb:
                base = mb.group(1)
            # forms of the dictionaries
            npv, psv = aa_forms(r.definition) if src == "AA2019" else ("", "")
            entries.append(dict(raw=raw, src=src, lemma=lemma, cls=("nasal" if nasal else "oral") if cls else "",
                                pre=lex_pre, rest=lex_rest, kind=kind, base=base, gloss=gloss,
                                sa_aor=[h.aor for h in hits], sa_imp=[h.imp for h in hits], sa_hab=[h.hab for h in hits],
                                aa_psv=psv, aa_npv=npv))

    # ---- stems, aorist, imperative of every entry
    for e in entries:
        inf = e["rest"]
        if e["kind"] == "causative":
            e["stem"] = inf[:-2]
        elif e["kind"] == "lhi":
            e["stem"] = ""
        else:
            e["stem"] = bare_stem(inf)
        stem = e["stem"] or ""
        variants = [x for x in {stem, stem.replace("ᴴ", ""), stem.replace("ᴴ", "н")} if x]
        aors, imps = set(), set()
        for f in e["sa_aor"]:
            for alt in f.split("//"):
                s = aor_suffix(suffix_of(alt, stem, variants), stem)
                if s:
                    aors.add(s)
        if e["aa_psv"]:
            if "малигь" in e["aa_psv"]:
                aors.add("малигьу")
            else:
                s = aor_suffix(suffix_of(e["aa_psv"], stem, variants), stem)
                if s:
                    aors.add(s)
        for f in e["sa_imp"]:
            for alt in f.split("//"):
                sfx = suffix_of(alt, stem, variants)
                if sfx.replace("-", "").endswith("мала"):
                    imps.add("=мала")
                else:
                    s = imp_suffix(sfx)
                    if s:
                        imps.add(s)
        e["aors"], e["imps"] = aors, imps

    # ---- merge the entries of one verb (SA2012 + AA2019, homonyms of the print)
    verbs = OrderedDict()
    for e in entries:
        k = (key(e["lemma"]), e["cls"], e["kind"])
        if k not in verbs:
            verbs[k] = dict(e, aors=set(e["aors"]), imps=set(e["imps"]), srcs={e["src"]}, raws=[e["raw"]],
                            glosses=[e["gloss"]] if e["gloss"] else [])
        else:
            w = verbs[k]
            w["aors"] |= e["aors"]; w["imps"] |= e["imps"]; w["srcs"].add(e["src"]); w["raws"].append(e["raw"])
            if e["gloss"] and e["gloss"] not in w["glosses"]:
                w["glosses"].append(e["gloss"])
            if "ᴴ" in e["rest"] and "ᴴ" not in w["rest"]:        # AA2019 spelling of the nasal vowel wins
                w["rest"], w["stem"], w["pre"] = e["rest"], e["stem"], e["pre"]
            if not w["base"]:
                w["base"] = e["base"]

    by_lemma = {}
    for (k, cls, kind), w in verbs.items():
        if kind != "causative":
            by_lemma.setdefault(k, []).append(w)

    def make_class(w, cls):
        """an entry without the mark of agreement gets the class of its causative / base (the other entry shows the marker)"""
        if w["lemma"][:1] not in "бм" or w["pre"]:
            return False
        rest = w["rest"][1:]
        if cls == "nasal":
            rest = nasal_rest(rest, w["lemma"][0])
            if rest is None:
                return False
        w["cls"], w["rest"] = cls, rest
        w["stem"] = (rest[:-2] if w["kind"] == "causative" else "" if w["kind"] == "lhi" else bare_stem(rest))
        return True

    # base verb of every causative: 'понуд. от X', otherwise the same stem + -и / -уй
    for (k, cls, kind), w in verbs.items():
        if kind != "causative" or not w["stem"]:
            continue
        cands = []
        if w["base"]:
            b = key(norm(w["base"]).replace("/", ""))
            cands += [b] + (["б" + b[1:], "м" + b[1:]] if b[:1] in "вйр" else [])
        st = key(w["lemma"][:-2])
        cands += [st + "и", (st[:-1] + "уй") if st.endswith("в") else st + "уй"]
        found = []
        for c in cands:
            found += [b for b in by_lemma.get(c, []) if b not in found and
                      (b["kind"] != "lhi" or w["stem"].endswith("лъ"))]
        same = [b for b in found if b["cls"] == w["cls"]]
        base = same[0] if same else (found[0] if found else None)
        if base is not None and base["cls"] != w["cls"]:
            ok = make_class(base, w["cls"]) if w["cls"] else make_class(w, base["cls"])
            if not ok:
                base = None
        w["base_w"] = base

    rows = []
    for (k, cls0, kind), w in verbs.items():
        cls = w["cls"]
        out = dict(lemma=w["lemma"], kind=kind, cls=cls, pre=w["pre"], stem=w["stem"] or "", inf=w["rest"], aor="", imp="",
                   caus_aor="", sources="+".join(sorted(w["srcs"])), orig=" ".join(dict.fromkeys(w["raws"])),
                   gloss=" | ".join(w["glosses"])[:80])
        if kind in ("simple", "iterative"):
            if not w["stem"]:
                skipped.append((out["orig"], out["sources"], "stem cannot be read from the infinitive", out["gloss"]))
                continue
            aors = sorted(a for a in w["aors"] if a in ("у", "а", "ив"))
            out["aor"] = "|".join(aors)
            out["imp"] = "|".join(sorted(i for i in w["imps"] if not i.startswith("=")))
        elif kind == "causative":
            if not w.get("base_w"):
                skipped.append((out["orig"], out["sources"], "causative: the base verb is not in the dictionaries", out["gloss"]))
                continue
            out["lemma"] = w["base_w"]["lemma"]
            out["caus_aor"] = "о" if "о" in w["aors"] else ""
        rows.append(out)

    # two entries may have become the same verb (one of them got its class above): keep one row per verb
    seen, uniq = set(), []
    for r in rows:
        k = (r["lemma"], r["kind"], r["cls"], r["stem"], r["inf"])
        if k in seen:
            prev = next(x for x in uniq if (x["lemma"], x["kind"], x["cls"], x["stem"], x["inf"]) == k)
            for f in ("aor", "imp", "caus_aor"):
                prev[f] = "|".join(sorted(set(filter(None, (prev[f] + "|" + r[f]).split("|")))))
            prev["sources"] = "+".join(sorted(set(prev["sources"].split("+")) | set(r["sources"].split("+"))))
            prev["orig"] += " " + r["orig"]
            continue
        seen.add(k)
        uniq.append(r)
    rows = uniq

    # a class form printed as an entry of its own (SA2012 вунчи, нучи; AA2019 вукIи ...) is the same verb as the
    # agreeing entry: the entry without a class is dropped, its translation goes to the agreeing verb
    cl_rest = {}
    for r in rows:
        if r["cls"] and not r["pre"]:
            cl_rest.setdefault((r["kind"], r["inf"].replace("ᴴ", "")), r)
            cl_rest.setdefault((r["kind"], r["inf"].replace("ᴴ", "н")), r)
    kept = []
    for r in rows:
        # only the forms of the other classes (в-, й-, р-, н-): an entry in б-/м- without the mark of agreement may be
        # a verb of its own (бигьи 'класть' and б=игьи)
        if not r["cls"] and r["inf"][:1] in "вйрн":
            twin = cl_rest.get((r["kind"], r["inf"][1:])) or cl_rest.get((r["kind"], re.sub(r"^и", "у", r["inf"][1:])))
            if twin is not None:
                for g in r["gloss"].split(" | "):
                    if g and g not in twin["gloss"]:
                        twin["gloss"] = (twin["gloss"] + " | " + g).strip(" |")[:80]
                for f in ("aor", "imp", "caus_aor"):
                    twin[f] = "|".join(sorted(set(filter(None, (twin[f] + "|" + r[f]).split("|")))))
                twin["orig"] += " " + r["orig"]
                skipped.append((r["orig"], r["sources"], "class form of an agreeing verb (merged with it)", r["gloss"]))
                continue
        kept.append(r)
    rows = kept

    cols = ["lemma", "kind", "cls", "pre", "stem", "inf", "aor", "imp", "caus_aor", "sources", "orig", "gloss"]
    with open(VERBS / "verbs_auto.tsv", "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
        wr.writeheader()
        wr.writerows(rows)
    with open(VERBS / "verbs_skipped.tsv", "w", encoding="utf-8", newline="") as f:
        f.write("lemma\tsource\treason\tgloss\n")
        for s in dict.fromkeys(skipped):
            f.write("\t".join(s) + "\n")

    # for the review: verbs that are in the table twice, with and without the class marker (the dictionaries differ)
    cl = {(r["lemma"], r["kind"]): r for r in rows if r["cls"]}
    with open(VERBS / "verbs_review.tsv", "w", encoding="utf-8", newline="") as f:
        f.write("lemma\tkind\tno_class: aorist\tno_class: imperative\tno_class: entries\tno_class: gloss\t"
                "class: aorist\tclass: imperative\tclass: entries\tclass: gloss\n")
        for r in rows:
            t = cl.get((r["lemma"], r["kind"]))
            if not r["cls"] and t is not None:
                f.write("\t".join([r["lemma"], r["kind"], r["aor"], r["imp"], r["orig"], r["gloss"],
                                   t["aor"], t["imp"], t["orig"], t["gloss"]]) + "\n")

    t = pd.DataFrame(rows)
    print(len(t), "rows;", len(dict.fromkeys(skipped)), "skipped")
    print(pd.crosstab(t["kind"], t["cls"]))
    for kd in ("simple", "iterative"):
        x = t[t["kind"] == kd]
        print(f"{kd}: {len(x)} | aorist known {(x['aor'] != '').sum()} | imperative known {(x['imp'] != '').sum()}")
    x = t[t["kind"] == "causative"]
    print(f"causative: {len(x)} | -о known {(x['caus_aor'] != '').sum()}")


if __name__ == "__main__":
    main()
