"""
docx_builder.py -- writes the thesis as a Word file in the COMSATS MS thesis template format (Appendix B.3).

Template rules applied (thesis/template/MS Thesis template pdf.pdf):
  * A4; left margin 1.5 in, other margins 1 in
  * Times New Roman; body 12 pt, 1.5 line spacing
  * chapter heading 20 pt bold ("Chapter N" + title); section 14 pt bold; subsection 14 pt regular; 12 pt above
  * front-matter headings 20 pt bold, title 20 pt, names 18 pt
  * figure caption centred under the figure; table caption left-aligned above the table; full-width tables
  * roman page numbers in the front matter, arabic from Chapter 1 starting at 1
  * references are not a chapter

The content is a light markup (see build_thesis.py) so the text stays readable and easy to edit.
"""
import copy
import re
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from omml import latex_to_omath

FONT = 'Times New Roman'
TEXT_WIDTH_IN = 8.27 - 1.5 - 1.0          # A4 width minus margins = 5.77 in


# ------------------------------------------------------------------------------------------------ low level
def _set_font(style_or_run, size=None, bold=None, italic=None):
    f = style_or_run.font
    f.name = FONT
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    rpr = style_or_run.element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.append(fonts)
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        fonts.set(qn(k), FONT)
    for k in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):   # theme fonts would override
        if fonts.get(qn(k)) is not None:
            del fonts.attrib[qn(k)]


def _field(paragraph, instr, placeholder=''):
    """Insert a Word field (PAGE, TOC, ...) into a paragraph."""
    r = paragraph.add_run()
    fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); r._r.append(fc)
    r2 = paragraph.add_run()
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' %s ' % instr; r2._r.append(it)
    r3 = paragraph.add_run()
    fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'separate'); r3._r.append(fc)
    r4 = paragraph.add_run(placeholder)
    r5 = paragraph.add_run()
    fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'end'); r5._r.append(fc)
    return r4


def _page_number_format(section, fmt, start):
    sectPr = section._sectPr
    pg = sectPr.find(qn('w:pgNumType'))
    if pg is None:
        pg = OxmlElement('w:pgNumType')
        sectPr.append(pg)
    pg.set(qn('w:fmt'), fmt)
    pg.set(qn('w:start'), str(start))


def _keep_with_next(p):
    p.paragraph_format.keep_with_next = True


def _shade_cell(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hex_fill)
    tcPr.append(shd)


