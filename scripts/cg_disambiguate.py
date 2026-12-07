"""Run the CG3 disambiguation grammar over the output of a Botlikh analyzer.

The script converts hfst-lookup analyses into the VISL CG3 stream format,
runs vislcg3 and converts the result back. Each analysis keeps its original
string: the CG3 reading carries an index tag (IDX:n) that points back to it.

How an analysis becomes a CG3 reading:

    <inan.pl>>бацIи<V>><aor>=<cop>
    "бацIи" pfx:inan.pl V aor =cop CLIT IDX:0

* class tags before the lemma get the prefix ``pfx:``;
* tags after the first ``=`` (clitics and the tags that belong to them,
  e.g. ``=<aux>><hab>``) get the prefix ``=``;
* readings with a clitic also get the tag CLIT;
* an isolated clitic (an analysis that starts with ``=``) gets the lemma "=".

Punctuation that ends a word (. ! ? …) becomes a cohort of its own with the
tags PUNCT and SENT (and QMARK for ?). Every sentence ends with the
delimiter cohort "<¶>", tagged SENT, and QMARK as well when the sentence is
a question.

Usage as a command-line tool (plain text in, one token per line out):

    python3 scripts/cg_disambiguate.py --fst bot_allclitics_analyzer.hfstol \
        --grammar cg3/botlikh.cg3 < text.txt

Output: ``token<TAB>analysis`` per remaining analysis, ``token<TAB>+?`` for
unknown words, an empty line after each sentence.
"""
import argparse
import re
import subprocess
import sys

TAG = re.compile(r'<([^<>]+)>')
SENT_PUNCT = re.compile(r'[.!?…]+$')
SPLIT_SENT = re.compile(r'(?<=[.!?…])\s+')
SPLIT_TOK = re.compile(r'[\s,;:«»"“”„()\[\]{}<>/\\–—]+')
HAS_LETTER = re.compile(r'[^\W\d_]')


def lookup(fst, forms):
    """Return {form: [analysis, ...]} for the given word forms."""
    forms = [f for f in dict.fromkeys(forms) if f and not any(c.isspace() for c in f)]
    out = subprocess.run(['hfst-lookup', '-q', fst], input='\n'.join(forms) + '\n',
                         capture_output=True, text=True, check=True).stdout
    res = {f: [] for f in forms}
    for line in out.splitlines():
        p = line.split('\t')
        if len(p) >= 2 and p[0] in res and not p[1].endswith('+?') and p[1] not in res[p[0]]:
            res[p[0]].append(p[1])
    return res


def reading_tags(analysis):
    """Split an analysis into (lemma, [tags])."""
    if analysis.startswith('='):
        host, clitic = '', analysis[1:]
        lemma = '='
        prefix = []
    else:
        host, _, clitic = analysis.partition('=')
        m = re.match(r'((?:<[^<>]+>>)*)(.*)', host)
        prefix = TAG.findall(m.group(1))
        rest = m.group(2)
        lemma = rest.split('<', 1)[0]
        host = rest[len(lemma):]
    tags = ['pfx:' + t for t in prefix] + TAG.findall(host)
    if clitic or analysis.startswith('='):
        tags += ['=' + t for t in TAG.findall(clitic)] + ['CLIT']
    return lemma, tags


def q(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def to_cg(sentences):
    """sentences: list of dicts {question: bool, tokens: [ {form, analyses, punct} ]}.

    punct is the sentence-final punctuation attached to the word ('' if none).
    """
    lines = []
    for s in sentences:
        for t in s['tokens']:
            lines.append(f'"<{q(t["form"])}>"')
            if t['analyses']:
                for i, a in enumerate(t['analyses']):
                    lemma, tags = reading_tags(a)
                    lines.append(f'\t"{q(lemma)}" ' + ' '.join(tags + [f'IDX:{i}']))
            else:
                lines.append(f'\t"{q(t["form"])}" ?')
            if t.get('punct'):
                p = t['punct']
                extra = ' QMARK' if '?' in p else ''
                lines.append(f'"<{q(p)}>"')
                lines.append(f'\t"{q(p)}" PUNCT SENT{extra}')
        lines.append('"<¶>"')
        lines.append('\t"¶" SENT' + (' QMARK' if s['question'] else ''))
    return '\n'.join(lines) + '\n'


def run_cg(cg_text, grammar, sections=None, trace=False):
    cmd = ['vislcg3', '-g', grammar]
    if sections:
        cmd += ['--sections', str(sections)]
    if trace:
        cmd += ['--trace']
    return subprocess.run(cmd, input=cg_text, capture_output=True, text=True, check=True).stdout


def from_cg(cg_out, sentences):
    """Return, for every token, the list of analyses that CG3 kept and,
    with --trace output, the list of (analysis, rule line) that it removed."""
    kept, removed = [], []
    cur_k = cur_r = None
    for line in cg_out.splitlines():
        if line.startswith('"<'):
            form = line[2:-2]
            if form in ('¶',):
                cur_k = None
                continue
            cur_k, cur_r = [], []
            kept.append(cur_k)
            removed.append(cur_r)
        elif line.startswith(';') or line.startswith('\t;'):
            m = re.search(r'IDX:(\d+)', line)
            r = re.search(r'(REMOVE|SELECT):\S+', line)
            if m and cur_r is not None:
                cur_r.append((int(m.group(1)), r.group(0) if r else ''))
        elif line.startswith('\t'):
            m = re.search(r'IDX:(\d+)', line)
            if m and cur_k is not None:
                cur_k.append(int(m.group(1)))
    # drop punctuation cohorts: they have no IDX readings and are not tokens
    toks = [t for s in sentences for t in s['tokens']]
    res_k, res_r = [], []
    it = iter(zip(kept, removed))
    for t in toks:
        k, r = next(it)
        res_k.append([t['analyses'][i] for i in k])
        res_r.append([(t['analyses'][i], rule) for i, rule in r])
        if t.get('punct'):
            next(it)
    return res_k, res_r


def tokenize(text):
    sentences = []
    for line in text.splitlines():
        for chunk in SPLIT_SENT.split(line.strip()):
            if not chunk:
                continue
            toks = []
            for x in SPLIT_TOK.split(chunk):
                m = SENT_PUNCT.search(x)
                punct = m.group(0) if m else ''
                x = SENT_PUNCT.sub('', x).strip('-')
                if x and HAS_LETTER.search(x):
                    toks.append(dict(form=x[:1].lower() + x[1:], punct=punct))
                elif punct and toks:
                    toks[-1]['punct'] = punct
            if toks:
                sentences.append(dict(question='?' in chunk, tokens=toks))
    return sentences


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--fst', default='bot_allclitics_analyzer.hfstol')
    ap.add_argument('--grammar', default='cg3/botlikh.cg3')
    ap.add_argument('--sections', type=int, default=None,
                    help='run only the first N sections (1 = without the cautious rules)')
    args = ap.parse_args()
    sentences = tokenize(sys.stdin.read())
    an = lookup(args.fst, [t['form'] for s in sentences for t in s['tokens']])
    for s in sentences:
        for t in s['tokens']:
            t['analyses'] = an.get(t['form'], [])
    kept, _ = from_cg(run_cg(to_cg(sentences), args.grammar, args.sections), sentences)
    i = 0
    for s in sentences:
        for t in s['tokens']:
            for a in kept[i] or ['+?']:
                print(f'{t["form"]}\t{a}')
            i += 1
        print()


if __name__ == '__main__':
    main()
