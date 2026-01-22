from engine.checks import check

# Beispiel: "schwer" mit Vorteil und Bonus +2
result = check("schwer", bonus=2, mode="advantage")

print(result)
print(f"Wurf: {result.roll.die_1}" + (f", {result.roll.die_2}" if result.roll.die_2 else ""))
print(f"Nat: {result.roll.nat}, Bonus: {result.bonus}, Final: {result.final_total}, DC: {result.dc}, Outcome: {result.outcome}")