def _cell_borders(table):
    """Academic table: top and bottom rule on the table, a rule under the header, light inside lines."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    spec = {'top': ('single', 12), 'bottom': ('single', 12), 'insideH': ('single', 4), 'left': ('nil', 0),
            'right': ('nil', 0), 'insideV': ('nil', 0)}
    for edge, (val, sz) in spec.items():
        e = OxmlElement('w:%s' % edge)
        e.set(qn('w:val'), val)
        if val != 'nil':
            e.set(qn('w:sz'), str(sz)); e.set(qn('w:space'), '0'); e.set(qn('w:color'), '000000')
        borders.append(e)
    tblPr.append(borders)


# ------------------------------------------------------------------------------------------------ builder
class ThesisDoc:
    def __init__(self):
        self.doc = Document()
        self._styles()
        s = self.doc.sections[0]
        s.page_width, s.page_height = Inches(8.27), Inches(11.69)
        s.left_margin, s.right_margin = Inches(1.5), Inches(1.0)
        s.top_margin, s.bottom_margin = Inches(1.0), Inches(1.0)
        s.different_first_page_header_footer = True          # no number on the cover
        _page_number_format(s, 'lowerRoman', 1)
        self._footer(s)
        # ask Word to refresh the table of contents / lists / page numbers when the file is opened
        settings = self.doc.settings.element
        uf = OxmlElement('w:updateFields'); uf.set(qn('w:val'), 'true'); settings.append(uf)

    # -------- styles
    def _styles(self):
        st = self.doc.styles
        normal = st['Normal']
        _set_font(normal, 12)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_after = Pt(6)
        pf.space_before = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        def heading(name, size, bold, center, before, after, outline):
            s = st[name]
            _set_font(s, size, bold=bold, italic=False)
            s.font.color.rgb = RGBColor(0, 0, 0)
            p = s.paragraph_format
            p.space_before, p.space_after = Pt(before), Pt(after)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
            p.keep_with_next = True
            p.line_spacing = 1.15
            return s

        heading('Heading 1', 20, True, True, 0, 18, 0)
        heading('Heading 2', 14, True, False, 12, 6, 1)
        heading('Heading 3', 14, False, False, 12, 6, 2)

        for name, align in (('FrontHeading', 'c'), ('FigCaption', 'c'), ('TabCaption', 'l'), ('AlgCaption', 'l'),
                            ('AlgLine', 'l'), ('TableText', 'l'),
                            ('EquationLine', 'l'), ('RefEntry', 'l'), ('Centered', 'c'), ('NoteText', 'l')):
            s = st.add_style(name, 1)
            s.base_style = normal
            _set_font(s, 12)
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == 'c' else WD_ALIGN_PARAGRAPH.LEFT
        fh = st['FrontHeading']; _set_font(fh, 20, bold=True)
        fh.paragraph_format.space_after = Pt(18); fh.paragraph_format.keep_with_next = True
        for n in ('FigCaption', 'TabCaption'):
            s = st[n]; _set_font(s, 11)
            s.paragraph_format.line_spacing = 1.15
            s.paragraph_format.space_before = Pt(4); s.paragraph_format.space_after = Pt(12)
        ac = st['AlgCaption']; _set_font(ac, 11)
        ac.paragraph_format.line_spacing = 1.0; ac.paragraph_format.space_before = Pt(2); ac.paragraph_format.space_after = Pt(2)
        ac.paragraph_format.keep_with_next = True
        al = st['AlgLine']; _set_font(al, 10.5)
        al.paragraph_format.line_spacing = 1.0; al.paragraph_format.space_before = Pt(0); al.paragraph_format.space_after = Pt(1)
        al.paragraph_format.keep_with_next = True
        st['TabCaption'].paragraph_format.keep_with_next = True
        st['TabCaption'].paragraph_format.space_after = Pt(4)
        tt = st['TableText']; _set_font(tt, 10)
        tt.paragraph_format.line_spacing = 1.0; tt.paragraph_format.space_after = Pt(1); tt.paragraph_format.space_before = Pt(1)
        nt = st['NoteText']; _set_font(nt, 10)
        nt.paragraph_format.line_spacing = 1.0; nt.paragraph_format.space_after = Pt(12)
        re_ = st['RefEntry']; re_.paragraph_format.line_spacing = 1.15
        re_.paragraph_format.left_indent = Inches(0.45); re_.paragraph_format.first_line_indent = Inches(-0.45)
        re_.paragraph_format.space_after = Pt(4)
        eq = st['EquationLine']; eq.paragraph_format.space_before = Pt(6); eq.paragraph_format.space_after = Pt(6)
        for lst in ('List Bullet', 'List Number'):
            s = st[lst]; _set_font(s, 12); s.paragraph_format.line_spacing = 1.5; s.paragraph_format.space_after = Pt(3)

    def _footer(self, section):
        fp = section.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = _field(fp, 'PAGE', '1')
        _set_font(r, 12)

    # -------- sections / pages
    def page_break(self):
        """Break after the last paragraph (no extra empty paragraph, so no accidental blank page)."""
        body = self.doc.element.body
        last = body[-2] if body[-1].tag == qn('w:sectPr') else body[-1]
        if last.tag == qn('w:p'):
            from docx.text.paragraph import Paragraph
            Paragraph(last, self.doc._body).add_run().add_break(WD_BREAK.PAGE)
        else:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def start_main_matter(self):
        """New section: arabic page numbers starting at 1 (template: main matter starts at 1)."""
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        s.different_first_page_header_footer = False
        s.footer.is_linked_to_previous = False
        _page_number_format(s, 'decimal', 1)
        self._footer(s)

    # -------- text
    def para(self, style=None, align=None, space_after=None, keep=False):
        p = self.doc.add_paragraph(style=style)
        if align == 'center':
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == 'left':
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif align == 'right':
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if space_after is not None:
            p.paragraph_format.space_after = Pt(space_after)
        if keep:
            _keep_with_next(p)
        return p

    def runs(self, p, pieces, size=None):
        """pieces: list of (kind, value, fmt). kind 'text' | 'math'. fmt: set of {'b','i','hl'}."""
        for kind, val, fmt in pieces:
            if kind == 'math':
                p._p.append(latex_to_omath(val))
                continue
            r = p.add_run(val)
            _set_font(r, size)
            if 'b' in fmt:
                r.bold = True
            if 'i' in fmt:
                r.italic = True
            if 'hl' in fmt:
                rpr = r._r.get_or_add_rPr()
                h = OxmlElement('w:highlight'); h.set(qn('w:val'), 'yellow'); rpr.append(h)
        return p

    def simple(self, text, size=12, bold=False, align='center', style=None, space_after=None, italic=False):
        p = self.para(style=style, align=align, space_after=space_after)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        _set_font(r, size, bold=bold, italic=italic)
        return p

    def front_heading(self, text):
        p = self.doc.add_paragraph(style='FrontHeading')
        p.add_run(text)
        return p

    def chapter_heading(self, label, title, page_break=True):
        if page_break:
            self.page_break()
        p = self.doc.add_paragraph(style='Heading 1')
        p.add_run(label)
        p.add_run().add_break(WD_BREAK.LINE)
        p.add_run(title)
        return p

    def unnumbered_heading1(self, title, page_break=True):
        if page_break:
            self.page_break()
        p = self.doc.add_paragraph(style='Heading 1')
        p.add_run(title)
        return p

    def heading(self, text, level):
        return self.doc.add_paragraph(text, style='Heading %d' % level)

    def bullet(self, pieces, number=None):
        """Bulleted item, or a numbered item with its number written out (each list restarts at 1)."""
        if number is None:
            p = self.doc.add_paragraph(style='List Bullet')
        else:
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.35); pf.first_line_indent = Inches(-0.3); pf.space_after = Pt(3)
            pf.tab_stops.add_tab_stop(Inches(0.35))
            r = p.add_run('%d.\t' % number); _set_font(r, 12)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return self.runs(p, pieces)

    def equation(self, latex, number):
        p = self.doc.add_paragraph(style='EquationLine')
        ts = p.paragraph_format.tab_stops
        ts.add_tab_stop(Inches(TEXT_WIDTH_IN / 2), WD_TAB_ALIGNMENT.CENTER)
        ts.add_tab_stop(Inches(TEXT_WIDTH_IN), WD_TAB_ALIGNMENT.RIGHT)
        p.add_run('\t')
        p._p.append(latex_to_omath(latex))
        r = p.add_run('\t(%s)' % number)
        _set_font(r, 12)
        return p

    def figure(self, path, caption_pieces, width_in):
        p = self.para(align='center', space_after=0, keep=True)
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(path, width=Inches(min(width_in, TEXT_WIDTH_IN)))
        c = self.doc.add_paragraph(style='FigCaption')
        self.runs(c, caption_pieces, size=11)
        return c

    def table(self, caption_pieces, rows, col_widths=None, note=None, font=10):
        c = self.doc.add_paragraph(style='TabCaption')
        self.runs(c, caption_pieces, size=11)
        ncol = max(len(r) for r in rows)
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        _cell_borders(t)
        if col_widths is None:
            col_widths = [TEXT_WIDTH_IN / ncol] * ncol
        else:
            tot = sum(col_widths)
            col_widths = [w * TEXT_WIDTH_IN / tot for w in col_widths]
        for i, row in enumerate(rows):
            tr = t.rows[i]._tr
            if i == 0:                                          # repeat header row on each page
                trPr = tr.get_or_add_trPr()
                h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); trPr.append(h)
            cant = OxmlElement('w:cantSplit'); cant.set(qn('w:val'), 'true'); tr.get_or_add_trPr().append(cant)
            for j in range(ncol):
                cell = t.cell(i, j)
                cell.width = Inches(col_widths[j])
                cp = cell.paragraphs[0]
                cp.style = self.doc.styles['TableText']
                cp.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                pieces = row[j] if j < len(row) else []
                if i == 0:
                    pieces = [(k, v, set(f) | {'b'}) for k, v, f in pieces]
                    _shade_cell(cell, 'F2F2F2')
                self.runs(cp, pieces, size=font)
                if i < len(rows) - 1:
                    cp.paragraph_format.keep_with_next = True
        if note:
            n = self.doc.add_paragraph(style='NoteText')
            self.runs(n, note, size=10)
        else:
            self.para(space_after=0).paragraph_format.line_spacing = 1.0
        return t

    def algorithm(self, caption_pieces, lines):
        """Pseudo-code box: caption row, then numbered lines; lines = [(indent_level, pieces)]."""
        t = self.doc.add_table(rows=2, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        _cell_borders(t)
        for r in t.rows:
            cant = OxmlElement('w:cantSplit'); cant.set(qn('w:val'), 'true'); r._tr.get_or_add_trPr().append(cant)
        cap = t.cell(0, 0)
        cap.width = Inches(TEXT_WIDTH_IN)
        cp = cap.paragraphs[0]
        cp.style = self.doc.styles['AlgCaption']
        self.runs(cp, caption_pieces, size=11)
        body = t.cell(1, 0)
        body.width = Inches(TEXT_WIDTH_IN)
        for k, (level, pieces) in enumerate(lines, 1):
            q = body.paragraphs[0] if k == 1 else body.add_paragraph()
            q.style = self.doc.styles['AlgLine']
            q.paragraph_format.left_indent = Inches(0.35 + 0.3 * level)
            q.paragraph_format.first_line_indent = Inches(-0.35)
            self.runs(q, [('text', '%d:\t' % k, set())] + pieces, size=10.5)
            q.paragraph_format.tab_stops.add_tab_stop(Inches(0.35 + 0.3 * level))
        self.para(space_after=6).paragraph_format.line_spacing = 1.0
        return t

    def toc(self, kind):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        instr = {'toc': 'TOC \\o "1-3" \\h \\z \\u',
                 'lof': 'TOC \\h \\z \\t "FigCaption,1"',
                 'lot': 'TOC \\h \\z \\t "TabCaption,1"',
                 'loa': 'TOC \\h \\z \\t "AlgCaption,1"'}[kind]
        r = _field(p, instr, 'Right-click here and choose "Update Field" (or press F9) to build this list.')
        _set_font(r, 12, italic=True)

    def save(self, path):
        self.doc.save(path)
