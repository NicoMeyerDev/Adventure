from dataclasses import dataclass
import random
from typing import Literal, Optional

Rollmode= Optional[Literal["advantage", "disadvantage"]]

@dataclass(frozen=True)
class RollResult:
    die_1: int
    die_2:Optional[int]
    total: int
    nat:int
    mode: Rollmode
    is_crit_success: bool
    is_crit_fail: bool

def roll_d20(mode: Rollmode= None) -> RollResult:
    """
    Rollt einen W20.
    - mode= None: normal
    - mode= "advantage": 2x Würfeln, höheres zählt
    - mode="disadvantage": 2x Würfeln niedrigeres zählt
    Kritisch
    - nat 20 = krit erfolgreich
    - nat 1 = krit fehlgeschlagen
    """
    d1 = random.randint(1, 20)
    d2 = None

    if mode in ("advantage", "disadvantage"):
        d2 = random.randint(1, 20)
        nat = max(d1, d2) if mode == "advantage" else min(d1, d2)

    else:
        nat = d1

    is_crit_success = (nat == 20)
    is_crit_fail = (nat == 1)

    #total = nat (Boni kommen in checks.py)
    return RollResult(
        die_1 = d1,
        die_2 = d2,
        total = nat,
        nat = nat,
        mode = mode,
        is_crit_success = is_crit_success,
        is_crit_fail = is_crit_fail
    )