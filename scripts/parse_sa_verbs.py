"""Verb entries of the printed SA2012 (OCR text, column reading order): headword and the list of its forms.

SA2012 (p. 518 of the introduction): every verb headword is followed in brackets by the forms
'общего, прошедшего и будущего времени, повелительного наклонения и деепричастия прошедшего времени',
e.g. гьагъи (-е, -а, -икӀаб, -и, -а). Class forms may precede them, separated by ';'.
"""
import re, sys, csv, unicodedata

SRC, OUT = sys.argv[1], sys.argv[2]
text = open(SRC, encoding='utf-8').read()

UP = 'А-ЯЁӀI1'
head_re = re.compile(r'^\s*([%s][%s/\-:]*[%s][0-9]*)(?=[\s(,]|$)' % (UP, UP + 'ӀI1', UP + 'ӀI1'), re.M)


def ocr(s):
    """OCR artefacts: palochka as 1, I or Ӏ; stressed vowels printed with an accent (й for и́, ё for е́)"""
    s = s.replace('1', 'I').replace('Ӏ', 'I').replace('ӏ', 'I').replace('Г', 'Г')
    s = unicodedata.normalize('NFC', s)
    return s


def stressed_i(s):
    """й after a consonant or a slash is a stressed и (и́) in this OCR, not the consonant й"""
    return re.sub(r'(?<=[бвгджзклмнпрстфхцчшщъьIi/\-])й', 'и', s)


entries = []
starts = [m for m in head_re.finditer(text) if sum(ch.isupper() for ch in m.group(1)) >= 2]
for i, m in enumerate(starts):
    end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
    entries.append((m.group(1), text[m.end():end]))

rows = []
for head, body in entries:
    b = body.lstrip()
    b = re.sub(r'^(?:[IVХШПИ]{1,3}\s+)', '', b)          # class numeral of the headword (III, OCR Ш, И, П)
    if not b.startswith('('):
        continue
    depth, j = 0, 0
    for j, ch in enumerate(b):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                break
    inside = b[1:j].replace('\n', ' ')
    inside = re.sub(r'(\w)-\s+(\w)', r'\1\2', inside)          # hyphenation at the end of a line
    last = inside.split(';')[-1]
    items = [x.strip() for x in last.split(',')]
    if len(items) != 5:
        continue
    hab = ocr(items[0]).lower().replace(' ', '')
    if not re.match(r'^-?[еёé]$|^-?\w*мале$|^\w*[еёé]$', hab):
        continue
    h = stressed_i(ocr(head).lower())
    forms = [stressed_i(ocr(x).lower()).replace('ё', 'е').replace(' ', '') for x in items]
    rows.append({'head_ocr': head, 'headword': h, 'stem': h.split('/')[0] if '/' in h else '',
                 'hab': forms[0], 'aor': forms[1], 'fut': forms[2], 'imp': forms[3], 'cvb': forms[4],
                 'class_forms': inside.split(';')[0].strip() if ';' in inside else '',
                 'rest': body[j + 1:j + 90].replace('\n', ' ').strip()})

with open(OUT, 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
    w.writeheader(); w.writerows(rows)
print(len(entries), 'entries;', len(rows), 'verb entries with five forms')
