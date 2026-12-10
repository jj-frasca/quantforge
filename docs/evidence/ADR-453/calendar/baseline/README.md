# Scratch XNYS core calendar2017-01-01→2022-01-03 inclusive

Status: derived generic geometry only, UNADOPTED. No target index, issuer/CIK, vendor quote/action endpoint, study root or market economics accessed. No dependencies installed, no repository edits. This does not authorize a source qualification.

`sessions.csv.gz` contains1260ordered unique corecashsessiondates with local opening/closing timestamps and UTC conversions. Explicit weekday closures and13:00Eastern earlycloses come from official publishedNYSE/ICE announcements; regular corehours use09:30–16:00Eastern. `manifest.json` contains every closed/early date, exact sourceURLs/provenance, derivation assumptions and artifactSHA256. `build_calendar.py` uses stdlib datetime/csv/gzip/ZoneInfo only. These are explicit exchange exceptions to a weekday iterator, not federalholidayrules or bdate_range labeledNYSE. Gzip metadata mtime0 is deterministic on this Python/platform.

Annual session counts:2017=251;2018=251;2019=252;2020=253;2021=252;2022throughJan3=1. Total46explicit weekdayclosures and11earlyclose sessions. Published regular2017–19exceptions are from the December12,2016announcement;2020–21fromDecember9,2019. December1,2018mourningannouncement adds2018-12-05closure. March2020intraday circuit-breaker halts do not remove thatday's close from a daily close calendar; no assertion that all days traded uninterrupted is made.

The2021-12-27officialannouncement explicitly lists2022NewYear with noobservedholiday underRule7.2. ThereforeFriday2021-12-31 isOPEN, not an observedSaturdayNewYearclosure. It is absent from2021holiday/earlyclose lists and is16:00Eastern/21:00UTC here. Monday2022-01-03 likewise isOPEN. The contemporary2020–22publishedcalendar and laterexplicit2022noobservedholiday note agree. Juneteenth2021-06-18 is alsoOPEN within this historical schedule; current2026holidayrules were not retroactively applied.

Verified candidate witnesses:2020-12-21,22,23,28,29 and2021-12-27,28,29,30,31 are all regular16:00Eastern/21:00UTC sessions. This verifies only dates/close clocks; an eventual filing-lag check must still prove each chosen original filed before its corresponding witnessset. This table is not a license to feed five sparse witnesses into431's full-calendar exact first-eligibility recipe.

Verified execution/priorclose pairs:
-2021-01-04T21:00:00Z follows2020-12-31T21:00:00Z immediately in the sessiontable (Jan1holiday thenweekend).
-2022-01-03T21:00:00Z follows2021-12-31T21:00:00Z immediately (weekend, noNewYearobservedholiday).

DST checks:2020-03-06regularclose21UTC;2020-03-09regularclose20UTC. July3,2017earlyclose17UTC andNovember24,2017earlyclose18UTC check summer/winter earlyclose conversion. UserZoneInfo rules handle actual America/New_York offsets, rather than assuming everyNYSEclose21UTC.

Test-first scratch receipt: `tdd-red.log` has missingbuildscript failure before implementation; `tdd-green.log` checks1260uniquegeometry/annualcounts/exceptionclosure/11earlydates/December31open/June182021open/DST/witnesssets/exactpriorclosepairs. The test is software consistency verification; it is not independentproof of officialcalendarcompleteness. Dates were manually transcribed from primary records; a second independentreview should compare all46closure/11earlydate entries before adoption.

Primary sources (read through web tool; no rawHTTPHTMLcapture is claimed):
- [NYSE2017–19datedholiday/earlycloseannouncement](https://ir.theice.com/press/news-details/2016/NYSE-Group-announces-2018-and-2019-holiday-and-early-closings-calendar/default.aspx), published2016-12-12.
- [NYSE2020–22datedholiday/earlycloseannouncement](https://ir.theice.com/press/news-details/2019/NYSE-Group-Announces-2020-2021-and-2022-Holiday-and-Early-Closings-Calendar/default.aspx), published2019-12-09.
- [NYSEGeorgeH.W.Bushmourningclosureannouncement](https://ir.theice.com/press/news-details/2018/New-York-Stock-Exchange-to-Honor-President-George-H-W-Bush/default.aspx), published2018-12-01.
- [NYSE2022–24announcementwith2022NewYearnoobservedholidayfootnote](https://ir.theice.com/press/news-details/2021/NYSE-Group-Announces-2022-2023-and-2024-Holiday-and-Early-Closings-Calendar/default.aspx), published2021-12-27.
- [NYSEcoretradinghours](https://www.nyse.com/trade/hours-calendars), currentpageobserved2026-12-07. Historical regularhours applicability is an explicit modelassumption, not a claim thiscurrentpageis an original2017publication.

Conditional scope: complete only relative to these enumerated publishedholiday/earlyclose records plus stated2018mourningexception and corehours/timezonemodel. It is not universalcertification of allexceptionalinterruptions or executionfills. Genericwebsearch incidentally returned unrelatedhistoricalfinancial/newssnippets; none wasopened as a target, mappedto418, usedtochoosearoaster or usedforthegeometry. No claim of zeroincidentaloutcomeexposure is made. Futurequoteadapter date-only/midnightbarlabels must be explicitly mapped to expected corecloseinstants; do not require vendorrawtimestamp==exchangeclosewithoutdeclaringthatmapping.

DecodedCSV SHA256:8843699ad108c4ed60dcf8758fc24c78061296dfc8ed806d6c254ab3350d9d96
GzipCSV SHA256:b0a4baf41954e776806f25f51ed489fb45f1e16f0a6ee9e99d9cf98f78b7b331
