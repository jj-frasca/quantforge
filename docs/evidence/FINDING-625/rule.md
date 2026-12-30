# Rule, written on 2026-12-30 before the count was run

I had seen one company, Robert Half (FINDING-624), and the fact that 294 of 436 input files raise both sales and margin in the base case.

1. **Pages:** every `inputs.json` whose base case has rising sales and a final margin above the starting margin.
2. **Needed share:** the rise in yearly owner earnings divided by the rise in yearly sales, from today to the third year.
3. **History:** the yearly sales in `facts.json` with the owner-earnings margins in `margins.json`, and net income where it is stored. Each three-year span in which sales rose
   at least 5 % in total gives one share for each measure.
4. **Judged only** with at least three such spans. The rest are counted as "not known".
5. **Flag:** the needed share is above the best share in any span on either measure.
6. **Size:** for a flagged page, the final margin is lowered to what that best share gives. All else stays.
7. **Is that unusual?** For every page with enough years, I ask how often the latest three-year span kept more than every span that ended before it began. If that is common, a flag means little.
8. **What counts:** flagged pages with a base return of 10 % or more that fall below 10 %. The shortlist's bold names are listed one by one.

No page's inputs or view change because of this count alone.
