"""Run the words of the gold standard through the current transducer and carry over the old manual marks.

Usage (from the root of the repository, after `make`):
    python3 scripts/rerun_annotation.py evaluation/corpus/botlikh_corpus_annotation.xlsx bot_allclitics_analyzer.hfstol \
        evaluation/corpus/botlikh_corpus_annotation_v2.xlsx [file with the sheet 'words', if the first file has none]


For every form of the gold standard (words sheet, not excluded) the analyses of bot_allclitics_analyzer are written,
one row per analysis. An analysis that was in the old annotation keeps its old mark (correct = 0/1); a new analysis is
left empty and marked 'new'. An old analysis that is no longer produced is kept with the status 'removed'.
"""
import subprocess, sys
from collections import defaultdict
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

OLD, FST, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
# the sheet 'words' (the list of the units) is taken from the first annotation file if OLD has none
WORDS = sys.argv[4] if len(sys.argv) > 4 else OLD
old = pd.read_excel(OLD, sheet_name='annotation')
old = old[old['analysis'].notna() & (old['analysis'].astype(str) != '')]
# the analyses of the isolated clitics begin with '=': a workbook written before this fix stored them as formulas, so
# they are read as empty cells; their marks are taken from the first annotation (WORDS file), which has them as text
if WORDS != OLD:
    first = pd.read_excel(WORDS, sheet_name='annotation')
    have = set(zip(old['row'], old['analysis']))
    old = pd.concat([old, first[[(r, a) not in have and str(a).startswith('=') for r, a in zip(first['row'], first['analysis'])]]])
words = pd.read_excel(WORDS, sheet_name='words')
words['row'] = words.index + 2                     # the row of the sheet 'words', as in the old annotation
words = words[words['excluded'].isna() & words['form'].notna()]
K = ['form', 'segmentation', 'gloss', 'pos']
for k in K:
    words[k + '_k'] = words[k].fillna('').astype(str)
# the unit of the annotation: one form with one segmentation, gloss and part of speech (as in the old annotation)
words['unit'] = words.groupby([k + '_k' for k in K])['row'].transform('min')
units = words[words['row'] == words['unit']].set_index('unit')
freq = words['unit'].value_counts()
forms = list(dict.fromkeys(units['form']))

out = subprocess.run(['hfst-lookup', '-q', FST], input='\n'.join(forms) + '\n', capture_output=True, text=True, check=True).stdout
new = defaultdict(list)
for line in out.splitlines():
    p = line.split('\t')
    if len(p) >= 2 and not p[1].endswith('+?') and p[1] not in new[p[0]]:
        new[p[0]].append(p[1])

old_by = defaultdict(dict)
for r in old.itertuples():
    old_by[r.row][r.analysis] = r.correct
assert set(old_by) <= set(units.index), 'an old unit is not found in the words sheet'

rows = []
for u, w in units.iterrows():
    f = w['form']
    o = old_by.get(u, {})
    n = sorted(new.get(f, []))
    had1 = any(v == 1 for v in o.values())
    all_old_kept = set(o) <= set(n)
    added = [x for x in n if x not in o]
    if not o and not n:
        fstat = 'no analysis (before and now)'
    elif not o:
        fstat = 'new: no analysis before'
    elif not added and all_old_kept:
        fstat = 'unchanged'
    elif all_old_kept and had1:
        fstat = 'old analyses kept, correct one kept, new added'
    elif all_old_kept:
        fstat = 'old analyses kept (all 0), new added'
    else:
        fstat = 'old analyses lost'
    base = dict(pos=w['pos'], form=f, segmentation=w['segmentation'], gloss=w['gloss'],
                frequency=int(freq[u]), row=u, sentence=w['sentence'],
                translation_ru=w['translation_ru'], form_status=fstat)
    if not n and not o:
        rows.append(dict(base, analysis='', status='', old_correct='', correct=''))
    for a in n:
        if a in o:
            rows.append(dict(base, analysis=a, status='old', old_correct=o[a], correct=o[a]))
        else:
            rows.append(dict(base, analysis=a, status='new', old_correct='', correct=''))
    for a in o:
        if a not in n:
            rows.append(dict(base, analysis=a, status='removed', old_correct=o[a], correct=''))

