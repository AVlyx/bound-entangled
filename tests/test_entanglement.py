"""Entanglement checks for states that toqito's is_separable misjudges.

is_separable applies "PPT and rank <= max(dA, dB) implies separable" with the full
local dimensions, while the theorem needs the dimensions of the local supports.
The states below are supported on smaller local spaces, so they are certified here
with the realignment and range criteria instead."""

from functools import reduce

import numpy as np
import pytest

from bound_entangled.cm_otimes_cn import gen_tiles2
from bound_entangled.multipartite import quasi_ds
from bound_entangled.utils import is_ppt, partial_transpose


def realignment_norm(rho, m, n):
    """At most 1 for every separable state (CCNR criterion)."""
    return np.linalg.norm(rho.reshape(m, n, m, n).transpose(0, 2, 1, 3).reshape(m * m, n * n), "nuc")


@pytest.mark.parametrize("n", [4, 5, 6, 7])
def test_gen_tiles2_m3_is_bound_entangled(n):
    rho = gen_tiles2((3, n))
    assert is_ppt(rho, [3, n])
    assert realignment_norm(rho, 3, n) > 1 + 1e-3


def min_kernel_weight(n, z, sigma):
    """Range criterion for quasi_ds across the balanced cut.

    The state is symmetric, so the product vectors in its range are all of the form
    e^(x)n. If it were separable across k|n-k, then for some e the vector
    conj(e)^(x)k (x) e^(x)(n-k) would lie in the range of the partial transpose over
    the first k qubits. Returns the smallest weight such a vector has in the kernel,
    over a grid of qubit states e (spacing 3 degrees in theta and 6 in phi).
    """
    k = n // 2
    # partial_transpose acts on the second system; transposing the first instead
    # only conjugates the matrix, hence the conj on the last n - k factors.
    pt = partial_transpose(quasi_ds(n, z, sigma), [2**k, 2 ** (n - k)])
    w, v = np.linalg.eigh(pt)
    kernel = v[:, w < 1e-10]
    weights = []
    for theta in np.linspace(0, np.pi, 61):
        for phi in np.linspace(0, 2 * np.pi, 61):
            e = np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])
            vec = reduce(np.kron, [e] * k + [e.conj()] * (n - k))
            weights.append(np.linalg.norm(kernel.conj().T @ vec) ** 2)
    return min(weights)


@pytest.mark.parametrize("n, z, sigma", [(5, 1.0, 1), (5, 1.0, -1), (5, 0.2, 1), (5, 5.0, 1), (7, 1.0, 1)])
def test_quasi_ds_is_entangled(n, z, sigma):
    """Entangled across the balanced cut, hence not fully separable, hence (being
    symmetric) entangled across every cut."""
    rho = quasi_ds(n, z, sigma)
    for k in range(1, n):
        assert is_ppt(rho, [2**k, 2 ** (n - k)])
    assert min_kernel_weight(n, z, sigma) > 1e-4
