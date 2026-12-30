# FINDING-641: tax kept abroad on dividends

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** the latest annual reports of 16 companies with a page, Ituran's notice of 30 December 2026 and the [tax treaty between the US and Israel](https://www.irs.gov/pub/irs-trty/israel.pdf);
  no share price was looked up

**Answer: it costs an American holder of Ituran about 0.8 points a year, and of Open Text about 0.7.** Both countries keep part of each dividend before it reaches the
holder. No page said so. For the other foreign companies I could check, the cost is small or nothing.

| Company | Kept abroad | Dividend a year | Lost a share a year | Base return on the page | After that tax |
|---|---|---|---|---|---|
| [Ituran](../equity/ITRN-2026-12-24/README.md) (Israel) | 25 % | $2.00 | $0.50 | +8.5 % | **+7.7 %** |
| [Open Text](../equity/OTEX-2026-12-23/README.md) (Canada) | 15 % with the treaty | $1.12 | $0.17 | +9.0 % | **+8.3 %** |
| the same, without proof of US residence | 25 % | $1.12 | $0.28 | +9.0 % | +7.9 % |
| [Logitech](../equity/LOGI-2026-12-23/README.md) (Switzerland) | 35 %, of which 20 points can be claimed back | $1.68 | $0.25 | +6.7 % | +6.4 % |
| the same, without a claim | 35 % | $1.68 | $0.59 | +6.7 % | +6.1 % |
| [Orion](../equity/OEC-2026-12-24/README.md) (Luxembourg) | 15 % | $0.08 | $0.01 | +46.1 % | +45.9 % |

## Ituran's notice does not help an ordinary American holder

- The notice says some holders may get part of the tax back for the dividend of 6 January 2027. They must apply by 8 February 2027.
- The refund goes down to the rate in the holder's treaty. For Americans that is 25 %, the same as the normal rate. Only a US company that owns 10 % or more gets a lower one.
- Part of the dividend may be taxed at 20 % instead. Then the loss is $0.40 a share a year on that part.

## Where nothing is kept

The annual reports of Danaos, Amdocs, Signet and Sensata say that their home country keeps no tax from dividends to ordinary foreign holders. Vipshop's says the same of the Cayman Islands,
but warns that China could ask for 10 %.

## Limits

- **An American may get some of it back.** US tax on the same dividend can be reduced by the tax paid abroad. Ituran says it cannot promise that this works for its dividends. In an
  account that pays no US tax, such as an IRA, there is nothing to reduce.
- This is not tax advice. The rates are what the companies report, and brokers can handle them differently.
- I take the tax off the final value for three years and keep the dividend flat, as the pages do not model dividends.
- **Not known:** the reports of Perrigo, Evertec and Global Ship Lease do not give a rate for ordinary holders. Perrigo's page already says to avoid it, and Evertec pays only $0.20 a year.
- US tax is left out everywhere, as on all pages.

**What changes:** the pages of Ituran, Open Text and Logitech get one line each. No input, view or place on the shortlist changes. A new page on a foreign company should give the tax kept from its dividend.

**To repeat it:** `docs/evidence/FINDING-641/withheld.py`.
