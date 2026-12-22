r"""The magic simplex of Bell-diagonal states on $\mathbb{C}^d \otimes \mathbb{C}^d$.

Mixtures of the $d^2$ generalized Bell states obtained by applying the
Weyl–Heisenberg operators to one half of a maximally entangled state. The simplex
contains separable, bound entangled and distillable states, so this is a general
constructor rather than a bound entangled state.

# Definition

With $\omega = e^{2\pi i/d}$ and indices modulo $d$, the Weyl–Heisenberg operators
and Bell states are (Definitions 2.9 and 2.10 of Hiesmayr, Popp and Sutter)

$$
W_{k,l} = \sum_{j=0}^{d-1} \omega^{jk}\,|j\rangle\langle j + l|, \qquad
|\Omega_{k,l}\rangle = (W_{k,l} \otimes \mathbb{1})\,\frac{1}{\sqrt d} \sum_{i=0}^{d-1} |ii\rangle ,
$$

and the magic simplex is the set of their mixtures (Definition 2.11),

$$
\rho = \sum_{k,l} c_{k,l}\,|\Omega_{k,l}\rangle\langle\Omega_{k,l}|, \qquad
c_{k,l} \ge 0, \quad \sum_{k,l} c_{k,l} = 1 .
$$

Every PPT state of the simplex has all $c_{k,l} \le 1/d$, but not every state with
$c_{k,l} \le 1/d$ is PPT.

!!! warning "Not every choice of $c_{k,l}$ gives a bound entangled state"

    A known bound entangled example at $d = 3$ is the one-parameter family of
    Horodecki, Horodecki and Horodecki: $c_{0,0} = 2/7$,
    $c_{k,1} = \alpha/21$ and $c_{k,2} = (5 - \alpha)/21$, which is bound
    entangled for $3 < \alpha \le 4$. A doctest on `magic_simplex` checks
    $\alpha = 3.5$.

# References

- Beatrix C. Hiesmayr, Christopher Popp and Tobias C. Sutter, "Bipartite bound
  entanglement", *Int. J. Quantum Inf.* **23**, 2530003 (2025).
  [arXiv:2406.13491](https://arxiv.org/abs/2406.13491) ·
  [doi:10.1142/S0219749925300037](https://doi.org/10.1142/S0219749925300037)
- Paweł Horodecki, Michał Horodecki and Ryszard Horodecki, "Bound entanglement
  can be activated", *Phys. Rev. Lett.* **82**, 1056–1059 (1999).
  [arXiv:quant-ph/9806058](https://arxiv.org/abs/quant-ph/9806058) ·
  [doi:10.1103/PhysRevLett.82.1056](https://doi.org/10.1103/PhysRevLett.82.1056)
"""

from bound_entangled.utils import ketbra, max_entangled
import numpy as np


def _weyl_heisenberg_operator(d: int, k: int, l: int):
    """https://arxiv.org/pdf/2406.13491 def 2.9"""
    omegas = np.exp(2j * np.pi * np.arange(d) / d)
    j = np.arange(d)
    ret = np.zeros((d, d), dtype=np.complex128)
    ret[j, (j + l) % d] = omegas[(j * k) % d]
    return ret


def _bell_state(d: int, k: int, l: int) -> np.ndarray:
    r"""The bell state \Omega_{k,l} from https://arxiv.org/pdf/2406.13491 def 2.10"""
    bell00 = max_entangled(d)
    w_kl = _weyl_heisenberg_operator(d, k, l)
    return np.kron(w_kl, np.identity(d)) @ bell00


def magic_simplex(d: int, cs: np.ndarray) -> np.ndarray:
    """A state from the magic simplex: a mixture of the d² generalized Bell states.

    Args:
        d: the local dimension.
        cs: the d x d array of mixing probabilities c_kl.

    Returns:
        np.ndarray: the d² x d² density matrix.

    Raises:
        ValueError: if cs has the wrong shape or is not a probability distribution.

    Examples:
        The Horodecki family at alpha = 3.5 is bound entangled:

        >>> from toqito.matrix_props import is_density
        >>> from toqito.state_props import is_ppt, is_separable
        >>> alpha = 3.5
        >>> cs = np.zeros((3, 3))
        >>> cs[0, 0], cs[:, 1], cs[:, 2] = 2 / 7, alpha / 21, (5 - alpha) / 21
        >>> state = magic_simplex(3, cs)
        >>> is_density(state)
        True
        >>> is_ppt(state, dim=[3, 3])
        True
        >>> sep, _ = is_separable(state, dim=[3, 3])
        >>> sep
        False

        The uniform mixture is the maximally mixed state:

        >>> bool(np.allclose(magic_simplex(3, np.full((3, 3), 1 / 9)), np.identity(9) / 9))
        True
    """
    if not cs.shape == (d, d):
        raise ValueError(f"Mixing probabilities cs have the wrong shape {cs.shape}, expected {(d,d)}")
    if not np.isclose(cs.sum(), 1.0):
        raise ValueError(f"Mixing probabilities cs should sum to 1, got {cs.sum()}")
    if not np.all(cs >= 0):
        raise ValueError("Mixing probabilities cs should be non-negative")

    ret: np.ndarray = np.zeros((d * d, d * d), dtype=np.complex128)
    for k in range(d):
        for l in range(d):
            ret += cs[k, l] * ketbra(_bell_state(d, k, l))
    return ret
