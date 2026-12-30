"""Arithmetic behind the January comparison sheet (FINDING-621).

python3 -I january.py

Figures in $M from each company's results releases; the finding names them.
"""


def show(label: str, *numbers: float) -> None:
    print(label, ", ".join(f"{n:,.1f}" for n in numbers))


# AZZ: revised range for the year to February 2027, less two quarters reported.
done, before = 448.5 + 486.9, 425.7 + 385.1
show(
    "AZZ second-half growth asked for, %",
    *(100 * ((year - done) / before - 1) for year in (1825.0, 1875.0)),
)

# Helen of Troy: beauty and wellness, year to February 2027.
year_before = 917.0 / (1 - 0.038)
first_half = 207.2 + 213.0
rest_before = year_before - (207.2 - 13.5) - 223.1
show("HELE quarter at the 5 % mark", 283.2 * 0.95)
show(
    "HELE second-half growth the range implies, %",
    *(100 * ((year - first_half) / rest_before - 1) for year in (917.0, 946.0)),
)

# Simply Good Foods: year to August 2027.
quarter, whole = 340.2, 1356.5
show("SMPL first quarter forecast", quarter * 0.78, quarter * 0.81)
rest = whole * 0.83 - quarter * (1 - 0.205)
show("SMPL rest of year at the 17 % mark, %", 100 * (rest / (whole - quarter) - 1))

# Neogen: adjusted EBITDA for the year to May 2027, one quarter reported.
show("NEOG left per quarter for 170 and 182", (170 - 41.6) / 3, (182 - 41.6) / 3)
show("NEOG the same three quarters a year before, average", (177.8 - 35.5) / 3)
