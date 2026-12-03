"""Gaussian screening model (Section 4.2 and 9.1): deterministic quadrature and an independent Monte Carlo check.

Writes figures/screening.pdf, results/screening_results.csv and results/validation.log.
Run from anywhere: python scripts/generate_screening_figure.py
"""
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import norm
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FIGURES, RESULTS = ROOT/'figures', ROOT/'results'
LOG = []


def log(msg):
    print(msg)
    LOG.append(msg)

SEED, N = 20261201, 1_000_000
ALPHA = SHARE = 0.30
RHOS = np.round(np.arange(0.0, 0.951, 0.05), 2)
REVIEW = (0.5, 0.7, 0.9)
Z_A, Z_S = norm.isf(ALPHA), norm.isf(SHARE)


def single(rho):
    sd = np.sqrt(1-rho*rho)
    return 1-quad(lambda q: norm.pdf(q)*norm.sf((Z_A-rho*q)/sd), Z_S, np.inf, epsabs=1e-10)[0]/SHARE


def either_cut(rho, rr):
    """Common cut-off c for the either-route rule, and the miss function it uses."""
    sx, sr = np.sqrt(1-rho*rho), np.sqrt(1-rr*rr)
    def miss(q, c):
        return norm.cdf((c-rho*q)/sx)*norm.cdf((c-rr*q)/sr)
    c = brentq(lambda c: quad(lambda q: norm.pdf(q)*miss(q,c), -np.inf, np.inf, epsabs=1e-10)[0]-(1-ALPHA), -8, 8, xtol=1e-11)
    return c, miss


def either(rho, rr):
    c, miss = either_cut(rho, rr)
    return quad(lambda q: norm.pdf(q)*miss(q,c), Z_S, np.inf, epsabs=1e-10)[0]/SHARE


def review_share(rho, rr):
    """Share of submissions needing a reviewer assessment under the either-route rule.
    Projects with X > c are admitted on adoption alone, so only those with X <= c need R."""
    c, _ = either_cut(rho, rr)
    return norm.cdf(c)


def optimal(rho, rr):
    var = 1/(1+rho*rho/(1-rho*rho)+rr*rr/(1-rr*rr))
    return single(np.sqrt(1-var))


def results():
    rows=[]
    for rho in RHOS:
        row={'rho':rho,'adoption':single(rho),'review_0.7':single(.7),'optimal_0.7':optimal(rho,.7)}
        for rr in REVIEW:
            row[f'either_{rr}']=either(rho,rr)
        for rr in REVIEW:
            row[f'review_share_{rr}']=review_share(rho,rr)
        assert row['optimal_0.7'] <= min(row['adoption'],row['review_0.7'],row['either_0.7'])+1e-9
        rows.append(row)
    return rows


def check_mc(rows):
    q,v,e=np.random.default_rng(SEED).standard_normal((3,N))
    valuable=q>np.quantile(q,1-SHARE)
    def signal(rho, noise): return rho*q+np.sqrt(1-rho*rho)*noise
    def fer(score): return 1-(score[valuable]>np.quantile(score,1-ALPHA)).mean()
    errs=[]
    for row in rows:
        rho=row['rho']; x=signal(rho,v)
        errs.append(abs(fer(x)-row['adoption']))
        for rr in REVIEW:
            r=signal(rr,e)
            errs.append(abs(fer(np.maximum(x,r))-row[f'either_{rr}']))
        r=signal(.7,e)
        errs.append(abs(fer(r)-row['review_0.7']))
        errs.append(abs(fer(rho*x/(1-rho*rho)+.7*r/(1-.7**2))-row['optimal_0.7']))
    log(f'Maximum absolute MC--quadrature discrepancy: {max(errs):.6f}')
    assert max(errs)<.005


if __name__=='__main__':
    FIGURES.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
    rows=results(); check_mc(rows)
    with (RESULTS/'screening_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader()
        w.writerows([{k:f'{float(v):.10f}' for k,v in r.items()} for r in rows])  # rounded so results are stable across platforms
    for rr in REVIEW:
        d=lambda rho:either(rho,rr)-single(rho)
        log(f'Reviewer correlation {rr}: crossing {brentq(d,0,.99):.6f}')
    log('rho=0.30: '+', '.join(f'{k}={float(v):.6f}' for k,v in rows[6].items()))
    shares=[r[f'review_share_{rr}'] for r in rows for rr in REVIEW]
    log(f'Either-route review share across grid: {min(shares):.3f} to {max(shares):.3f}')
    (RESULTS/'validation.log').write_text('\n'.join(LOG)+'\n')
    fig,axes=plt.subplots(1,2,figsize=(9.2,4.1),sharey=True)
    def line(ax,key,**kw): ax.plot(RHOS,[r[key] for r in rows],**kw)
    for ax in axes:
        line(ax,'adoption',color='#A34F2E',lw=2.2,label='Adoption only')
        ax.set(xlim=(0,.95),ylim=(0,.75),xlabel=r'Adoption–quality correlation ($\rho$)')
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y,_:f'{y:.0%}'))
        ax.spines[['top','right']].set_visible(False); ax.grid(axis='y',alpha=.17)
    styles=[('#7A9690',':'),('#26796C','--'),('#123F38','-')]
    for rr,(c,ls) in zip(REVIEW,styles):
        line(axes[0],f'either_{rr}',color=c,ls=ls,lw=2,label=rf'Either route, $\rho_r={rr}$')
    line(axes[1],'either_0.7',color='#26796C',ls='--',lw=2,label='Either route')
    line(axes[1],'review_0.7',color='#655B86',ls=':',lw=2,label='Review only')
    line(axes[1],'optimal_0.7',color='#214A73',lw=2,label='Optimal combination')
    axes[0].set_ylabel('Valuable projects excluded'); axes[0].set_title('A. Either-route comparisons',fontsize=11)
    axes[1].set_title(r'B. Benchmarks ($\rho_r=0.7$)',fontsize=11)
    for ax in axes: ax.legend(loc='lower left',fontsize=8,frameon=False)
    fig.tight_layout(); fig.savefig(FIGURES/'screening.pdf',bbox_inches='tight')
