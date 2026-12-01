// Synthetic source excerpt; hypothetical rights status lives in candidates.json.
import type { ReactNode } from 'react'

export function ReactBusyButton({ busy, children }: { busy: boolean; children: ReactNode }) {
  return <button type="submit" disabled={busy} aria-busy={busy}>{children}</button>
}
