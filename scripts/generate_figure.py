"""Dynamic threshold model (Section 4.1): writes figures/feedback.pdf. No empirical data.

Run from anywhere: python scripts/generate_figure.py
"""
from pathlib import Path
import matplotlib.pyplot as plt

def trajectory(a0, b=.20, gamma=.40, delta=.25, tau=.35, periods=20, alternative=False):
    a, p = a0, False
    out = [a]
    for t in range(periods):
        p = p or a >= tau or (alternative and t == 0)
        a = (1-delta)*a + delta*(b+gamma*p)
        out.append(a)
    return out

if __name__ == '__main__':
    fig, ax = plt.subplots(figsize=(7.2, 3.65))
    ax.plot(trajectory(.10), label='Low initial adoption: rigid gate', color='#A34F2E', lw=2.2)
    ax.plot(trajectory(.40), label='High initial adoption: rigid gate', color='#214A73', lw=2.2)
    ax.plot(trajectory(.10, alternative=True), label='Low initial adoption: alternative route', color='#26796C', lw=2.2, ls='--')
    ax.axhline(.35, color='0.45', ls=':', lw=1.3, label='Adoption threshold')
    ax.set(xlabel='Decision period', ylabel='Normalised adoption level', xlim=(0,20), ylim=(0,.68))
    ax.set_xticks(range(0,21,4)); ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y', alpha=.17); ax.legend(loc='lower right', fontsize=8, frameon=False)
    fig.tight_layout(); out = Path(__file__).resolve().parent.parent/'figures'; out.mkdir(exist_ok=True)
    fig.savefig(out/'feedback.pdf', bbox_inches='tight')
