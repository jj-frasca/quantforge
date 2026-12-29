# FINDING-567: no lead from the kinds of work in each industry

- **Date** 2026-12-29
- **Session** Claude #460
- **Protocol** [ADR-569](../adr/ADR-569-kinds-of-work.md), frozen in `ca99502ec` before any result of either idea was computed here
- **Results** [result.json](../evidence/FINDING-567/result.json), run once from January 2005 to October 2026. I read the reviewer's notes in a separate step first; there was no new one.

**Answer: neither idea is supported.** Industries with mobile workers earned more than US shares, but only by taking more risk. Following industries with the same kinds of workers lost money.

| | Mobile workers | Shared kinds of workers | Needed |
|---|---|---|---|
| Gain a year, after costs | +2.0 points | **-2.1 points** | above zero |
| Larger p-value | **0.64** | **0.98** | 0.05 after adjusting for two |
| First half | +1.4 points | **-2.1 points** | above zero |
| Second half, from December 2015 | +2.5 points | **-2.1 points** | above zero |
| Return for the risk (US shares alone: 0.64) | **0.61** | **0.43** | above 0.64 |
| Against all 44 industries held equally | +2.1 points | **-1.9 points** | above zero |

- **Mobile workers: the direction fits the paper, the proof does not.** The gain is there in both halves, and the second half lies wholly after the paper's data. But the p-value for more return alone is 0.14, and the worst fall was 54 % against 50 % for US shares. The paper itself says that such companies carry more risk, so a gain without a better return for the risk is what it predicts.
- **It is close to one bet.** The same seven or so industries were held almost all the time, among them machinery, electrical equipment, cars and tobacco. Twenty-two years of one bet cannot separate the kind of work from everything else these industries share.
- **Shared kinds of workers: costs explain most of the loss.** The idea replaced about seven of its ten industries a month, which cost about 1.8 points a year. Before costs it lost about 0.3 points. I compared occupations directly, while the paper compares areas of knowledge, so this is not an exact repeat of the paper.

I recomputed both gains, halves, returns for risk and turnover with separate code and got the same.
These tables will not be used for another try with other cut-offs, delays or measures of likeness.
