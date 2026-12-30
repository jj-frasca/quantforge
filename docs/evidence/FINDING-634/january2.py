"""Arithmetic behind the second January comparison sheet (FINDING-634).

python3 -I january2.py

Figures in $M unless named, from each company's results releases; the finding names them.
"""


def show(label: str, *numbers: float) -> None:
    print(label, ", ".join(f"{n:,.2f}" for n in numbers))


# Phoenix Education: year to August 2027 against $1,017.0M; first quarter a year ago $262.0M.
growth = [100 * (year / 1017.0 - 1) for year in (970.0, 1000.0)]
show("PXED forecast growth, %", *growth)
show("PXED first quarter at that growth", *(262.0 * (1 + g / 100) for g in growth))
show("PXED year at the 5 % mark", 1017.0 * 0.95)

# SLM: 2026 write-offs, three quarters reported; loans in repayment at the end of September.
done, loans = 89.0 + 113.0 + 90.4, 16043.4
left = [year - done for year in (400.0, 420.0)]
show("SLM fourth quarter the forecast implies", *left)
show("SLM as a yearly share of loans, %", *(400 * x / loans for x in left))
show(
    "SLM second and third quarter on the same loans, %",
    400 * 113 / loans,
    400 * 90.4 / loans,
)
show("SLM quarter at the 2.8 % mark", 0.028 * loans / 4)

# ManpowerGroup: gross margin of the quarter to September 2026.
show("MAN gross margin, %", 100 * 767.3 / 4840.0)

# Concentrix: quarter to November against $2,552.9M, in dollars.
show("CNXC growth in dollars, %", *(100 * (q / 2552.9 - 1) for q in (2410.0, 2460.0)))

# Vail: visits needed to return to the winter before last after a fall of 20 %.
show("MTN rise that only undoes last year's fall, %", 100 * (1 / 0.80 - 1))

# Polaris: earnings a share, 2026.
past = 0.13 + 1.97 + 1.08
show("PII fourth quarter the forecast implies, $", 3.50 - past, 3.60 - past)
show("PII year without tariff refunds, $", 3.50 - 1.09, 3.60 - 1.09)
