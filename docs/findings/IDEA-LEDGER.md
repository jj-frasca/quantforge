# Idea ledger

Every idea fixed in advance, with what happened to it. Built by `scripts/idea_ledger.py` from the saved results; do not edit by hand.

Each batch is screened on 1931 to 1999. At most five ideas go on to one test on data from 2000. The screen needs a p-value of 0.01 or less, and the later test needs 0.05 after adjusting for the number of ideas tested there.

| Batch | Ideas | Settings | Met the screen's limit | Leads |
|---|---|---|---|---|
| [Industry rotation](../adr/ADR-499-industry-hypothesis-batch.md) | 28 | 46 | 8 | 0 |
| [Market timing and sizing](../adr/ADR-500-market-timing-batch.md) | 23 | 31 | 0 | 0 |

## Industry rotation

| Idea | Why it might work | Settings | Screen p | Later p, adjusted | Outcome |
|---|---|---|---|---|---|
| momentum | News about an industry reaches prices slowly. | 4 | 0.0003 | 0.34 | Failed on later data |
| long reversal | Investors overreact to several years of good or bad results. | 2 | 0.1671 |  | Rejected |
| low volatility | Investors who cannot borrow overpay for risky industries. | 3 | 0.8177 |  | Rejected |
| low beta | The same limit on borrowing, measured against the market. | 2 | 0.7904 |  | Rejected |
| residual momentum | Industry news is clearer once market moves are taken out. | 2 | 0.0001 | 0.23 | Failed on later data |
| same month | Yearly patterns in demand and money flows repeat. | 3 | 0.0075 |  | Met the limit, no place left |
| acceleration | Improving trends attract buyers before long trends do. | 1 | 0.9960 |  | Rejected |
| low skewness | Investors overpay for industries that look like lottery tickets. | 1 | 0.7469 |  | Rejected |
| low best month | One spectacular month attracts late buyers. | 1 | 0.9974 |  | Rejected |
| near high | Investors hesitate to pay a record price, so good news is priced late. | 2 | 0.0217 |  | Rejected |
| deep drawdown | Forced sellers push fallen industries too low. | 1 | 0.9220 |  | Rejected |
| steady gains | Small steady gains draw less notice than one jump. | 1 | 0.0032 | 0.92 | Failed on later data |
| smooth momentum | The same, weighing gains against their variation. | 1 | 0.0001 | 0.45 | Failed on later data |
| low own risk | Industry-specific risk draws optimistic buyers. | 2 | 0.9444 |  | Rejected |
| low downside beta | Industries that hold up in falls lose less to recover from. | 1 | 0.5540 |  | Rejected |
| low coskewness | Industries that do badly in turbulent markets must pay more. | 1 | 0.1064 |  | Rejected |
| low correlation | Industries that move alone get less attention from index traders. | 2 | 0.1491 |  | Rejected |
| market spillover | Some industries react to market news a month late. | 2 | 0.0497 |  | Rejected |
| dispersed momentum | Trends carry more news when industries move apart. | 1 | 0.2299 |  | Rejected |
| up market momentum | Trend followers are overconfident after rising markets. | 1 | 0.0002 | 0.15 | Failed on later data |
| calm market momentum | Trends break in turbulent markets. | 1 | 0.0056 |  | Met the limit, no place left |
| few entrants | Profits last where few new companies arrive. | 2 | 0.0940 |  | Rejected |
| low issuance | Industries that raise much new capital later earn less on it. | 3 | 0.0303 |  | Rejected |
| shrinking share | Money chases industries whose share of the market has grown. | 1 | 0.4932 |  | Rejected |
| small firms lead | Small companies in an industry can show its news first. | 2 | 0.9628 |  | Rejected |
| small average size | Industries of small companies are followed less. | 1 | 0.1876 |  | Rejected |
| combined momentum | Trends that agree over several spans are more reliable. | 1 | 0.0068 |  | Met the limit, no place left |
| calm winners | Trends in calm industries are less likely to be noise. | 1 | 0.0256 |  | Rejected |

## Market timing and sizing

| Idea | Why it might work | Settings | Screen p | Later p, adjusted | Outcome |
|---|---|---|---|---|---|
| above average | Falls and rises last, because investors react slowly. | 3 | 0.3353 |  | Rejected |
| beats bills | The same idea, measured against the bill rate. | 2 | 0.2041 |  | Rejected |
| trend vote | Several trend lengths together are less fragile than one. | 1 | 0.2761 |  | Rejected |
| steady risk | Risk is easier to forecast than return, so hold less when it is high. | 3 | 0.1968 |  | Rejected |
| steady variance | The same, reacting more strongly. | 2 | 0.3801 |  | Rejected |
| steady downside | Only the falls count as risk. | 1 | 0.3008 |  | Rejected |
| calming | Markets recover when recent swings shrink. | 1 | 0.9931 |  | Rejected |
| shock exit | One extreme day is often followed by more. | 1 | 0.9709 |  | Rejected |
| fall exit | Selling after a 10 % fall avoids the worst falls. | 1 | 0.2549 |  | Rejected |
| fall buy | Buying after a 20 % fall earns more from fear. | 1 | 0.9879 |  | Rejected |
| long run value | Several poor years make shares cheap. | 2 | 0.6897 |  | Rejected |
| breadth | A rise shared by many industries is healthier. | 2 | 0.1365 |  | Rejected |
| low dispersion | Industries drift apart when conditions worsen. | 1 | 0.8101 |  | Rejected |
| high correlation | Investors demand more when everything moves together. | 1 | 0.6626 |  | Rejected |
| credit easing | Cheaper credit for weaker companies helps profits. | 1 | 0.6031 |  | Rejected |
| credit fear | Investors demand more when credit is feared. | 1 | 0.9899 |  | Rejected |
| yield curve | Short rates above long rates often come before recessions. | 1 | 0.1282 |  | Rejected |
| falling bills | Falling short rates support share prices. | 1 | 0.2654 |  | Rejected |
| jobs and trend | Falls are deep only when the economy is weakening. | 1 | 0.3752 |  | Rejected |
| winter | Shares have earned most between November and April. | 1 | 0.2119 |  | Rejected |
| january | January is said to set the tone for the year. | 1 | 0.0230 |  | Rejected |
| election cycle | The year before a US election is said to be the best. | 1 | 0.2154 |  | Rejected |
| calm trend | Trend decides whether to hold, and risk decides how much. | 1 | 0.5036 |  | Rejected |
