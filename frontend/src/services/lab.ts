import { z } from 'zod'

import {
  crossSectionalResponseSchema,
  equityCurveSchema,
  graduatesSchema,
  companiesSchema,
  ideaLedgerSchema,
  leaderboardSchema,
  nullCalibrationSchema,
  nullComparisonSchema,
  powerSweepSchema,
  paperPortfolioSchema,
  poolReportSchema,
  windowComparisonSchema,
  windowExperimentSchema,
  type CrossSectionalView,
  type EquityPoint,
  type GraduateRow,
  type Companies,
  type IdeaLedger,
  type LeaderboardRow,
  type NullCalibration,
  type NullComparison,
  type PaperPosition,
  type PoolReport,
  type PowerSweep,
  type WindowComparison,
  type WindowExperiment,
} from '../types/lab'

const API_BASE = ''

export async function requestLeaderboard(signal?: AbortSignal): Promise<LeaderboardRow[]> {
  const response = await fetch(`${API_BASE}/api/v1/leaderboard`, { signal })
  if (!response.ok) {
    throw new Error(`Leaderboard request failed (${response.status})`)
  }
  return leaderboardSchema.parse(await response.json())
}

export async function requestGraduates(signal?: AbortSignal): Promise<GraduateRow[]> {
  const response = await fetch(`${API_BASE}/api/v1/graduates`, { signal })
  if (!response.ok) {
    throw new Error(`Graduates request failed (${response.status})`)
  }
  return graduatesSchema.parse(await response.json())
}

export async function requestCrossSectional(signal?: AbortSignal): Promise<CrossSectionalView | null> {
  const response = await fetch(`${API_BASE}/api/v1/cross-sectional`, { signal })
  if (!response.ok) {
    throw new Error(`Cross-sectional request failed (${response.status})`)
  }
  return crossSectionalResponseSchema.parse(await response.json())
}

export async function requestEquityCurve(signal?: AbortSignal): Promise<EquityPoint[]> {
  const response = await fetch(`${API_BASE}/api/v1/equity-curve`, { signal })
  if (!response.ok) {
    throw new Error(`Equity curve request failed (${response.status})`)
  }
  return equityCurveSchema.parse(await response.json())
}

export async function requestIdeaLedger(signal?: AbortSignal): Promise<IdeaLedger> {
  const response = await fetch(`${API_BASE}/api/v1/idea-ledger`, { signal })
  if (!response.ok) {
    throw new Error(`Idea ledger request failed (${response.status})`)
  }
  return ideaLedgerSchema.parse(await response.json())
}

export async function requestPaperPortfolio(signal?: AbortSignal): Promise<PaperPosition[]> {
  const response = await fetch(`${API_BASE}/api/v1/paper-portfolio`, { signal })
  if (!response.ok) {
    throw new Error(`Paper portfolio request failed (${response.status})`)
  }
  return paperPortfolioSchema.parse(await response.json())
}

export async function requestPoolReport(signal?: AbortSignal): Promise<PoolReport> {
  const response = await fetch(`${API_BASE}/api/v1/pool-report`, { signal })
  if (!response.ok) {
    throw new Error(`Pool report request failed (${response.status})`)
  }
  return poolReportSchema.parse(await response.json())
}

export async function requestNullCalibration(signal?: AbortSignal): Promise<NullCalibration[]> {
  const response = await fetch(`${API_BASE}/api/v1/null-calibration`, { signal })
  if (!response.ok) {
    throw new Error(`Null calibration request failed (${response.status})`)
  }
  return z.array(nullCalibrationSchema).parse(await response.json())
}

export async function requestNullComparison(signal?: AbortSignal): Promise<NullComparison[]> {
  const response = await fetch(`${API_BASE}/api/v1/null-comparison`, { signal })
  if (!response.ok) {
    throw new Error(`Null comparison request failed (${response.status})`)
  }
  return z.array(nullComparisonSchema).parse(await response.json())
}

export async function requestWindowComparison(signal?: AbortSignal): Promise<WindowComparison | null> {
  const response = await fetch(`${API_BASE}/api/v1/window-comparison`, { signal })
  if (!response.ok) {
    throw new Error(`Window comparison request failed (${response.status})`)
  }
  const body = await response.json()
  return body === null ? null : windowComparisonSchema.parse(body)
}

export async function requestWindowExperiment(signal?: AbortSignal): Promise<WindowExperiment | null> {
  const response = await fetch(`${API_BASE}/api/v1/window-experiment`, { signal })
  if (!response.ok) {
    throw new Error(`Window experiment request failed (${response.status})`)
  }
  const body = await response.json()
  return body === null ? null : windowExperimentSchema.parse(body)
}

export async function requestPowerCalibration(signal?: AbortSignal): Promise<PowerSweep[]> {
  const response = await fetch(`${API_BASE}/api/v1/power-calibration`, { signal })
  if (!response.ok) {
    throw new Error(`Power calibration request failed (${response.status})`)
  }
  return z.array(powerSweepSchema).parse(await response.json())
}

export async function requestCompanies(signal?: AbortSignal): Promise<Companies> {
  const response = await fetch(`${API_BASE}/api/v1/companies`, { signal })
  if (!response.ok) {
    throw new Error(`Companies request failed (${response.status})`)
  }
  return companiesSchema.parse(await response.json())
}
