"""Generate the lexicon of the verbs: verbs/verbs_lexicon.lexd.

Usage (from the root of the repository):  python3 scripts/build_verbs.py [--no-gloss]

Input : verbs/verbs_auto.tsv     (scripts/parse_verbs.py)
        verbs/verbs_manual.tsv   (optional) action drop: a verb is not compiled (lemma, kind);
                                 action form: an ending the dictionaries do not give but another source attests
                                 (lemma, kind, cls, form_type = aor | imp | caus_aor, ending, note = the source)
Output: verbs/verbs_lexicon.lexd
The patterns (verbs/verbs_formation.lexd) and the rules (verbs/verbs.twol) are separate files that are written by hand;
the Makefile joins the patterns with this lexicon.

Every lexicon has two versions: without a class marker (VStem ...) and with one (VStemCl ...). In a verb with a class
marker the place of the marker is written {CM} ({CMn} for a nasal stem: м-, н- instead of б-, р-); the class tag before
the lemma (<m>, <f>, <n>, <inan.pl>, <an.pl>) chooses the letter through the twol rules.
  VStem    bare stem: habitual, progressive, conditional, prohibitive, past participle, temporal and similative converbs
  VInf     infinitive (= infinitive stem): infinitive, future, masdar, present and future participles, negative forms
  VAor     aorist / general converb, one line per allomorph given by the dictionaries (-у, -а, -ив)
  VImp     imperative, as given by SA2012 (-а, -и, -уба ...)
  VLhi     verbs in -лъи (infinitive only, the finite forms are analytic)
  VCaus    causative stem (stem + -а): causative infinitive, future, participles, negation, the auxiliary =мал-
  VCausAor synthetic causative aorist in -о (only where a dictionary gives it)
The aorists and imperatives that the dictionaries do not give are written as a commented block at the end of
LEXICON VAor(Cl) / VImp(Cl): one commented line per possible ending; a line is uncommented when a speaker confirms the form.
"""
import argparse
import csv
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERBS = ROOT / "verbs"
GROUPS = ["VStem", "VInf", "VAor", "VImp", "VLhi", "VCaus", "VCausAor"]


