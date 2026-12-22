"""Parameters that do not give a density matrix must be rejected, not returned."""

import numpy as np
import pytest

from bound_entangled.c3_otimes_c3 import steering_state
from bound_entangled.cd_otimes_cd import magic_simplex, yu_oh


@pytest.mark.parametrize("m1, m2", [(0.6, 0.6), (-0.1, 0.5), (1.0, 0.5)])
def test_steering_state_rejects(m1, m2):
    with pytest.raises(ValueError):
        steering_state(m1, m2)


@pytest.mark.parametrize("m1, m2", [(0, 0), (1, 0), (0, 1), (1 / np.sqrt(3), 1 / np.sqrt(3)), (1 / 60, 0.3)])
def test_steering_state_accepts(m1, m2):
    assert np.linalg.eigvalsh(steering_state(m1, m2)).min() > -1e-10


@pytest.mark.parametrize("x, y", [(0.5, -0.1), (0.8, 0.6), (-0.6, -0.8), (0.9, 0.9)])
def test_yu_oh_rejects(x, y):
    with pytest.raises(ValueError, match="Invalid input"):
        yu_oh(full_dim=3, x=x, y=y)


@pytest.mark.parametrize("cs", [np.ones((3, 3)), np.ones((2, 2)) / 4, np.diag([1.5, -0.5, 0])])
def test_magic_simplex_rejects(cs):
    with pytest.raises(ValueError, match="Mixing probabilities"):
        magic_simplex(3, cs)
