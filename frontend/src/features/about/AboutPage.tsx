import { groupByCategory } from '../strategies/groupByCategory'
import { useStrategies } from '../strategies/useStrategies'

const REPO_URL = 'https://github.com/jj-frasca/quantforge'
const adr = (n: string, label: string) => ({
  href: `${REPO_URL}/blob/master/docs/adr/ADR-${n}.md`,
  label,
})

const ADR_LINKS = [
  adr('001-monorepo-and-scope', 'ADR-001 — Monorepo + scope'),
  adr('007-vectorized-backtesting', 'ADR-007 — Vectorized pandas/numpy backtester (not vectorbt)'),
  adr('008-validation-first', 'ADR-008 — Validation-first methodology'),
  adr('009-storage-access-pattern', 'ADR-009 — Sync stack on psycopg3'),
  adr('010-strategy-catalog', 'ADR-010 — Schema-driven strategy catalog'),
]

export function AboutPage() {
  const strategies = useStrategies()
  const groups = strategies.data ? groupByCategory(strategies.data) : []

  return (
    <section aria-label="about page" className="page about-page">
      <header>
        <h2>About QuantForge</h2>
        <p>
          An AI-native quantitative research platform — research infrastructure, not a
          trading app. The value is methodological rigor (PBO, Deflated Sharpe,
          walk-forward, purged CV), not alpha. Every strategy in the catalog cites its
          paper; every validation metric ships with its threshold rationale.
        </p>
      </header>

      <section aria-label="what you can do" className="about-block">
        <h3>What you can do here</h3>
        <dl className="about-grid">
          <div>
            <dt>Data Explorer</dt>
            <dd>
              Fetch price bars for a symbol + range via yfinance, run the data
              quality engine, and inspect the cached series on a price chart. Bars are
              stored in TimescaleDB and served from there on subsequent runs (cache-aside).
            </dd>
          </div>
          <div>
            <dt>Backtest Results</dt>
            <dd>
              Pick a strategy and its parameters, override the engine's{' '}
              <code>initial_capital</code> and <code>cost_rate</code> if you want to see
              how costs reshape the equity curve, and run a single backtest. Returns an
              equity curve with buy-and-hold overlay and trade markers, an underwater
              drawdown plot, a rolling Sharpe, and a daily-return distribution
              histogram (skew + excess kurtosis).
            </dd>
          </div>
          <div>
            <dt>Compare Configs</dt>
            <dd>
              Run several strategies and settings over the same bars and see their
              results side by side. One click sends a configuration to the validation page.
            </dd>
          </div>
          <div>
            <dt>Validation Report</dt>
            <dd>
              Same strategy + range, but the engine runs an auto-generated parameter grid
              and applies the full statistical suite — PBO, Deflated Sharpe, walk-forward,
              purged CV, parameter stability. Returns a verdict plus a plain-English
              interpretation of each headline metric.
            </dd>
          </div>
          <div>
            <dt>Live</dt>
            <dd>
              What the automatic search has tried, how often it is fooled by data with no
              edge, and how the paper positions have done since they were frozen.
            </dd>
          </div>
          <div>
            <dt>Discoveries</dt>
            <dd>
              The strategies that passed the tests for one symbol, and the search across many
              symbols. Passing for one symbol is not enough: with this many tries, some pass
              by luck. The pages show the current counts, including how many survive that check.
            </dd>
          </div>
          <div>
            <dt>Ideas tested</dt>
            <dd>
              Every investment idea tested so far with its result. Most of them failed, and
              they are listed too.
            </dd>
          </div>
          <div>
            <dt>Companies</dt>
            <dd>
              What each researched company might return at the price on its page&apos;s date, with
              its worst case and my view. Research from public filings, not advice.
            </dd>
          </div>
        </dl>
      </section>

      <section aria-label="strategy catalog" className="about-block">
        <h3>Strategies in the catalog</h3>
        <p>
          Every strategy is a single backend file plus a catalog entry; the frontend
          renders the form fields from that catalog automatically (
          <a href={ADR_LINKS[4].href} target="_blank" rel="noreferrer">
            ADR-010
          </a>
          ). Citations are the paper / book the implementation references — implementation
          notes live in <code>.claude/context/research-papers.md</code>.
        </p>
        {strategies.isError && (
          <p role="alert">Could not load the catalog — refresh to retry.</p>
        )}
        {!strategies.data && !strategies.isError && <p>Loading catalog…</p>}
        {groups.length > 0 && (
          <div className="strategy-groups">
            {groups.map(({ category, entries }) => (
              <div key={category} className="strategy-group">
                <h4>{category}</h4>
                <ul>
                  {entries.map((entry) => (
                    <li key={entry.name} className="strategy-entry">
                      <strong>{entry.label}</strong>
                      <p className="strategy-summary">{entry.summary}</p>
                      <p>{entry.description}</p>
                      {entry.citations.length > 0 && (
                        <ul className="citations">
                          {entry.citations.map((c) => (
                            <li key={c}>{c}</li>
                          ))}
                        </ul>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}
      </section>

      <section aria-label="validation methodology" className="about-block">
        <h3>Validation methodology</h3>
        <dl className="about-grid">
          <div>
            <dt>PBO (Probability of Backtest Overfitting)</dt>
            <dd>
              Via Combinatorially-Symmetric Cross-Validation (Bailey, Borwein, López de
              Prado, Zhu 2015). Balanced splits of time observations rank configurations
              in sample and out of sample. PBO measures how often the in-sample winners
              rank at or below the out-of-sample median; tied in-sample winners contribute
              equally. We flag ≥ 0.5 as "high overfitting risk". There is no universal
              null PBO value: candidate dependence and ties affect the result.
            </dd>
          </div>
          <div>
            <dt>Selection-adjusted Sharpe margin (shown as DSR)</dt>
            <dd>
              The observed Sharpe minus the multiple-testing penalty for the number of
              configurations tried, in Sharpe units. A margin ≤ 0 means the observed
              Sharpe is plausibly explained by luck given the search effort; &gt; 0 is
              the "survives multiple testing" threshold. It is <em>adapted from</em>{' '}
              Bailey &amp; López de Prado (2014), not the paper's statistic: the paper
              defines a <em>probability</em> in [0, 1] that also uses the track record's
              length, skewness and kurtosis. QuantForge now computes that probability form
              too (ADR-054); the number on this page is still the margin, and saying so is
              the point.
            </dd>
          </div>
          <div>
            <dt>Walk-forward + Purged K-Fold CV</dt>
            <dd>
              López de Prado (2018), <em>Advances in Financial Machine Learning</em>.
              Walk-forward selects using earlier training rows and scores continued
              fixed-config paths on the following window. Its headline is the equal mean
              of window Sharpes; it does not reconcile entry or switching trades for one
              account. Purged CV excludes training rows within a lookback-based proxy gap
              on both sides of each test block. Training can include observations after
              the test block, so this is a resampling diagnostic, not a live-simulation
              estimate. The proxy gap does not guarantee independence.
            </dd>
          </div>
          <div>
            <dt>Parameter stability</dt>
            <dd>
              How sensitive the result is to small parameter perturbations. Low stability
              means the configuration sits on a knife edge — a textbook sign of overfitting
              even when PBO and DSR look acceptable.
            </dd>
          </div>
        </dl>
      </section>

      <section aria-label="key decisions" className="about-block">
        <h3>Why it's built this way</h3>
        <p>
          Architecture decisions are recorded as ADRs. Open ones to see the options I
          considered and what tipped the call:
        </p>
        <ul className="adr-list">
          {ADR_LINKS.map((link) => (
            <li key={link.href}>
              <a href={link.href} target="_blank" rel="noreferrer">
                {link.label}
              </a>
            </li>
          ))}
        </ul>
      </section>

      <section aria-label="stack" className="about-block">
        <h3>Stack</h3>
        <p>
          <strong>Backend:</strong> Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (sync,
          psycopg3), TimescaleDB, Alembic. <strong>Research:</strong> NumPy, SciPy, pandas
          — vectorized backtesting on pandas/numpy (ADR-007 — vectorbt rejected: fails to
          build on Python 3.12). <strong>Frontend:</strong> React 19 + TypeScript strict,
          Vite, Tanstack Query 5, Zod 4, Recharts 3. <strong>Testing:</strong> pytest +
          Hypothesis (backend); Vitest + React Testing Library + MSW (frontend); coverage
          gates 85% backend / 75% frontend, both comfortably cleared in CI.{' '}
          <strong>Tooling:</strong>{' '}
          uv, ruff, mypy strict, pre-commit, GitHub Actions CI.
        </p>
      </section>

      <section aria-label="scope honesty" className="about-block">
        <h3>What this is NOT</h3>
        <ul className="scope-list">
          <li>
            <strong>Not a real-money trading app.</strong> Frozen graduates ARE forward-
            tested with real market data via an Alpaca <em>paper</em> account — no real
            money ever moves (ADR-019/020/021). There is no live order routing to a real
            brokerage account, and no WebSocket / order-book / HFT microstructure
            (ADR-001).
          </li>
          <li>
            <strong>Not an alpha generator.</strong> Strategies in the catalog are
            textbook implementations of well-cited methods, included to demonstrate that
            the rigor (PBO, DSR, purged CV) can be evaluated honestly. Null calibration
            depends on the search, candidate dependence and ties; a random walk does not
            guarantee any single PBO value.
          </li>
          <li>
            <strong>Not pairs trading.</strong> The single-symbol backtest/validation
            engine on this page works on one symbol's close series at a time. A separate,
            orthogonal research track (ADR-024/025) does rank the whole universe each
            period into dollar-neutral long/short legs — that's a current capability, just
            not one this page's forms drive; true pairs trading (a specific two-symbol
            spread) isn't implemented.
          </li>
        </ul>
      </section>
    </section>
  )
}
