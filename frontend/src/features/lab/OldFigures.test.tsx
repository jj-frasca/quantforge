import { render } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'

import { OldFigures } from './OldFigures'

afterEach(() => vi.restoreAllMocks())

const at = (now: string) => {
  vi.spyOn(Date, 'now').mockReturnValue(Date.parse(now))
  return render(<OldFigures what="These scores are" since="2026-12-10T05:00:00Z" />).container
}

test('says how old the figures are after six days', () => {
  expect(at('2026-12-16T05:00:00Z')).toHaveTextContent(
    'These scores are 6 days old. They were last updated on 2026-12-10.',
  )
})

test('says nothing after a long weekend', () => {
  expect(at('2026-12-16T04:59:59Z')).toBeEmptyDOMElement()
})
