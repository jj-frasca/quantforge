# FINDING-418: Do my dossiers miss bills that banks have already paid?

- **Date** 2026-12-24
- **Session** Claude #447
- **Data** SEC filings only; no prices or returns beyond those already in the dossiers

**Answer: yes. 26 companies with a dossier report supplier finance, and none of their pages mentioned it. For five of them
the amount is more than 10 % of the company's market value.**

Two are on the shortlist, Silgan and PVH. If I count the whole amount as debt, both base cases still return more than 10 % a year. But their
worst stress cases fall below the shortlist's limit of −10 %: from −8.4 % to −13.4 % for Silgan, and from −9.3 % to −13.7 % for PVH. The list goes by the published figures, so both stay on it, with
a note on their pages.

## What it is

A bank pays the supplier early. The company pays the bank later, on the bill's due date. The filings show these bills
as ordinary unpaid bills, not as debt.

That is often harmless. The risk is that the bank stops. Suppliers may then ask for faster payment, and the company has to find
the cash at a bad moment. Silgan's bank can end its programme on 10 days' notice, and Silgan's bills can run for up to 210 days.

## Result

"As debt" adds the whole amount to what the company owes and keeps everything else.

| Company | Amount, $M | A year earlier, $M | % of market value | Base return a year | Base, as debt |
|---|---|---|---|---|---|
| G-III Apparel | 158 | 131 | 14 | 13.5 % | 9.8 % |
| Kohl's | 323 | 255 | 12 | 10.9 % | 7.4 % |
| **Silgan** (shortlist) | 482 | 386 | 12 | 14.6 % | 11.4 % |
| Bath & Body Works | 321 | 231 | 12 | 14.6 % | 11.6 % |
| **PVH** (shortlist) | 409 | 363 | 10 | 16.9 % | 14.3 % |
| **Gap** (shortlist) | 303 | 315 | 4 | 11.9 % | 10.7 % |

For the other 20 the amount is 5 % of market value or less.

At the first five companies the amount grew over the year. That growth also helped their cash flow: $96M at Silgan and $90M at Bath & Body Works. It should not
be counted as lasting profit. Silgan's page starts from a cash forecast, so some of it may be in there. I cannot tell how much.

## What changed

- The six pages above now have a note. The published inputs and results stay as they were.
- The guide asks for this check in new dossiers.

## Limits

- Counting it all as debt is a strict test. If the programme ended, suppliers would not all want to be paid at once.
- Companies report the amount on the same date as their balance sheet, which can be a seasonal high. Retailers stock up before the holidays.
- I found the amounts through a standard tag. A company that uses its own tag, or describes the programme only in words, is missed.
- I did not check who sells customer bills to banks, which brings cash forward in a similar way. Silgan sold $746M of them in nine months.
