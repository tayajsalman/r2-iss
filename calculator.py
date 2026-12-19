"""Published ISS (Greipp 2005) and R2-ISS (D'Agostino 2022) scoring."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class CalculatorResults:
    iss_stage: str
    iss_points: float
    ldh_points: float
    cytogenetic_points: float
    total_points: float
    r2_iss_stage: str
    breakdown_messages: tuple[str, ...]


def calculate_iss_stage(b2m: float, albumin: float) -> tuple[str, float]:
    if not all(isfinite(value) and value >= 0 for value in (b2m, albumin)):
        raise ValueError("Enter nonnegative, finite β2M and albumin results.")
    if b2m >= 5.5:
        return "III", 1.5
    if b2m < 3.5 and albumin >= 3.5:
        return "I", 0.0
    return "II", 1.0


def calculate_ldh_points(ldh: float, ldh_uln: float) -> float:
    if not (isfinite(ldh) and ldh >= 0 and isfinite(ldh_uln) and ldh_uln > 0):
        raise ValueError("Enter a valid LDH result and a positive lab upper limit.")
    return 1.0 if ldh > ldh_uln else 0.0


def determine_r2_iss_stage(points: float) -> str:
    if points == 0:
        return "R2-ISS I (Low Risk)"
    if points in (0.5, 1.0):
        return "R2-ISS II (Low-Intermediate Risk)"
    if points in (1.5, 2.0, 2.5):
        return "R2-ISS III (Intermediate-High Risk)"
    if points in (3.0, 3.5, 4.0, 4.5, 5.0):
        return "R2-ISS IV (High Risk)"
    raise ValueError("Invalid R2-ISS point total.")


def calculate_r2_iss(
    b2m: float, albumin: float, ldh: float, ldh_uln: float,
    del17p: bool, t414: bool, gain1q: bool,
) -> CalculatorResults:
    if any(value is None for value in (b2m, albumin, ldh, ldh_uln)):
        raise ValueError("Enter all required lab results.")
    if not all(type(flag) is bool for flag in (del17p, t414, gain1q)):
        raise ValueError("All three cytogenetic results must be known.")
    iss_stage, iss_points = calculate_iss_stage(b2m, albumin)
    ldh_points = calculate_ldh_points(ldh, ldh_uln)
    cytogenetics = ((del17p, "del(17p)", 1.0), (t414, "t(4;14)", 1.0),
                    (gain1q, "1q gain or amplification (1q+)", 0.5))
    cytogenetic_points = sum(points for present, _, points in cytogenetics if present)
    total = iss_points + ldh_points + cytogenetic_points
    relation = "above" if ldh_points else "at or below"
    breakdown = (
        f"ISS Stage {iss_stage}: {iss_points:g} points",
        f"LDH {relation} the lab upper limit: {ldh_points:g} points",
        *(f"{name}: {points if present else 0:g} points"
          for present, name, points in cytogenetics),
    )
    return CalculatorResults(iss_stage, iss_points, ldh_points, cytogenetic_points,
                             total, determine_r2_iss_stage(total), breakdown)
