"""
omml.py -- convert a LaTeX math string into a native Word equation (OMML).

Why: the thesis is a Word file, but equations are written in LaTeX. Word's own equation format (Office Math
Markup Language) keeps them editable in Word. This module supports the LaTeX subset the thesis uses:
  letters, digits, operators; ^ and _ (with { } groups); \\frac; \\sqrt; \\left( \\right); \\sum / \\prod with
  limits; \\text, \\mathrm, \\operatorname; \\hat, \\bar, \\tilde; \\mathbb; Greek letters; common symbols.
Anything it does not know raises an error, so an unsupported command can never silently disappear.
"""
from lxml import etree

M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def m(tag):
    return '{%s}%s' % (M, tag)


GREEK = {
    'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ϵ', 'varepsilon': 'ε', 'zeta': 'ζ',
    'eta': 'η', 'theta': 'θ', 'iota': 'ι', 'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ',
    'pi': 'π', 'rho': 'ρ', 'sigma': 'σ', 'tau': 'τ', 'phi': 'ϕ', 'varphi': 'φ', 'chi': 'χ', 'psi': 'ψ',
    'omega': 'ω', 'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Pi': 'Π', 'Sigma': 'Σ',
    'Phi': 'Φ', 'Psi': 'Ψ', 'Omega': 'Ω',
}
SYMBOLS = {
    'cdot': '·', 'times': '×', 'le': '≤', 'leq': '≤', 'ge': '≥', 'geq': '≥', 'ne': '≠', 'neq': '≠',
    'in': '∈', 'notin': '∉', 'approx': '≈', 'sim': '∼', 'nabla': '∇', 'partial': '∂', 'infty': '∞',
    'lVert': '‖', 'rVert': '‖', 'Vert': '‖', 'mid': '|', 'to': '→', 'rightarrow': '→', 'leftarrow': '←',
    'gets': '←', 'iff': '⇔', 'emptyset': '∅', 'Leftrightarrow': '⇔', 'pm': '±', 'mp': '∓', 'ldots': '…', 'cdots': '⋯', 'forall': '∀', 'exists': '∃',
    'subseteq': '⊆', 'cup': '∪', 'cap': '∩', 'langle': '⟨', 'rangle': '⟩', 'lfloor': '⌊', 'rfloor': '⌋',
    'triangleq': '≜', 'equiv': '≡', 'propto': '∝', 'ell': 'ℓ', 'prime': '′', 'star': '⋆', 'circ': '∘',
    'lbrace': '{', 'rbrace': '}', '{': '{', '}': '}', '|': '‖', '%': '%', '#': '#', '&': '&', '_': '_',
}
SPACES = {',': ' ', ';': ' ', ':': ' ', 'quad': ' ', 'qquad': '  ', ' ': ' ', '!': ''}
FUNCS = {'min', 'max', 'exp', 'log', 'ln', 'sin', 'cos', 'tan', 'arg', 'det', 'sup', 'inf', 'lim', 'Pr', 'tanh'}
NARY = {'sum': '∑', 'prod': '∏', 'int': '∫'}
ACCENTS = {'hat': '̂', 'bar': '̅', 'tilde': '̃', 'dot': '̇', 'vec': '⃗'}
BB = {'E': '𝔼', 'R': 'ℝ', 'N': 'ℕ', 'Z': 'ℤ', 'P': 'ℙ'}
OPERATORS = set('+-=<>()[],./|!:;\'')


