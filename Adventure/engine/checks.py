from dataclasses import dataclass
from typing import Literal, Dict

from engine.dice import roll_d20, Rollmode, RollResult


Difficulty = Literal["trivial", "leicht", "normal", "schwer", "sehr_schwer", "extrem", "aussichtslos"]

DC_TABLE: Dict[Difficulty, int] = {
    "trivial": 8,
    "leicht": 10,
    "normal": 12,
    "schwer": 15,
    "sehr_schwer": 17,
    "extrem": 18,
    "aussichtslos": 19,
}

Outcome = Literal["success", "partial", "fail"]


@dataclass(frozen=True)
class CheckResult:
    outcome: Outcome
    dc: int
    final_total: int
    bonus: int
    roll: RollResult
    reason: str


def _clamp_bonus(bonus: int, min_val: int = -4, max_val: int = 4) -> int:
    """
    Narrativ-Design: Bonus/Malus bleibt klein.
    """
    return max(min_val, min(max_val, bonus))


def check(
    difficulty: Difficulty,
    bonus: int = 0,
    mode: Rollmode = None,
    allow_partial: bool = True,
) -> CheckResult:
    """
    Führt eine Probe durch:
    - difficulty: "trivial" | "leicht" | "normal" | "schwer" | "sehr_schwer" | "extrem" | "aussichtslos"
    - bonus: wird auf [-4..+4] geklemmt
    - mode: Vorteil/Nachteil
    - allow_partial: Teil-Erfolg aktivieren

    Regeln:
    - Nat 20 => success (kritisch)
    - Nat 1  => fail (kritisch)
    - Erfolg: final_total >= DC
    - Teil-Erfolg: wenn allow_partial und (DC-2) <= final_total < DC
    """
    dc = DC_TABLE[difficulty]
    b = _clamp_bonus(bonus)

    roll = roll_d20(mode=mode)

    final_total = roll.total + b

    if roll.is_crit_success:
        return CheckResult("success", dc, final_total, b, roll, "Crit Success (nat 20)")

    if roll.is_crit_fail:
        return CheckResult("fail", dc, final_total, b, roll, "Crit Fail (nat 1)")

    if final_total >= dc:
        return CheckResult("success", dc, final_total, b, roll, "Erfolg")

    if allow_partial and final_total >= (dc - 2):
        return CheckResult("partial", dc, final_total, b, roll, "Teil-Erfolg (mit Konsequenz)")

    return CheckResult("fail", dc, final_total, b, roll, "Fehlschlag")
