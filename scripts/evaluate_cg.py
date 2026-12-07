"""Evaluate the CG3 grammar on the glossed corpus.

Runs bot_allclitics_analyzer over the corpus sentences, then the CG3 grammar
(all sections, and section 1 only), and compares the analyses with the manual
marks in the annotation table (sheet "annotation": row, analysis, correct).

Metrics are the same as in notebooks/botlikh_eval_3_annotation_metrics.ipynb:
TP = correct analyses, FP = wrong analyses, FN = one per word without a
correct analysis, TN = 0. Counted per token (every occurrence) and per entry
(form + segmentation + gloss + pos; after CG3 an entry keeps the union of the
analyses left in its occurrences).

Also reports, for every rule, how many wrong and correct analyses it removed
(from vislcg3 --trace).

    python3 scripts/evaluate_cg.py \
        --words evaluation/corpus/botlikh_corpus_annotation.xlsx \
        --marks evaluation/corpus/botlikh_corpus_annotation_v4.xlsx \
        --out evaluation/cg3_metrics.tsv
"""
import argparse
import collections
import re
import sys

import pandas as pd

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cg_disambiguate import lookup, to_cg, run_cg, from_cg  # noqa: E402

NOM = {'noun', 'name', 'toponym', 'adj', 'num', 'pron', 'dem'}
INV = {'adv', 'particle', 'postp', 'conj', 'intj', 'onom', 'CLITIC'}


def group(p):
    return 'nominal' if p in NOM else 'verbal' if p == 'v' else 'invariable' if p in INV else 'unknown'


def load(words_xlsx, marks_xlsx):
    w = pd.read_excel(words_xlsx, sheet_name='words')
    w['row'] = w.index + 2
    keep = w.excluded.isna() & w.form.notna()
    K = ['form', 'segmentation', 'gloss', 'pos']
    for k in K:
        w[k + '_k'] = w[k].fillna('').astype(str)
    w.loc[keep, 'unit'] = w[keep].groupby([k + '_k' for k in K])['row'].transform('min')
    a1 = pd.read_excel(words_xlsx, sheet_name='annotation')
    a4 = pd.read_excel(marks_xlsx, sheet_name='annotation')
    a4 = a4[a4.analysis.notna() & (a4.status != 'removed')]
    labels = {(int(r), a): int(c) for r, a, c in zip(a4.row, a4.analysis, a4.correct)}
    pos = dict(zip(a1.row, a1.pos))
    pos.update({r: p for r, p in zip(a4.row, a4.pos) if isinstance(p, str)})
    sentences = []
    for _, g in w.groupby(['document', 'sentence_nr'], sort=False):
        g = g.sort_values('word_nr')
        toks = []
        for r in g.itertuples():
            word = str(r.word)
            m = re.search(r'[.!?…]+\s*$', word)
            unit = int(r.unit) if r.unit == r.unit else None
            p = pos.get(unit) if unit else None
            if unit and not isinstance(p, str):
                p = r.pos if isinstance(r.pos, str) else 'unknown'
            toks.append(dict(form=str(r.form) if unit else word, unit=unit, pos=p,
                             punct=m.group(0).strip() if m else ''))
        q = any('?' in str(x) for x in g.word) or '?' in str(g.sentence.iloc[0])
        sentences.append(dict(question=q, tokens=toks))
    return sentences, labels


