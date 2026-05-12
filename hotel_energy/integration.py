"""Link demand intensity (ADR distribution) to base HVAC loads — policy layer."""

from __future__ import annotations

import numpy as np


def adr_to_intensity(pred_adr: float, adr_sorted_reference: np.ndarray) -> float:
    """Empirical CDF of training ADR → [0,1] demand intensity."""
    if adr_sorted_reference.size == 0:
        return 0.5
    idx = np.searchsorted(adr_sorted_reference, pred_adr, side="right")
    return float(np.clip(idx / adr_sorted_reference.size, 0.0, 1.0))


def policy_multiplier(
    intensity: float,
    floor: float = 0.38,
    ceiling: float = 1.12,
    gamma: float = 1.15,
) -> float:
    """
    Nonlinear occupancy-style scaling: marginal load tapers at very high demand.
    Documented in README.md / report (not a raw linear multiply).
    """
    t = float(np.clip(intensity, 0.0, 1.0))
    shaped = t**gamma
    return float(floor + (ceiling - floor) * shaped)


def combine_energy(
    heating: float,
    cooling: float,
    intensity: float,
    floor: float = 0.38,
    ceiling: float = 1.12,
    gamma: float = 1.15,
) -> tuple[float, float, float]:
    m = policy_multiplier(intensity, floor=floor, ceiling=ceiling, gamma=gamma)
    return heating * m, cooling * m, m