df = pd.DataFrame(rows)
df.insert(0, 'id', range(1, len(df) + 1))
df['to_check'] = ((df['status'] == 'new') | (df['pos'] == 'v') & (df['analysis'] != '')).map({True: 'yes', False: ''})
cols = ['id', 'pos', 'form', 'segmentation', 'gloss', 'analysis', 'status', 'old_correct', 'correct', 'to_check',
        'form_status', 'frequency', 'row', 'sentence', 'translation_ru']
df = df[cols]
print(len(df), 'rows,', df['row'].nunique(), 'units')
print(df.drop_duplicates('row')['form_status'].value_counts().to_string())
print(df['status'].value_counts().to_string())

# ---- the workbook

df = df.fillna('')
df = df.sort_values(['row', 'status', 'analysis'], key=lambda c: c.map({'old': 0, 'new': 1, 'removed': 2, '': 3}) if c.name == 'status' else c)
df['id'] = range(1, len(df) + 1)

NEW = PatternFill('solid', fgColor='FFF2CC')
VERB = PatternFill('solid', fgColor='DDEBF7')
HEAD = PatternFill('solid', fgColor='E7E6E6')
widths = {'id': 6, 'pos': 8, 'form': 16, 'segmentation': 18, 'gloss': 26, 'analysis': 44, 'status': 9, 'old_correct': 11,
          'correct': 9, 'to_check': 9, 'form_status': 34, 'frequency': 10, 'row': 7, 'sentence': 60, 'translation_ru': 60}

wb = Workbook()
ws = wb.active
ws.title = 'summary'
units = df.drop_duplicates('row')
v = df[df['pos'] == 'v']
vu = v.drop_duplicates('row')
lines = [
    ('Повторный прогон слов gold standard через bot_allclitics_analyzer (с модулем глаголов)', ''),
    ('', ''),
    ('Единица оценки', 'как в старой аннотации: форма с одной сегментацией, глоссой и частью речи (row = строка листа words)'),
    ('status = old', 'разбор был в старой аннотации; оценка перенесена без изменений (correct = old_correct)'),
    ('status = new', 'новый разбор; correct пуст, его нужно оценить'),
    ('status = removed', 'старый разбор больше не порождается (таких строк нет)'),
    ('to_check = yes', 'новый разбор или любой разбор глагольной формы (pos = v)'),
    ('', ''),
    ('form_status', 'единиц'),
] + [(k, int(n)) for k, n in units['form_status'].value_counts().items()] + [
    ('', ''),
    ('строк всего', len(df)),
    ('из них new (оценить)', int((df['status'] == 'new').sum())),
    ('из них old (оценка перенесена)', int((df['status'] == 'old').sum())),
    ('', ''),
    ('глагольных единиц (pos = v)', len(vu)),
    ('из них есть разбор <V>', int(vu['row'].isin(v[v['analysis'].str.contains('<V>')]['row']).sum())),
    ('строк у глагольных единиц', len(v)),
]
for r in lines:
    ws.append(list(r))
ws['A1'].font = Font(bold=True)
ws.column_dimensions['A'].width = 46
ws.column_dimensions['B'].width = 100


def sheet(name, d):
    s = wb.create_sheet(name)
    cols = list(d.columns)
    s.append(cols)
    for c in s[1]:
        c.font = Font(bold=True); c.fill = HEAD
    for rec in d.itertuples(index=False):
        s.append([x if x != '' else None for x in rec])
        for c in s[s.max_row]:
            if isinstance(c.value, str) and c.value.startswith('='):
                c.data_type = 's'          # an analysis like =<quot> is text, not a formula
    ci = {c: i + 1 for i, c in enumerate(cols)}
    for i, rec in enumerate(d.itertuples(index=False), start=2):
        fill = NEW if rec.status == 'new' else VERB if rec.pos == 'v' else None
        if fill:
            for j in range(1, len(cols) + 1):
                s.cell(i, j).fill = fill
        for c in ('sentence', 'translation_ru'):
            s.cell(i, ci[c]).alignment = Alignment(wrap_text=False)
    for c, w in widths.items():
        s.column_dimensions[get_column_letter(ci[c])].width = w
    dv = DataValidation(type='list', formula1='"0,1"', allow_blank=True)
    s.add_data_validation(dv)
    dv.add(f'{get_column_letter(ci["correct"])}2:{get_column_letter(ci["correct"])}{len(d) + 1}')
    s.freeze_panes = 'D2'
    s.auto_filter.ref = s.dimensions


sheet('verbs', v)
sheet('annotation', df)
wb.move_sheet('verbs', offset=-1)
wb.save(OUT)
print('saved', OUT)
