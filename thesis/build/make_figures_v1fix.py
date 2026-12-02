"""
make_figures_v1fix.py -- the v1 figure style (Thesis_v1), with two label fixes: "Hungarian off" -> "no assignment", "weight on the mission reward" -> "objective".

The figures are made by the SAME scripts that made the report and presentation figures (so the data and the
plotting code are not duplicated). This wrapper only changes how they look for a printed thesis:
  * no title or footnote inside the image (the caption goes under the figure in Word),
  * Times New Roman everywhere (the template's font),
  * no long dashes in any text (thesis style rule),
  * 300 dpi PNG, written to thesis/output/figures/ (the repository's own figure folders are not touched).

Run with the project venv:  sandbox/venv/bin/python3 thesis/build/make_figures.py
"""
import os, re, sys, runpy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.text import Text

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))                  # .../ayesha
SANDBOX = os.path.join(ROOT, 'sandbox')
OUT = os.path.join(ROOT, 'thesis', 'output', 'figures_v1_regenerated')   # v1 style; only alpha and static are copied into figures_v1
os.makedirs(OUT, exist_ok=True)

DASHES = {' — ': ': ', '—': ', ', ' – ': ' to ', '–': ' to ', '--': ' to ',
          'Hungarian off': 'no assignment', 'weight on the mission reward': 'weight on the mission objective',
          'not settled': 'not significant', 'success points': 'percentage points', 'primary question': 'primary hypothesis',
          'Obstacle discs': 'Obstacles', 'obstacle disc': 'obstacle', ' discs': ' obstacles',
          'LiDAR rays': 'LiDAR beams', 'ray range': 'beam range',
          'Drones': 'UAVs', 'drones': 'UAVs', '(drone ': '(UAV ', 'drone with': 'UAV with', 'drone ': 'UAV ', 'drone': 'UAV'}       # one name for the ablation everywhere in the thesis
FONT = 'Times New Roman'


MINUS = re.compile(r'(?<![\w.])-(?=\d)')          # '-5.4' -> '−5.4' (a real minus sign, not a hyphen)
PANEL = re.compile(r'^\([a-z]\)\s*')                # '(a) Stage 2' -> 'Stage 2', as in every other figure


def clean(s):
    for a, b in DASHES.items():
        s = s.replace(a, b)
    return s


# 1) no suptitle, no free figure text (footnotes)
Figure.suptitle = lambda self, *a, **k: None
Figure.text = lambda self, *a, **k: Text(0, 0, '')

# 2) panel titles without long dashes
_set_title = Axes.set_title
def set_title(self, label, *a, **k):
    loc = k.pop('loc', None)
    if a:                                         # set_title(label, fontdict, loc, pad)
        k.setdefault('fontdict', a[0])
        if len(a) > 2:
            k.setdefault('pad', a[2])
    return _set_title(self, clean(str(label)), loc=loc, **k)


Axes.set_title = set_title

# tick labels are created again at draw time from the stored strings, so names are cleaned where text is set
_set_text = Text.set_text
Text.set_text = lambda self, s: _set_text(self, clean(str(s)) if s is not None else s)

# 3) on save: fix every text in the figure, write a 300 dpi PNG into thesis/output/figures
PREFIX = ['']
_savefig = Figure.savefig


def savefig(self, fname, *a, **k):
    name = os.path.splitext(os.path.basename(str(fname)))[0]
    if str(fname).endswith('.svg'):
        return
    axes = [ax for ax in self.axes if ax.get_visible()]
    pass
    for t in self.findobj(Text):
        t.set_text(clean(t.get_text()))
        t.set_fontfamily(FONT)
    k['dpi'] = 300
    k['bbox_inches'] = 'tight'
    k.setdefault('facecolor', 'white')
    path = os.path.join(OUT, PREFIX[0] + name + '.png')
    _savefig(self, path, *a, **k)
    print('  wrote', os.path.relpath(path, ROOT))


Figure.savefig = savefig
plt.savefig = lambda fname, *a, **k: plt.gcf().savefig(fname, *a, **k)

SCRIPTS = [
    ('main_', os.path.join(SANDBOX, 'code/notebooks/v4/03-base-paper-baselines/figures.py')),
    ('p1b_', os.path.join(SANDBOX, 'code/notebooks/v4/02-redesign/figures.py')),
    ('', os.path.join(SANDBOX, 'code/notebooks/v4/04-base-paper-experiments/figures.py')),
    ('', os.path.join(SANDBOX, 'code/notebooks/v4/04-base-paper-experiments/compare_papers.py')),
    ('', os.path.join(SANDBOX, 'presentation/v1/src/make_figures.py')),
]

for prefix, script in SCRIPTS:
    print(os.path.relpath(script, ROOT))
    PREFIX[0] = prefix
    sys.path.insert(0, os.path.dirname(script))
    cwd = os.getcwd()
    os.chdir(os.path.dirname(script))
    try:
        runpy.run_path(script, run_name='__main__')
    finally:
        os.chdir(cwd)
        sys.path.pop(0)
        for m in ('summarize', 'figures', 'deck_lib'):
            sys.modules.pop(m, None)
    plt.close('all')
