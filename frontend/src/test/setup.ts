import '@testing-library/jest-dom/vitest'
import { configure } from '@testing-library/react'

import { afterAll, afterEach, beforeAll } from 'vitest'

import { server } from './server'

// Testing Library waits 1,000ms of wall clock for an element by default. A lazy page's first
// import takes 2.8s alone on a busy machine and passed 5s at a load of 100, so short limits
// measure the scheduler. Must stay below testTimeout (vite.config.ts), so that a missing
// element still fails with its own message.
configure({ asyncUtilTimeout: 10_000 })

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }))
afterEach(() => server.resetHandlers())
afterAll(() => server.close())
