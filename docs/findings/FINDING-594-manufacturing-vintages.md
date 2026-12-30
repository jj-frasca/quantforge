# FINDING-594 — A change in manufacturing estimates crosses two forecasts

**30 December 2026 · Unscored under [ADR-587](../adr/ADR-587-manufacturing-inventory-overhang.md)**

We cannot tell whether rising inventories relative to sales predicted margin
declines better than carrying forward the latest margin. Two of 15 scheduled
comparisons cross a change in how Census estimated missing responses. The
protocol requires the entire panel. We did not score a subset, replace an
origin with a later estimate or open a later holdout.

## Where comparability fails

The [2010 Q3 special notice](https://www2.census.gov/econ/qfr/pubs/qfr10q3.pdf)
announced the change. The [2010 Q4 report](https://www2.census.gov/econ/qfr/pubs/qfr10q4.pdf)
describes it under Survey Methodology, Nonresponse. Census previously adjusted
respondent weights for nonrespondents outside the certainty sample. It began
imputing all missing companies and restated 2009 Q4 through 2010 Q3 to make
the figures comparable. We found no assurance that comparisons across the two
methods preserve the direction of operating margins.

- **2010 Q2 → 2010 Q4**. September 2010 publication, first full quarter starts 1 October.
- **2010 Q3 → 2011 Q1**. December 2010 publication, first full quarter starts 1 January.

Using prior-year inventory and sales from the same issue protects that input
comparison. It cannot put a subsequent margin and the original margin on the
same estimation basis. Independent review confirmed the stop before scoring.

## Size of the revisions

Table 1.0, all manufacturing, all sizes. Each fraction is operating income
divided by net sales in millions of dollars. These compare estimates of **the
same quarter** across editions. No target margin is used.

| Quarter | Own archived issue, PDF page 39 | 2010 Q4 issue, PDF page 44 | Change in basis points |
| --- | ---: | ---: | ---: |
| [2010 Q2](https://www2.census.gov/econ/qfr/pubs/qfr10q2.pdf) | 119,276 / 1,459,056 = 8.17487% | 119,001 / 1,461,689 = 8.14134% | -3.354 |
| 2010 Q3 | 119,013 / 1,465,183 = 8.12274% | 120,476 / 1,466,095 = 8.21748% | +9.474 |

The ordering of those two margins reverses. Late reports and ordinary
revisions can also contribute. This comparison cannot isolate imputation.
It shows why backfilling the revised margins would change the evidence.

## Source custody

US Census Bureau, Quarterly Financial Report, [manufacturing releases](https://www.census.gov/econ/qfr/mmws/hist_releases.html)
and [full publications](https://www.census.gov/econ/qfr/mmws/hist_publications.html),
accessed 30 December 2026. Calculations and conclusions are ours. All 17
releases say detailed statements are available. Each cover gives the same
month as its release. The cutoff is month-end, and the first full quarter
starts the following day. The last two issues are target editions only.

The 2007 Q3 release dates its new-format reissue to March 2008, so we used
the old layout. The 2010 Q3 release misspells December as DECMEBER. The
preceding release calendar confirms 13 December. The archive establishes
edition labels, with no guarantee of identical release-day bytes. PDF
modification dates for 2007 Q4, 2010 Q3 and 2011 Q3 fall after their issue
months. Those timestamps alone cannot establish which cells changed.

The next test would need a separately approved period under one estimation
method and copies captured at release. Preserve this failed panel. No
strategy trial, cost estimate, return evidence or authorization follows.

### Edition receipts

Release times are 10 a.m. Eastern. The quarter identifies the publication.
SHA-256 values appear in release then full publication order.

| Issue | Release date | Release SHA-256 | Publication SHA-256 |
| --- | --- | --- | --- |
| [2007 Q3](https://www2.census.gov/econ/qfr/pubs/qfr07q3.pdf) | [2007-12-10](https://www2.census.gov/econ/qfr/press/qfr073mg.pdf) | 59d355627cdb67e3bee2028b9595ea91491992ce7b88c227613cc0a1be8f5aee | ce08e44f462b0fda7bb8a60d3844b84d86c40b98a81782f1b1543922073794bd |
| [2007 Q4](https://www2.census.gov/econ/qfr/pubs/qfr07q4.pdf) | [2008-03-31](https://www2.census.gov/econ/qfr/press/qfr074mg.pdf) | 55b39b9e635695b5e64c916bd5ddd029b83685831f85333970006a614d4688b1 | e976026504d450cdeca9eb7eef855dfb9a0ec23205bfe4d14bafa16e5202c27a |
| [2008 Q1](https://www2.census.gov/econ/qfr/pubs/qfr08q1.pdf) | [2008-06-16](https://www2.census.gov/econ/qfr/press/qfr081mg.pdf) | e07cb474773faf3ec0f53232c005a03446c0eb62292634ae303f72bdf7b32bc0 | 62be0c6f01d6cc1ffc89d9c2c6cfeb95074aa52eee986c4c2bf99ae74c86a87d |
| [2008 Q2](https://www2.census.gov/econ/qfr/pubs/qfr08q2.pdf) | [2008-09-08](https://www2.census.gov/econ/qfr/press/qfr082mg.pdf) | f2ad5afa9d31e3b769b417edddc183ea6ecb2eb5b9c32ae0a9ca4e9e643b806d | d63193ae50719bff5b99403423bd32cb612fe9c1fe36e9c9aa17cb5168b6db8b |
| [2008 Q3](https://www2.census.gov/econ/qfr/pubs/qfr08q3.pdf) | [2008-12-08](https://www2.census.gov/econ/qfr/press/qfr083mg.pdf) | 772d475fd68e57df5fdfa96f42d4c990a58c5fafab893881787c1805cb97fbf0 | 961961cacb0b01175777f028d2a2f91f5aef609dfb14b41ca5a869f7536eed7b |
| [2008 Q4](https://www2.census.gov/econ/qfr/pubs/qfr08q4.pdf) | [2009-03-30](https://www2.census.gov/econ/qfr/press/qfr084mg.pdf) | 2ba66fafb10558e2a22071bcde9926004cb3782bdd4c1c98c9a2a1b3a3e36227 | 77480058c9fbf56ee6e809f4c9292e5937ba63894ef3ac2d37908468126af873 |
| [2009 Q1](https://www2.census.gov/econ/qfr/pubs/qfr09q1.pdf) | [2009-06-15](https://www2.census.gov/econ/qfr/press/qfr091mg.pdf) | 7000a8618db7ea9c62d02ed93ad45bae9f1e289691ae3c6ad5dafa2eb4ec50e5 | bb4544b77187e7e5c2bea1f4d1050153d0e833172a04c76b07a7f4ffcb4c4f92 |
| [2009 Q2](https://www2.census.gov/econ/qfr/pubs/qfr09q2.pdf) | [2009-09-14](https://www2.census.gov/econ/qfr/press/qfr092mg.pdf) | c18009fb962ab9ad5f34be9d0bfbb37cbf1c312d981ef40654cad128cecb9865 | ba6c2fe99548ff83a8f8df183d2b33d8ccf604c4afabe804e56978ccf8c06911 |
| [2009 Q3](https://www2.census.gov/econ/qfr/pubs/qfr09q3.pdf) | [2009-12-14](https://www2.census.gov/econ/qfr/press/qfr093mg.pdf) | e76c0cca49cf7d21618788f6cd0d541aa4a4a3a6492d90674eb4645ba912edab | e934c60b3b6f65237264e31dd3338ab47b1ee501881feb0b12482b0e93ccb1f0 |
| [2009 Q4](https://www2.census.gov/econ/qfr/pubs/qfr09q4.pdf) | [2010-03-29](https://www2.census.gov/econ/qfr/press/qfr094mg.pdf) | 57026c2a3036b7bf9dc48e9a36b6369a7603058120fd505e4afeb72279cc54e5 | 846365be8a891f76a77298f14935316fc52789eb47092b447cc29f5ac55f97c9 |
| [2010 Q1](https://www2.census.gov/econ/qfr/pubs/qfr10q1.pdf) | [2010-06-14](https://www2.census.gov/econ/qfr/press/qfr101mg.pdf) | 27a128c2bdf7d99ba0c5690e7b87ffb6b075652e03db9c16f87bb2879f17ba2a | f86c312e5ec934f4cf73b6fe258161603d15ff6efe6f83aae1b66c212de703b3 |
| [2010 Q2](https://www2.census.gov/econ/qfr/pubs/qfr10q2.pdf) | [2010-09-13](https://www2.census.gov/econ/qfr/press/qfr102mg.pdf) | 86db4cf5ed0ec23a3c149e78f52dfcddb27f32338de238e97c840cb0c5a55ce5 | 09aaac7421b5ff080e86f1f07a9cfcee4d6612dd88bdb874560b9a4c28c9996f |
| [2010 Q3](https://www2.census.gov/econ/qfr/pubs/qfr10q3.pdf) | [2010-12-13](https://www2.census.gov/econ/qfr/press/qfr103mg.pdf) | 9bd6917748bd345b4b89b2a293d648bd8979a15880b49257d4d204b97263ae6f | ddb29cfe2fdec719a9834efa54064effdfa2c8c67c01072a6d6195b02917a36f |
| [2010 Q4](https://www2.census.gov/econ/qfr/pubs/qfr10q4.pdf) | [2011-03-28](https://www2.census.gov/econ/qfr/press/qfr104mg.pdf) | b0033db762dd2463cfb57d6af7ee1d92567bc4e06df793538fcf9be263c6ef89 | c0c23b9532660145c3a028ff2d39c67b1ce869519521284a471f0217849ff019 |
| [2011 Q1](https://www2.census.gov/econ/qfr/pubs/qfr11q1.pdf) | [2011-06-13](https://www2.census.gov/econ/qfr/press/qfr111mg.pdf) | 0d3033daba1ed4aaffd86ae0bd668178c902f39f88044f3af1cc124d965ac055 | e832c23d8618dc33297eb24dd8c0bb2b435ec644c42cb9d603a839319cc159d2 |
| [2011 Q2](https://www2.census.gov/econ/qfr/pubs/qfr11q2.pdf) | [2011-09-12](https://www2.census.gov/econ/qfr/press/qfr112mg.pdf) | 92aa83b1e29776da2699bbaa4fb49b8e0a6720cad686c80fff35fb3d68504685 | 84bb9b9ac9a805acb2cbb05618dcd7cfab3c049c0b2682fabd66638003282c06 |
| [2011 Q3](https://www2.census.gov/econ/qfr/pubs/qfr11q3.pdf) | [2011-12-12](https://www2.census.gov/econ/qfr/press/qfr113mg.pdf) | d95c0761bf52959fad4813aa4d98d7e3d4d72a5b111098db28696a0cf13a54c8 | f060c9e5dadb1596722190a7141fab1c900c7a8c1c1362797414b5bce1115f3c |
