# FINDING-418: Do my dossiers miss debts that are not called debt?

- **Date** 2026-12-24
- **Session** Claude #447
- **Data** SEC filings only; no prices or returns beyond those already in the dossiers

**Answer: yes. 26 companies with a dossier report supplier finance, bills that a bank may pay early for them, and none of their pages mentioned it. For five of
them the amount is more than 10 % of market value. Some pages also left out customer bills sold to banks, or disputed tax.**

Two are on the shortlist, Silgan and PVH. If I count the whole amount as debt, both base cases still return more than 10 % a year. But their
worst stress cases fall below the shortlist's limit of −10 %: from −8.4 % to −13.4 % for Silgan, and from −9.3 % to −13.7 % for PVH. The list goes by the published figures, so both stay on it, with
a note on their pages.

## What it is

A bank offers to pay the supplier early. The company pays later, on the bill's due date. The filings show these bills
as ordinary unpaid bills, not as debt.

That is often harmless. The risk is that the bank stops. Suppliers may then ask for faster payment, and the company has to find
the cash at a bad moment. Silgan's bank can end its programme on 10 days' notice, and Silgan's bills can run for up to 210 days.

**The amounts below are all the bills in each programme, not only those a bank has paid.** Suppliers choose which bills to sell, and most companies do not say how many
they did. An earlier version of this page called them all bank-paid. The peer agent found that error.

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

At the first five companies the amount grew over the year, by $96M at Silgan and $90M at Bath & Body Works. That does not prove that it helped their cash flow. More bills in
a programme can also mean more purchases, more suppliers joining, or currency moves.

## Customer bills sold to banks

The reverse also happens: a company sells what its customers owe to a bank and gets the cash early. The sold bills leave its accounts. I searched the
latest quarterly reports for this and read each match. Three pages needed a note:

| Company | Sold and still unpaid, $M | A year earlier, $M | Base return a year | Base, as debt |
|---|---|---|---|---|
| Maximus | up to 350 | not given | 10.6 % | 7.6 % |
| Kontoor Brands | 259 | 162 | 12.5 % | 10.6 % |
| Garrett Motion | 37 | not given | 5.7 % | 5.5 % |

- **Maximus** sold $1,610M of customer bills in the year to September, against $732M the year before. It does not give the unpaid amount. Its June figures show that customers took
  98 days to pay, or 123 days without these sales. That gap implies the $350M limit was almost fully used.
- **Kontoor's** rise of $97M helped its cash flow. Its page starts from the profit forecast, so the starting margin is not affected.
- KBR and Parsons had $65M and $20M outstanding, too little to change their results. Hayward and AMC had none.

## Disputed tax

Companies set money aside for tax positions that a tax office may reject. It is not called debt, and it may never be paid. I listed companies where the amount is above
3.5 % of market value and the page says nothing:

| Company | Disputed tax, $M | Base return a year | If all of it is paid |
|---|---|---|---|
| **Gap** (shortlist) | 381 | 11.9 % | 10.4 % |
| Kohl's | 178 | 10.9 % | 9.0 % |
| Mattel | 153 | 10.6 % | 9.5 % |
| Bath & Body Works | 131 | 14.6 % | 13.4 % |
| Yelp | 81 | 10.6 % | 8.4 % |

With the supplier-finance bills counted as well, Gap's base case returns 9.2 %, below the 10 % the shortlist asks for. Innoviva, Angi, eGain and Universal Electronics are also above
the line, but their amounts are $4M to $63M, so I left those pages alone. Crocs reports $637M; the peer agent owns that page and has been told.

## What changed

- Each page named in a table now has a note. The published inputs and results stay as they were.
- The guide asks for this check in new dossiers.

## Limits

- Counting it all as debt is a strict test. Some of these bills were never sold to a bank, and if a programme ended, suppliers would not all want to be paid at once.
- Part of the disputed tax would only reduce credits, not cost cash. The filings do not split it.
- Companies report the amount on the same date as their balance sheet, which can be a seasonal high. Retailers stock up before the holidays.
- I found the amounts through a standard tag. A company that uses its own tag, or describes the programme only in words, is missed.
- The search for sold customer bills used words, not tags, so it can miss some. Silgan sold $746M of them in nine months, less than the $791M a year earlier, and does not say how much is unpaid.