def read_tsv(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def lexd_safe(s):
    for ch in ":[]<>()|?+*%\\#= \t":
        if ch in s.replace("{CM}", "").replace("{CMn}", ""):
            raise AssertionError(f"special character {ch!r} in {s!r}")
    return s


def lower_of(r, form):
    """lower side: the part before the class marker + marker + the form of the stem"""
    if not r["cls"]:
        return form
    return r["pre"] + ("{CMn}" if r["cls"] == "nasal" else "{CM}") + form


CONS = "бвгджзклмнпрстфхцчшщъьI"


def join(stem, suffix):
    """stem + ending; a labialized stem loses its -в before -у: бекъв- + -у = бекъу (SA2012 'бекъу белье высохло')"""
    if suffix.startswith("у") and len(stem) > 1 and stem.endswith("в") and stem[-2] in CONS:
        return stem[:-1] + suffix
    return stem + suffix


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gloss", action="store_true")
    a = ap.parse_args()

    rows = read_tsv(VERBS / "verbs_auto.tsv")
    manual = VERBS / "verbs_manual.tsv"
    extra = {}                                   # (lemma, kind, cls, form_type) -> [(ending, source)]
    if manual.exists():
        for m in read_tsv(manual):
            if m["action"] == "drop":
                rows = [r for r in rows if not (r["lemma"] == m["lemma"] and (not m.get("kind") or r["kind"] == m["kind"]))]
            elif m["action"] == "add":
                rows.append({k: m.get(k, "") for k in rows[0]})
            elif m["action"] == "form":
                k = (m["lemma"], m["kind"], m["cls"], m["form_type"])
                if not any((r["lemma"], r["kind"], r["cls"]) == k[:3] for r in rows):
                    raise SystemExit(f"verbs_manual.tsv: no verb {k[:3]}")
                extra.setdefault(k, []).append((m["ending"], m["note"]))

    lex = OrderedDict((g + sfx, OrderedDict()) for g in GROUPS for sfx in ("", "Cl"))
    todo_aor, todo_imp = OrderedDict(), OrderedDict()

    def add(group, r, form, comment):
        name = group + ("Cl" if r["cls"] else "")
        key = (lexd_safe(r["lemma"]), lexd_safe(lower_of(r, form)))
        lex[name].setdefault(key, [])
        if comment and comment not in lex[name][key]:
            lex[name][key].append(comment)

    for r in rows:
        g = "" if a.no_gloss else r["gloss"]
        if r["kind"] in ("simple", "iterative"):
            st = r["stem"]
            add("VStem", r, st, g)
            add("VInf", r, r["inf"], g)
            ex_aor = extra.get((r["lemma"], r["kind"], r["cls"], "aor"), [])
            ex_imp = extra.get((r["lemma"], r["kind"], r["cls"], "imp"), [])
            if r["aor"]:
                for x in r["aor"].split("|"):
                    add("VAor", r, join(st, x), f"-{x} ({r['sources']})")
            for x, src in ex_aor:
                add("VAor", r, join(st, x), f"-{x} ({src})")
            if not r["aor"] and not ex_aor:
                todo_aor[(r["lemma"], r["cls"], lower_of(r, st))] = g
            if r["imp"]:
                for x in r["imp"].split("|"):
                    add("VImp", r, join(st, x), f"-{x} (SA2012)")
            for x, src in ex_imp:
                add("VImp", r, join(st, x), f"-{x} ({src})")
            if not r["imp"] and not ex_imp:
                todo_imp[(r["lemma"], r["cls"], lower_of(r, st))] = g
        elif r["kind"] == "lhi":
            add("VLhi", r, r["inf"], g)
        elif r["kind"] == "causative":
            caus = r["inf"][:-1]                       # -ай without -й: the causative stem (stem + -а)
            add("VCaus", r, caus, f"{r['orig']}: {g}" if g else r["orig"])
            if r["caus_aor"]:
                add("VCausAor", r, r["stem"] + "о", f"-о ({r['sources']})")
            for x, src in extra.get((r["lemma"], r["kind"], r["cls"], "caus_aor"), []):
                add("VCausAor", r, r["stem"] + x, f"-{x} ({src})")

    width = 2 + max(len(l) + len(s) for d in lex.values() for (l, s) in d)
    todo = {"VAor": (todo_aor, ["у", "а", "ив"], "AORIST UNKNOWN: the dictionaries do not give the aorist (-у, -а or -ив)."),
            "VImp": (todo_imp, ["а", "и"], "IMPERATIVE UNKNOWN: SA2012 does not give the imperative (-а transitive, -и intransitive).")}
    out = ["# Generated by scripts/build_verbs.py from verbs/verbs_auto.tsv: do not edit by hand (see verbs/verbs_manual.tsv).", ""]
    for name, d in lex.items():
        out.append(f"LEXICON {name}")
        out.append("")
        for (lemma, stem), cm in d.items():
            line = f"{lemma}:{stem}"
            out.append((line.ljust(width) + "# " + " | ".join(cm)).rstrip() if cm else line)
        base = name[:-2] if name.endswith("Cl") else name
        if base in todo:
            items, endings, title = todo[base]
            mine = [(k, g) for k, g in items.items() if bool(k[1]) == name.endswith("Cl")]
            if mine:
                out += ["", "#" * 100, "# " + title,
                        "# One commented line per possible ending: when a speaker confirms the form, remove the '#'",
                        "# of the right line (and only of it).", "#" * 100]
                for (lemma, cls, stem), g in mine:
                    for e in endings:
                        out.append((f"# {lemma}:{join(stem, e)}".ljust(width + 2) + f"# -{e}? {g}").rstrip())
        out.append("")

    (VERBS / "verbs_lexicon.lexd").write_text("\n".join(out) + "\n", encoding="utf-8")
    for name, d in lex.items():
        print(f"{name:12s} {len(d)}")
    print("aorist unknown:", len(todo_aor), "| imperative unknown:", len(todo_imp))


if __name__ == "__main__":
    main()