class Parser:
    def __init__(self, s):
        self.s, self.i = s, 0

    # ---- tokens
    def peek(self):
        self._skip_ws()
        return self.s[self.i] if self.i < len(self.s) else None

    def _skip_ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\n':
            self.i += 1

    def command(self):
        """At a backslash: return the command name (letters, or one symbol char)."""
        assert self.s[self.i] == '\\'
        self.i += 1
        j = self.i
        if j < len(self.s) and self.s[j].isalpha():
            while j < len(self.s) and self.s[j].isalpha():
                j += 1
        else:
            j += 1
        name = self.s[self.i:j]
        self.i = j
        return name

    def raw_group(self):
        """Read {...} and return its raw text (for \\text)."""
        self._skip_ws()
        if self.s[self.i] != '{':
            raise ValueError('expected { at %d in %r' % (self.i, self.s))
        depth, j = 0, self.i
        while True:
            if self.s[j] == '{':
                depth += 1
            elif self.s[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        txt = self.s[self.i + 1:j]
        self.i = j + 1
        return txt

    # ---- grammar
    def expr(self, stop=('}',)):
        out = []
        while True:
            c = self.peek()
            if c is None or c in stop:
                return out
            if c == '\\' and self.s.startswith('\\right', self.i) and '\\right' in stop:
                return out
            out.append(self.scripted())

    def group_or_atom(self):
        """Argument of a command: {group} or a single atom."""
        if self.peek() == '{':
            self.i += 1
            items = self.expr(('}',))
            self.i += 1
            return items
        return [self.atom()]

    def scripted(self):
        base = self.atom()
        sub = sup = None
        while self.peek() in ('_', '^'):
            c = self.s[self.i]
            self.i += 1
            arg = self.group_or_atom()
            if c == '_':
                sub = arg
            else:
                sup = arg
        if base.tag == m('nary'):                         # limits go into the n-ary element
            if sub is not None:
                _fill(base.find(m('sub')), sub)
            if sup is not None:
                _fill(base.find(m('sup')), sup)
            _fill(base.find(m('e')), [self.atom_or_group_for_nary()])
            return base
        if sub is not None and sup is not None:
            return _el('sSubSup', ('e', [base]), ('sub', sub), ('sup', sup))
        if sub is not None:
            return _el('sSub', ('e', [base]), ('sub', sub))
        if sup is not None:
            return _el('sSup', ('e', [base]), ('sup', sup))
        return base

    def atom_or_group_for_nary(self):
        items = self.group_or_atom()
        if len(items) == 1:
            return items[0]
        box = etree.Element(m('box'))
        _fill(etree.SubElement(box, m('e')), items)
        return box

    def atom(self):
        c = self.peek()
        if c == '{':
            self.i += 1
            items = self.expr(('}',))
            self.i += 1
            if len(items) == 1:
                return items[0]
            box = etree.Element(m('box'))
            _fill(etree.SubElement(box, m('e')), items)
            return box
        if c == '\\':
            return self.cmd(self.command())
        self.i += 1
        if c.isdigit():                                    # numbers: take all digits and a decimal point
            j = self.i
            while j < len(self.s) and (self.s[j].isdigit() or (self.s[j] == '.' and j + 1 < len(self.s)
                                                                and self.s[j + 1].isdigit())):
                j += 1
            txt = c + self.s[self.i:j]
            self.i = j
            return run(txt)
        if c == '-':
            return run('−')
        if c in OPERATORS or not c.isalpha():
            return run(c)
        return run(c, italic=True)

    def cmd(self, name):
        if name in GREEK:
            return run(GREEK[name], italic=name[0].islower())
        if name in SYMBOLS:
            return run(SYMBOLS[name])
        if name in SPACES:
            return run(SPACES[name])
        if name in FUNCS:
            return run(name)
        if name in NARY:
            el = etree.Element(m('nary'))
            pr = etree.SubElement(el, m('naryPr'))
            etree.SubElement(pr, m('chr')).set(m('val'), NARY[name])
            etree.SubElement(pr, m('limLoc')).set(m('val'), 'undOvr')
            for t in ('sub', 'sup', 'e'):
                etree.SubElement(el, m(t))
            return el
        if name == 'frac':
            num = self.group_or_atom()
            den = self.group_or_atom()
            return _el('f', ('num', num), ('den', den))
        if name == 'sqrt':
            arg = self.group_or_atom()
            el = etree.Element(m('rad'))
            pr = etree.SubElement(el, m('radPr'))
            etree.SubElement(pr, m('degHide')).set(m('val'), '1')
            etree.SubElement(el, m('deg'))
            _fill(etree.SubElement(el, m('e')), arg)
            return el
        if name in ('text', 'mathrm', 'operatorname', 'textrm'):
            return run(self.raw_group())
        if name in ('mathbf', 'boldsymbol'):
            items = self.group_or_atom()
            for r in items:
                for rpr in r.iter(m('rPr')):
                    etree.SubElement(rpr, m('sty')).set(m('val'), 'b')
            return items[0] if len(items) == 1 else _box(items)
        if name in ('mathit', 'mathcal'):
            items = self.group_or_atom()
            return items[0] if len(items) == 1 else _box(items)
        if name == 'mathbb':
            txt = self.raw_group()
            return run(''.join(BB.get(ch, ch) for ch in txt))
        if name in ACCENTS:
            arg = self.group_or_atom()
            el = etree.Element(m('acc'))
            pr = etree.SubElement(el, m('accPr'))
            etree.SubElement(pr, m('chr')).set(m('val'), ACCENTS[name])
            _fill(etree.SubElement(el, m('e')), arg)
            return el
        if name == 'begin':
            env = self.raw_group()
            if env != 'cases':
                raise ValueError('unsupported environment %s' % env)
            end = self.s.index('\\end{cases}', self.i)
            body = self.s[self.i:end]
            self.i = end + len('\\end{cases}')
            arr = etree.Element(m('eqArr'))
            for row in [r for r in body.split('\\\\') if r.strip()]:
                parts = row.split('&')
                items = Parser(parts[0]).expr(stop=())
                if len(parts) > 1:
                    items += [run(' ')] + Parser(parts[1]).expr(stop=())
                _fill(etree.SubElement(arr, m('e')), items)
            el = etree.Element(m('d'))
            pr = etree.SubElement(el, m('dPr'))
            etree.SubElement(pr, m('begChr')).set(m('val'), '{')
            etree.SubElement(pr, m('endChr')).set(m('val'), '')
            etree.SubElement(el, m('e')).append(arr)
            return el
        if name == 'left':
            beg = self._delim()
            items = self.expr(('\\right',))
            self.command()                                 # consume \right
            end = self._delim()
            el = etree.Element(m('d'))
            pr = etree.SubElement(el, m('dPr'))
            etree.SubElement(pr, m('begChr')).set(m('val'), beg)
            etree.SubElement(pr, m('endChr')).set(m('val'), end)
            _fill(etree.SubElement(el, m('e')), items)
            return el
        raise ValueError('unsupported LaTeX command \\%s in %r' % (name, self.s))

    def _delim(self):
        self._skip_ws()
        c = self.s[self.i]
        if c == '\\':
            name = self.command()
            return {'{': '{', '}': '}', 'lVert': '‖', 'rVert': '‖', 'Vert': '‖', 'langle': '⟨', 'rangle': '⟩',
                    'lfloor': '⌊', 'rfloor': '⌋', '|': '‖'}[name]
        self.i += 1
        return '' if c == '.' else c


def run(text, italic=False):
    r = etree.Element(m('r'))
    rpr = etree.SubElement(r, m('rPr'))
    if not italic:
        etree.SubElement(rpr, m('sty')).set(m('val'), 'p')
    wrpr = etree.SubElement(r, '{%s}rPr' % W)
    f = etree.SubElement(wrpr, '{%s}rFonts' % W)
    f.set('{%s}ascii' % W, 'Cambria Math')
    f.set('{%s}hAnsi' % W, 'Cambria Math')
    t = etree.SubElement(r, m('t'))
    t.text = text
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return r


def _fill(parent, items):
    for it in items:
        parent.append(it)


def _box(items):
    box = etree.Element(m('box'))
    _fill(etree.SubElement(box, m('e')), items)
    return box


def _el(tag, *children):
    el = etree.Element(m(tag))
    for ctag, items in children:
        _fill(etree.SubElement(el, m(ctag)), items)
    return el


def latex_to_omath(latex):
    """Return an <m:oMath> element for the LaTeX string."""
    p = Parser(latex)
    items = p.expr(stop=())
    if p.i < len(p.s):
        raise ValueError('could not parse the rest of %r' % latex[p.i:])
    om = etree.Element(m('oMath'), nsmap={'m': M, 'w': W})
    _fill(om, items)
    return om


if __name__ == '__main__':
    for s in [r'\alpha = 0.9 - 0.8\,p', r'\hat{A}_t = \sum_{l=0}^{\infty} {(\gamma\lambda)^l \delta_{t+l}}',
              r'\frac{\partial}{\partial \alpha}\left[\alpha A_m + (1-\alpha) A_s\right] = A_m - A_s',
              r'\mathbb{E}\left[\min\left(r_t \hat{A}_t, \text{clip}(r_t, 1-\epsilon, 1+\epsilon)\hat{A}_t\right)\right]']:
        print(etree.tostring(latex_to_omath(s))[:120], '...')