def conf(rows, count):
    tp = fp = fn = words = rec = cw = n_an = 0
    for r in rows:
        wt = r['weight'] if count == 'token' else 1
        words += wt
        tp += wt * r['correct']
        fp += wt * r['wrong']
        if r['correct'] == 0:
            fn += wt
        else:
            cw += wt
        if r['analyses']:
            rec += wt
            n_an += wt * r['analyses']
    div = lambda a, b: a / b if b else float('nan')  # noqa: E731
    return dict(words=words, recognised=rec, correct_words=cw, TP=tp, FP=fp, FN=fn,
                precision=div(tp, tp + fp), recall=div(tp, tp + fn), F1=div(2 * tp, 2 * tp + fp + fn),
                accuracy=div(tp, tp + fp + fn), mean_analyses=div(n_an, rec))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--words', default='evaluation/corpus/botlikh_corpus_annotation.xlsx')
    ap.add_argument('--marks', default='evaluation/corpus/botlikh_corpus_annotation_v4.xlsx')
    ap.add_argument('--fst', default='bot_allclitics_analyzer.hfstol')
    ap.add_argument('--grammar', default='cg3/botlikh.cg3')
    ap.add_argument('--out', default='evaluation/cg3_metrics.tsv')
    ap.add_argument('--rules-out', default='evaluation/cg3_rules.tsv')
    args = ap.parse_args()

    sentences, labels = load(args.words, args.marks)
    toks = [t for s in sentences for t in s['tokens']]
    an = lookup(args.fst, [t['form'] for t in toks if t['unit']])
    for t in toks:
        t['analyses'] = an.get(t['form'], []) if t['unit'] else []
    cg_in = to_cg(sentences)

    variants = {'without CG3': [t['analyses'] for t in toks]}
    for name, sec in (('CG3, section 1', 1), ('CG3, all rules', None)):
        kept, removed = from_cg(run_cg(cg_in, args.grammar, sec, trace=True), sentences)
        variants[name] = kept
        if sec is None:
            per_rule = collections.defaultdict(lambda: [0, 0, []])
            for t, rem in zip(toks, removed):
                if not t['unit']:
                    continue
                for a, rule in rem:
                    c = labels.get((t['unit'], a))
                    rule = rule.split(':')[-1]
                    if c == 1:
                        per_rule[rule][1] += 1
                        per_rule[rule][2].append(f'{t["form"]}: {a}')
                    elif c == 0:
                        per_rule[rule][0] += 1

    unlabelled = 0
    out = []
    for name, kept in variants.items():
        tok_rows, ent = [], {}
        for t, k in zip(toks, kept):
            if not t['unit']:
                continue
            labs = [labels.get((t['unit'], a)) for a in k]
            unlabelled += sum(x is None for x in labs)
            labs = [x for x in labs if x is not None]
            tok_rows.append(dict(pos=t['pos'], weight=1, analyses=len(k), correct=sum(labs), wrong=len(labs) - sum(labs)))
            e = ent.setdefault(t['unit'], dict(pos=t['pos'], an=set()))
            e['an'] |= set(k)
        ent_rows = []
        for u, e in ent.items():
            labs = [labels[(u, a)] for a in e['an'] if (u, a) in labels]
            ent_rows.append(dict(pos=e['pos'], weight=1, analyses=len(e['an']), correct=sum(labs), wrong=len(labs) - sum(labs)))
        for count, rows in (('token', tok_rows), ('entry', ent_rows)):
            groups = [('all words', rows)] + [(g, [r for r in rows if group(r['pos']) == g])
                                              for g in ('nominal', 'verbal', 'invariable')]
            poss = collections.Counter(r['pos'] for r in rows)
            groups += [('pos:' + p, [r for r in rows if r['pos'] == p]) for p, _ in poss.most_common()]
            for g, rs in groups:
                out.append(dict(variant=name, count=count, group=g, **conf(rs, count)))
    if unlabelled:
        print(f'warning: {unlabelled} analyses without a manual mark', file=sys.stderr)
    M = pd.DataFrame(out)
    M.to_csv(args.out, sep='\t', index=False)
    R = pd.DataFrame([dict(rule=k, wrong_removed=v[0], correct_removed=v[1], examples='; '.join(v[2][:5]))
                      for k, v in sorted(per_rule.items())])
    R.to_csv(args.rules_out, sep='\t', index=False)
    pd.set_option('display.width', 250)
    print(M[(M['count'] == 'token') & M.group.isin(['all words', 'nominal', 'verbal', 'invariable'])].round(3).to_string())
    print(R.to_string())


if __name__ == '__main__':
    main()
