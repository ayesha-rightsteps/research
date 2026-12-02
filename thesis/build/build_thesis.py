"""
build_thesis.py -- builds thesis/output/Thesis_v4.docx from the content files.

Run:  sandbox/venv/bin/python3 thesis/build/build_thesis.py

Content markup (files in thesis/build/content/):
  # Title {#ch:key}                chapter (numbered) ;  #A Title {#app:key}  appendix (lettered)
  ## Title {#sec:key}              section N.M        ;  ### Title            subsection N.M.K
  blank line                       new paragraph
  - item / 1. item                 bullet / numbered list
  $$ latex $$ {#eq:key}            numbered display equation (native Word equation)
  ![caption](file.png){#fig:key w=5.6}    figure from thesis/output/figures_v1/
  Algorithm: caption {#alg:key}           followed by pseudo-code lines (two leading spaces = one indent level)
  Table: caption {#tab:key w=2,1,1}       followed by | a | b | rows (first row = header), optional
  Note: text                               note under the previous table
  inline: $latex$  [@key] or [@a; @b]  @fig:key @tab:key @eq:key @sec:key @ch:key @app:key
          *italic*  **bold**  [[placeholder]] (yellow highlight: something Ayesha must fill in)

Thesis style checks at the end: no long dashes, every citation and cross reference resolves.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from docx_builder import ThesisDoc
from content.references import REFS
from content.meta import META, ABBREVIATIONS

FIG_DIR = os.path.abspath(os.path.join(HERE, '..', 'output', 'figures_v1'))   # each figure set has its own folder
OUT = os.path.abspath(os.path.join(HERE, '..', 'output', 'Thesis_v4.docx'))
CONTENT = os.path.join(HERE, 'content')
CHAPTERS = ['ch1_introduction.md', 'ch2_literature.md', 'ch3_methods.md', 'ch4_results.md', 'ch5_conclusion.md']
APPENDICES = ['appendix.md', 'appendix_results.md', 'appendix_glossary.md']

LABEL = re.compile(r'\s*\{#([a-z]+:[\w-]+)([^}]*)\}\s*$')
INLINE = re.compile(r'(\$[^$]+\$|\[@[^\]]+\]|@(?:fig|tab|eq|sec|ch|app|alg):[\w-]+|\*\*[^*]+\*\*|\*[^*]+\*|\[\[[^\]]+\]\])')


# ------------------------------------------------------------------------------------------------ parsing
def read_blocks(path):
    text = open(path, encoding='utf-8').read()
    blocks, cur = [], []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('<!--'):
            while '-->' not in lines[i]:
                i += 1
            i += 1
            continue
        if not ln.strip():
            if cur:
                blocks.append(cur); cur = []
        else:
            cur.append(ln)
        i += 1
    if cur:
        blocks.append(cur)
    return blocks


def split_label(s):
    mt = LABEL.search(s)
    if not mt:
        return s.strip(), None, ''
    return s[:mt.start()].strip(), mt.group(1), mt.group(2).strip()


class Numbering:
    def __init__(self):
        self.labels, self.cites = {}, []

    def scan(self, files):
        chap = 0
        app = 0
        for f, is_app in files:
            for b in read_blocks(os.path.join(CONTENT, f)):
                first = b[0]
                if first.startswith('#A '):
                    app += 1; key = chr(ord('A') + app - 1); sec = 0; fig = tab = eq = alg = 0; prefix = key
                    _, lab, _ = split_label(first[3:]); lab and self.labels.__setitem__(lab, 'Appendix ' + key)
                elif first.startswith('# '):
                    chap += 1; sec = 0; fig = tab = eq = alg = 0; prefix = str(chap)
                    _, lab, _ = split_label(first[2:]); lab and self.labels.__setitem__(lab, 'Chapter %d' % chap)
                elif first.startswith('## '):
                    sec += 1; sub = 0
                    _, lab, _ = split_label(first[3:]); lab and self.labels.__setitem__(lab, 'Section %s.%d' % (prefix, sec))
                elif first.startswith('### '):
                    sub += 1
                    _, lab, _ = split_label(first[4:]); lab and self.labels.__setitem__(lab, 'Section %s.%d.%d' % (prefix, sec, sub))
                elif first.startswith('$$'):
                    eq += 1
                    _, lab, _ = split_label(first.rstrip())
                    lab and self.labels.__setitem__(lab, '(%s.%d)' % (prefix, eq))
                elif first.startswith('!['):
                    fig += 1
                    _, lab, _ = split_label(first)
                    lab and self.labels.__setitem__(lab, 'Figure %s.%d' % (prefix, fig))
                elif first.startswith('Table:'):
                    tab += 1
                    _, lab, _ = split_label(first)
                    lab and self.labels.__setitem__(lab, 'Table %s.%d' % (prefix, tab))
                elif first.startswith('Algorithm:'):
                    alg += 1
                    _, lab, _ = split_label(first)
                    lab and self.labels.__setitem__(lab, 'Algorithm %s.%d' % (prefix, alg))
                for ln in b:
                    for mt in re.finditer(r'\[@([^\]]+)\]', ln):
                        for k in mt.group(1).split(';'):
                            k = k.strip().lstrip('@')
                            if k not in self.cites:
                                self.cites.append(k)

    def cite(self, keys):
        nums = []
        for k in keys:
            if k not in REFS:
                raise KeyError('unknown reference key: %s' % k)
            nums.append(self.cites.index(k) + 1)
        nums = sorted(set(nums))
        # compress runs: [3], [4], [5] -> [3]-[5] is avoided (no dashes); list them
        return '[' + ', '.join(str(n) for n in nums) + ']'


def inline(text, num):
    """Turn a line of markup into (kind, value, fmt) pieces."""
    pieces = []
    pos = 0
    for mt in INLINE.finditer(text):
        if mt.start() > pos:
            pieces.append(('text', text[pos:mt.start()], set()))
        tok = mt.group(0)
        if tok.startswith('$'):
            pieces.append(('math', tok[1:-1], set()))
        elif tok.startswith('[@'):
            keys = [k.strip().lstrip('@') for k in tok[2:-1].split(';')]
            pieces.append(('text', num.cite(keys), set()))
        elif tok.startswith('@'):
            key = tok[1:]
            if key not in num.labels:
                raise KeyError('unknown cross reference: %s' % key)
            pieces.append(('text', num.labels[key], set()))
        elif tok.startswith('**'):
            pieces.append(('text', tok[2:-2], {'b'}))
        elif tok.startswith('[['):
            pieces.append(('text', tok[2:-2], {'hl'}))
        else:
            pieces.append(('text', tok[1:-1], {'i'}))
        pos = mt.end()
    if pos < len(text):
        pieces.append(('text', text[pos:], set()))
    return pieces


# ------------------------------------------------------------------------------------------------ rendering
def render(doc, files, num):
    chap = 0
    app = 0
    last_table = None
    for f, is_app in files:
        for b in read_blocks(os.path.join(CONTENT, f)):
            first = b[0]
            if first.startswith('#A '):
                app += 1; key = chr(ord('A') + app - 1); prefix = key; sec = 0; fig = tab = eq = alg = 0
                title, _, _ = split_label(first[3:])
                doc.chapter_heading('Appendix ' + key, title)
            elif first.startswith('# '):
                chap += 1; prefix = str(chap); sec = 0; fig = tab = eq = alg = 0
                title, _, _ = split_label(first[2:])
                if chap == 1:
                    doc.start_main_matter()
                    doc.chapter_heading('Chapter 1', title, page_break=False)
                else:
                    doc.chapter_heading('Chapter %d' % chap, title)
            elif first.startswith('## '):
                sec += 1; sub = 0
                title, _, _ = split_label(first[3:])
                doc.heading('%s.%d    %s' % (prefix, sec, title), 2)
            elif first.startswith('### '):
                sub += 1
                title, _, _ = split_label(first[4:])
                doc.heading('%s.%d.%d    %s' % (prefix, sec, sub, title), 3)
            elif first.startswith('$$'):
                eq += 1
                body, _, _ = split_label(first.rstrip())
                doc.equation(body.strip('$ ').strip(), '%s.%d' % (prefix, eq))
            elif first.startswith('!['):
                fig += 1
                body, _, opts = split_label(first)
                mt = re.match(r'!\[(.*)\]\(([^)]+)\)', body)
                cap, path = mt.group(1), mt.group(2)
                w = float(re.search(r'w=([\d.]+)', opts).group(1)) if 'w=' in opts else 5.77
                doc.figure(os.path.join(FIG_DIR, path), [('text', 'Figure %s.%d: ' % (prefix, fig), {'b'})] +
                           inline(cap, num), w)
            elif first.startswith('Table:'):
                tab += 1
                body, _, opts = split_label(first)
                cap = body[len('Table:'):].strip()
                widths = [float(x) for x in re.search(r'w=([\d.,]+)', opts).group(1).split(',')] if 'w=' in opts else None
                rows = []
                note = None
                for ln in b[1:]:
                    if ln.startswith('Note:'):
                        note = inline(ln[5:].strip(), num)
                        continue
                    cells = [c.strip() for c in ln.strip().strip('|').split('|')]
                    if all(re.fullmatch(r':?-{3,}:?', c) for c in cells):
                        continue
                    rows.append([inline(c, num) for c in cells])
                doc.table([('text', 'Table %s.%d: ' % (prefix, tab), {'b'})] + inline(cap, num), rows, widths, note)
            elif first.startswith('Algorithm:'):
                alg += 1
                body, _, _ = split_label(first)
                cap = body[len('Algorithm:'):].strip()
                lines = [((len(ln) - len(ln.lstrip(' '))) // 2, inline(ln.strip(), num)) for ln in b[1:]]
                doc.algorithm([('text', 'Algorithm %s.%d: ' % (prefix, alg), {'b'})] + inline(cap, num), lines)
            elif first.startswith('- ') or re.match(r'\d+\. ', first):
                items, cur = [], None
                for ln in b:
                    if ln.startswith('- ') or re.match(r'\d+\. ', ln):
                        if cur is not None:
                            items.append(cur)
                        cur = re.sub(r'^(- |\d+\. )', '', ln)
                    else:
                        cur += ' ' + ln.strip()
                items.append(cur)
                numbered = bool(re.match(r'\d+\. ', first))
                for k, it in enumerate(items, 1):
                    doc.bullet(inline(it, num), number=k if numbered else None)
            else:
                text = ' '.join(ln.strip() for ln in b)
                p = doc.para()
                doc.runs(p, inline(text, num))


def front_matter(doc):
    M = META
    # cover (template p.1)
    doc.simple('', space_after=30)
    doc.simple(M['title'], size=20, space_after=24)
    doc.doc.add_paragraph().alignment = 1
    p = doc.para(align='center', space_after=24)
    p.add_run().add_picture(os.path.join(HERE, 'assets', 'cui_logo.png'), width=__import__('docx').shared.Cm(4))
    doc.simple('MS Thesis', size=18, space_after=0)
    doc.simple('by', size=18, space_after=0)
    doc.simple(M['student'], size=18, space_after=0)
    doc.simple(M['reg'], size=18, space_after=80)
    doc.simple('COMSATS University Islamabad', size=18, bold=True, space_after=0)
    doc.simple('Pakistan', size=18, bold=True, space_after=0)
    p = doc.para(align='center'); doc.runs(p, inline(M['semester'], NUM), size=18)
    for r in p.runs:
        r.bold = True
    doc.page_break()

    # title page (template p.2)
    p = doc.para(align='center', space_after=6)
    p.add_run().add_picture(os.path.join(HERE, 'assets', 'cui_logo.png'), width=__import__('docx').shared.Cm(4))
    doc.simple(M['title'], size=20, space_after=10)
    doc.simple('A thesis submitted to', size=16, space_after=0)
    doc.simple('COMSATS University Islamabad', size=16, space_after=6)
    doc.simple('In partial fulfillment', size=16, space_after=0)
    doc.simple('of the requirements for the degree of', size=16, space_after=6)
    doc.simple('Master of Science', size=16, space_after=0)
    doc.simple('in', size=16, space_after=0)
    doc.simple(M['discipline'], size=16, space_after=8)
    doc.simple('by', size=16, space_after=0)
    doc.simple(M['student'], size=16, space_after=0)
    doc.simple(M['reg'], size=16, space_after=10)
    doc.simple('Department of Computer Science', size=16, space_after=0)
    p = doc.para(align='center', space_after=12); doc.runs(p, inline(M['faculty'], NUM), size=16)
    doc.simple('COMSATS University Islamabad', size=18, bold=True, space_after=0)
    doc.simple('Pakistan', size=18, bold=True, space_after=0)
    p = doc.para(align='center'); doc.runs(p, inline(M['semester'], NUM), size=18)
    for r in p.runs:
        r.bold = True
    doc.page_break()

    # supervisory committee (template p.3)
    doc.simple(M['title'], size=20, space_after=18)
    p = doc.para(align='left')
    doc.runs(p, [('text', 'This thesis is submitted to the Department of Computer Science in partial fulfillment of the '
                          'requirements for the award of the degree of Master of Science in Computer Science.', set())])
    t = doc.doc.add_table(rows=2, cols=2)
    for j, (h, v) in enumerate((('Name', M['student']), ('Registration Number', M['reg']))):
        t.cell(0, j).paragraphs[0].add_run(h).bold = True
        t.cell(1, j).paragraphs[0].add_run(v)
    doc.simple('', space_after=6)
    doc.simple('Supervisory Committee', size=12, bold=True, space_after=12)
    people = M['committee']
    t = doc.doc.add_table(rows=2, cols=2)
    for idx, (role, name, desig) in enumerate(people):
        cell = t.cell(idx // 2, idx % 2)
        cp = cell.paragraphs[0]
        cp.add_run(role).bold = True
        for line in (name, desig, 'Department of Computer Science', 'COMSATS University Islamabad (CUI)',
                     'Abbottabad Campus'):
            q = cell.add_paragraph()
            q.paragraph_format.line_spacing = 1.0
            q.paragraph_format.space_after = 0
            doc.runs(q, inline(line, NUM))
        cell.add_paragraph()
    doc.page_break()

    # certificate of approval (template p.4)
    doc.front_heading('Certificate of Approval')
    doc.simple('This thesis titled', space_after=6)
    doc.simple(M['title'], size=20, space_after=6)
    doc.simple('By', space_after=0)
    doc.simple(M['student'], space_after=0)
    doc.simple(M['reg'], space_after=6)
    doc.simple('has been approved', space_after=0)
    doc.simple('for the Degree of Master of Science in Computer Science', space_after=0)
    doc.simple('at COMSATS University Islamabad, Abbottabad Campus', space_after=24)
    for role, lines in (('External Examiner:', [M['external'], M['external_addr']]),
                        ('Supervisor:', [M['supervisor'], 'Department of Computer Science, CUI, Abbottabad Campus']),
                        ('Head of Department:', [M['hod'], 'Department of Computer Science, CUI, Abbottabad Campus'])):
        p = doc.para(align='left', space_after=0); p.add_run(role).bold = True
        for ln in lines:
            q = doc.para(align='left', space_after=0)
            q.paragraph_format.left_indent = __import__('docx').shared.Inches(2.0)
            doc.runs(q, inline(ln, NUM))
        doc.simple('', space_after=18)
    doc.page_break()

    # author's declaration (template p.5)
    doc.front_heading("Author's Declaration")
    p = doc.para()
    doc.runs(p, [('text', 'I, %s, %s, hereby declare that I have produced the work presented in this thesis, during the '
                          'scheduled period of study. I also declare that I have not taken any material from any source '
                          'except referred to wherever due and that the amount of plagiarism is within an acceptable range. '
                          'If a violation of HEC rules on research has occurred in this thesis, I shall be liable to '
                          'punishable action under the plagiarism rules of HEC.' % (M['student'], M['reg']), set())])
    p = doc.para(align='left', space_after=48); doc.runs(p, inline('Date: [[date of thesis submission]]', NUM))
    for ln in ('[[signature]]', M['student'], M['reg']):
        q = doc.para(align='right', space_after=0); doc.runs(q, inline(ln, NUM))
    doc.page_break()

    # certificate (template p.6)
    doc.front_heading('Certificate')
    p = doc.para()
    doc.runs(p, [('text', 'It is certified that %s, %s, has carried out all the work related to this thesis under my '
                          'supervision at the Department of Computer Science, COMSATS University Islamabad, Abbottabad '
                          'Campus, and the work fulfills the requirements for the award of the degree of MS in Computer '
                          'Science.' % (M['student'], M['reg']), set())])
    p = doc.para(align='left', space_after=36); doc.runs(p, inline('Date: [[date of thesis submission]]', NUM))
    for ln in ('Supervisor:', '[[signature]]', M['supervisor'], 'Associate Professor', 'Department of Computer Science',
               'COMSATS University Islamabad', 'Abbottabad Campus'):
        q = doc.para(align='left', space_after=0); q.paragraph_format.left_indent = __import__('docx').shared.Inches(3.0)
        doc.runs(q, inline(ln, NUM))
    doc.page_break()

    # dedication, acknowledgements, abstract
    doc.front_heading('Dedication')
    doc.simple('', space_after=60)
    p = doc.para(align='center'); doc.runs(p, inline(M['dedication'], NUM))
    doc.page_break()
    doc.front_heading('Acknowledgements')
    for para in open(os.path.join(CONTENT, 'acknowledgements.md'), encoding='utf-8').read().strip().split('\n\n'):
        p = doc.para(); doc.runs(p, inline(' '.join(para.split('\n')), NUM))
    for ln in (M['student'], M['reg']):
        q = doc.para(align='right', space_after=0); doc.runs(q, inline(ln, NUM))
    doc.page_break()
    doc.front_heading('Abstract')
    doc.simple(M['title'], size=16, space_after=0)
    doc.simple('By', size=16, space_after=0)
    doc.simple(M['student'], size=16, space_after=12)
    for para in open(os.path.join(CONTENT, 'abstract.md'), encoding='utf-8').read().strip().split('\n\n'):
        p = doc.para(); doc.runs(p, inline(' '.join(para.split('\n')), NUM))
    doc.page_break()

    # lists
    doc.front_heading('Table of Contents'); doc.toc('toc'); doc.page_break()
    doc.front_heading('List of Figures'); doc.toc('lof'); doc.page_break()
    doc.front_heading('List of Tables'); doc.toc('lot'); doc.page_break()
    doc.front_heading('List of Algorithms'); doc.toc('loa'); doc.page_break()
    doc.front_heading('List of Abbreviations')
    rows = [[[('text', a, {'b'})], [('text', b, set())]] for a, b in sorted(ABBREVIATIONS.items(), key=lambda x: x[0].lower())]
    t = doc.doc.add_table(rows=len(rows), cols=2)
    for i, (a, b) in enumerate(rows):
        for j, pieces in enumerate((a, b)):
            cp = t.cell(i, j).paragraphs[0]
            cp.paragraph_format.space_after = 2
            doc.runs(cp, pieces)
        t.cell(i, 0).width = __import__('docx').shared.Inches(1.4)
        t.cell(i, 1).width = __import__('docx').shared.Inches(4.3)


def references(doc, num):
    doc.unnumbered_heading1('References')
    for i, key in enumerate(num.cites, 1):
        p = doc.doc.add_paragraph(style='RefEntry')
        doc.runs(p, [('text', '[%d]\t' % i, set())] + inline(REFS[key], num))


def check(path):
    """Style checks on the finished file: no long dashes or double hyphens anywhere."""
    from docx import Document
    d = Document(path)
    texts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                texts += [p.text for p in c.paragraphs]
    bad = [t for t in texts if '—' in t or '–' in t or '--' in t]
    if bad:
        raise SystemExit('long dash found:\n' + '\n'.join(bad[:10]))
    words = sum(len(t.split()) for t in texts)
    print('checks passed: no long dashes; about %d words in paragraphs and tables' % words)


NUM = Numbering()

if __name__ == '__main__':
    files = [(f, False) for f in CHAPTERS] + [(f, True) for f in APPENDICES]
    NUM.scan(files)
    for k in NUM.cites:
        if k not in REFS:
            raise SystemExit('missing reference: ' + k)
    doc = ThesisDoc()
    front_matter(doc)
    render(doc, files[:len(CHAPTERS)], NUM)
    references(doc, NUM)
    render(doc, files[len(CHAPTERS):], NUM)
    unused = sorted(set(REFS) - set(NUM.cites))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print('wrote', OUT)
    print('references cited: %d; defined but not cited: %s' % (len(NUM.cites), ', '.join(unused) or 'none'))
    check(OUT)
