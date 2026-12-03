"""Checks that the models reproduce the values reported in the paper.

Run with: pytest -q
The full Monte Carlo cross-check runs in scripts/generate_screening_figure.py; these tests use quadrature only.
"""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from generate_figure import trajectory  # noqa: E402
from generate_screening_figure import either, optimal, review_share, single  # noqa: E402


# Section 4.1: dynamic threshold model -----------------------------------------------------------

def test_low_project_stays_below_gate_and_converges_to_b():
    path = trajectory(0.10, periods=200)
    assert max(path) < 0.35
    assert path[-1] == pytest.approx(0.20, abs=1e-9)


def test_high_project_converges_to_b_plus_gamma():
    assert trajectory(0.40, periods=200)[-1] == pytest.approx(0.60, abs=1e-9)


def test_alternative_route_closes_the_gap():
    assert trajectory(0.10, periods=200, alternative=True)[-1] == pytest.approx(0.60, abs=1e-9)


def test_closed_form_matches_recursion():
    b, gamma, delta = 0.20, 0.40, 0.25
    for t, a in enumerate(trajectory(0.40, periods=20)):
        assert a == pytest.approx(b + gamma + (1 - delta) ** t * (0.40 - b - gamma), abs=1e-12)


# Section 4.2: screening model -------------------------------------------------------------------

def test_headline_false_exclusion_rates():
    assert single(0.3) == pytest.approx(0.5729, abs=5e-4)        # adoption only, about 57%
    assert either(0.3, 0.7) == pytest.approx(0.4296, abs=5e-4)   # either route, about 43%
    assert single(0.7) == pytest.approx(0.3649, abs=5e-4)        # review only, about 36.5%
    assert optimal(0.3, 0.7) == pytest.approx(0.3539, abs=5e-4)  # optimal score, about 35.4%


def test_uninformative_signal_gives_random_admission():
    assert single(0.0) == pytest.approx(0.70, abs=1e-6)


@pytest.mark.parametrize('rr, crossing', [(0.5, 0.644), (0.7, 0.816), (0.9, 0.946)])
def test_crossing_points(rr, crossing):
    root = brentq(lambda rho: either(rho, rr) - single(rho), 0, 0.99)
    assert root == pytest.approx(crossing, abs=1e-3)


@pytest.mark.parametrize('rho', [0.0, 0.3, 0.6, 0.9])
def test_optimal_score_weakly_dominates(rho):
    best = optimal(rho, 0.7)
    assert best <= min(single(rho), single(0.7), either(rho, 0.7)) + 1e-9


# Section 9.1: review workload under the either-route rule ---------------------------------------

def test_review_share_at_headline_point():
    assert review_share(0.3, 0.7) == pytest.approx(0.828, abs=1e-3)


def test_review_share_range_over_grid():
    shares = [review_share(rho, rr) for rho in np.round(np.arange(0.0, 0.951, 0.05), 2) for rr in (0.5, 0.7, 0.9)]
    assert min(shares) == pytest.approx(0.766, abs=1e-3)
    assert max(shares) == pytest.approx(0.837, abs=1e-3)
    assert all(s < 1 for s in shares)
