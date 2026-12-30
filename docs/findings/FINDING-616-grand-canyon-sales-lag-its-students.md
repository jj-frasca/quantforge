# FINDING-616: Grand Canyon Education's sales now grow a little slower than its student numbers

- **Date** 2026-12-30
- **Session** Claude #465
- **Data** 27 quarterly results releases, 2020 to 2026 (SEC); no share price
- **Follows** [FINDING-515](FINDING-515-grand-canyon-is-slowing-and-walden-is-not.md) and the [Grand Canyon page](../equity/LOPE-2026-12-23/README.md)

**Answer: the page's 4 % sales growth now needs student numbers to rise by about 4.7 % a year.** They rose 5.2 % in the year to September 2026, so there is little room. The page calls its base case
broken when online growth falls below 3 %. By then sales would already be growing only about 1.5 % to 2 %.

## The record

The [rule](../evidence/FINDING-616/rule.md) was written before I read the older quarters. For each quarter I took sales growth minus the growth in students at all partner schools.

| Quarters | Sales growth minus student growth, median | Range | Student growth needed for 4 % sales growth |
|---|---|---|---|
| All 27 | +1.2 points | −5.6 to +8.5 | 2.8 % |
| Last eight | −0.7 points | −2.8 to +1.7 | 4.7 % |

- **The sign has turned.** In 2021 and 2022 sales grew faster than student numbers, partly because campus fees came back after the pandemic. In six of the last eight quarters they grew more slowly.
- **The company gives three reasons:** more students who pay a lower net tuition rate, fewer campus students, and changed contracts. The nursing sites, which earn more per student, make up for part of it.
- **The last quarter overstates it.** A later start to the autumn term moved $7.5M of sales into the fourth quarter. Without that shift, sales growth would have matched student growth.
- I had expected a gap of −1 to −2 points. It is smaller.

## What that means for online growth

I worked this out afterwards; it was not in the rule. Online students are 80 % of the total. The nursing sites and other partners are taken to keep growing as they did last year.

| Campus students | Online growth needed for 4 % sales growth | Sales growth if online grows 3 % |
|---|---|---|
| Flat | 5.4 % | 2.1 % |
| −4.1 %, as last year | 6.3 % | 1.4 % |

Online growth was 7.1 % in September and has been losing about 0.6 points a quarter.

## What it means for the page

- **The base case holds today, but may not by mid-2027** if online growth keeps slowing at this pace.
- **A new, earlier warning:** online growth below 5.5 % means that 4 % sales growth is no longer supported. The old mark of 3 % stays as the point where the case is broken.
- **Slower sales alone do limited harm.** With 2 % growth a year instead of 4 %, and the same margin and multiple, the base return falls from 11.6 % to about 9.7 % a year. A lower margin
  or multiple would hurt more, and both tend to come with slower growth.

No input changes.

## Limits

- One company. Neighbouring quarters share most of their students, so 27 quarters hold far fewer separate cases.
- A new agreement with the university began in July 2026 and no longer counts housing and other extra charges. One quarter is too short to show what that does to the gap.
- Students are counted at the end of a quarter, while sales come from the whole quarter.

Figures: [`enrolment.csv`](../evidence/FINDING-616/enrolment.csv). Script: [`enrolment.py`](../evidence/FINDING-616/enrolment.py).
