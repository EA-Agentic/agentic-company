import { useEffect, useRef, useState } from 'react';
import { readContextVersion } from './pendingReads';
import { ApiError } from './api';
import { ActionButton } from './Access';
import './CreationActions.css';

// Keep the original payload locked after a lost response. A new request
// must be a conscious choice after reviewing the workspace list.
export function useCreation() {
  const [uncertain, setUncertain] = useState(false);
  const context = useRef(0);
  const sending = useRef(false);
  const mounted = useRef(false);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; };
  }, []);
  function begin() {
    if (sending.current) return false;
    context.current = readContextVersion();
    sending.current = true;
    return true;
  }
  function failed(cause: unknown) {
    if (!(cause instanceof ApiError) || cause.status >= 500 || [0, 408, 409].includes(cause.status)) {
      setUncertain(true);
    }
  }
  const live = () => mounted.current && context.current === readContextVersion();
  return { live, uncertain, begin, failed, mounted, finish: () => { sending.current = false; },
    reset: () => setUncertain(false) };
}

export function CreationActions({ busy, uncertain, label, cancel, restart, error }: {
  busy: boolean; uncertain: boolean; label: string; cancel: () => void;
  restart: () => void; error: string;
}) {
  const alert = useRef<HTMLDivElement>(null);
  useEffect(() => { if (!busy && error) alert.current?.focus(); }, [busy, error]);
  return <>
    {error && <div role="alert" tabIndex={-1} ref={alert}>{error}
      {uncertain && <p>Check the list below before retrying. Retry sends the same values and request ID.</p>}
    </div>}
    <div className="creation-actions">
      <button type="button" disabled={busy} onClick={cancel}>Cancel</button>
      {uncertain && <button type="button" disabled={busy} onClick={restart}>Start a new request</button>}
      <ActionButton type="submit" disabled={busy}>{busy ? 'Saving…' : uncertain ? 'Retry same request' : label}</ActionButton>
    </div>
  </>;
}
