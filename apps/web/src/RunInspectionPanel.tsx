import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { ActionButton } from './Access';
import { api, ApiError, type ConversationTurn, type RunInspection as RunInspectionData, type RunStateEvent } from './api';
import { formatModelAmount } from './budgetAmounts';
import RunHistory from './RunHistory';
import { UiBadge } from './ui/Primitives';

const WorkbenchJobsPanel = lazy(() => import('./WorkbenchJobsPanel'));

function recordedStatus(run: RunInspectionData) {
    switch (run.state) {
        case 'queued': return 'Queued. Waiting for the worker.';
        case 'dispatching': return 'Running. A provider call may already have been sent.';
        case 'completed': return 'Run completed. Check the conversation for reply availability.';
        case 'cancelled': return 'Cancelled. Earlier calls may still have incurred usage.';
        case 'paused': return 'Paused at a recorded boundary. Review prior calls before continuing.';
        case 'unknown': return run.unknown_close
            ? 'The outcome remains unknown after budget reconciliation.'
            : 'Outcome unknown. Review usage and the reservation before requesting another run.';
        default: return 'Review the recorded state and history before continuing.';
    }
}

export default function RunInspectionPanel({ workspaceId, conversationId, turnId, runId, archived, onTurnChange }: {
    workspaceId: string;
    conversationId: string;
    turnId: string;
    runId: string;
    archived: boolean;
    onTurnChange: (turn: ConversationTurn) => void;
}) {
    const [open, setOpen] = useState(false);
    const [data, setData] = useState<RunInspectionData | null>(null);
    const [events, setEvents] = useState<RunStateEvent[]>([]);
    const [eventCursor, setEventCursor] = useState<number | null>(null);
    const [historyComplete, setHistoryComplete] = useState(false);
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    const [canceling, setCanceling] = useState(false);
    const [pausing, setPausing] = useState(false);
    const [receivedAt, setReceivedAt] = useState<number | null>(null);
    const [recentEventIds, setRecentEventIds] = useState<Set<number>>(() => new Set());
    const seenEventIds = useRef<Set<number> | null>(null);
    const inFlight = useRef(false);
    useEffect(() => { seenEventIds.current = null; setRecentEventIds(new Set()); setData(null); setEvents([]); setEventCursor(null); setHistoryComplete(false); setReceivedAt(null); }, [workspaceId, conversationId, turnId]);
    const writable = !archived && !loading && !error && !canceling && !pausing && !!data &&
        data.id === runId && !data.stop_requested && ['queued','dispatching'].includes(data.state);
    function failRead(cause: unknown) {
        if (cause instanceof ApiError && [401,403,404].includes(cause.status)) {
            setData(null);
            setEvents([]);
            setEventCursor(null);
            setReceivedAt(null);
        }
        setError(cause instanceof Error ? cause.message : 'Run details unavailable.');
    }
    async function refresh() {
        if (inFlight.current)
            return;
        inFlight.current = true;
        setLoading(true);
        setError('');
        try {
            const [inspection, page] = await Promise.all([
                api.inspectConversationRun(workspaceId, conversationId, turnId),
                api.conversationRunEvents(workspaceId, conversationId, turnId)
            ]);
            if (inspection.id !== runId) {
                setData(null);
                setEvents([]);
                setError('The run changed. Refresh responses to inspect the current attempt.');
                return;
            }
            const prior = seenEventIds.current;
            const animate = open && !document.hidden && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
            setRecentEventIds(new Set(prior && animate ? page.items.filter(item => !prior.has(item.id)).map(item => item.id) : []));
            seenEventIds.current = new Set([...(prior ?? []), ...page.items.map(item => item.id)]);
            setData(inspection);
            setEvents(page.items);
            setEventCursor(page.next_cursor);
            setHistoryComplete(page.history_complete);
            setReceivedAt(Date.now());
        }
        catch (cause) {
            failRead(cause);
        }
        finally {
            inFlight.current = false;
            setLoading(false);
        }
    }
    useEffect(() => {
        if (!open || !data || canceling || pausing || !['queued', 'dispatching'].includes(data.state))
            return;
        let polls = 0;
        const timer = window.setInterval(() => { if (document.hidden || polls >= 12 || inFlight.current)
            return; polls++; void refresh(); }, 5000);
        return () => window.clearInterval(timer);
    }, [open, data?.state, workspaceId, conversationId, turnId, canceling, pausing]);
    async function loadMore() {
        if (eventCursor === null || inFlight.current || loading || canceling || pausing || error)
            return;
        inFlight.current = true;
        setLoading(true);
        setError('');
        try {
            const page = await api.conversationRunEvents(workspaceId, conversationId, turnId, eventCursor);
            seenEventIds.current = new Set([...(seenEventIds.current ?? []), ...page.items.map(item => item.id)]);
            setRecentEventIds(new Set());
            setEvents(rows => [...rows, ...page.items.filter(item => !rows.some(previous => previous.id === item.id))]);
            setEventCursor(page.next_cursor);
            setHistoryComplete(page.history_complete);
        }
        catch (cause) {
            failRead(cause);
        }
        finally {
            inFlight.current = false;
            setLoading(false);
        }
    }
    async function cancel() {
        if (!writable || !data?.can_cancel || inFlight.current) return;
        setCanceling(true);
        try {
            onTurnChange(await api.cancelConversationRun(workspaceId, conversationId, turnId));
            await refresh();
        } catch (cause) {
            await refresh();
            setError(cause instanceof Error ? cause.message : 'Could not cancel this run');
        } finally {
            setCanceling(false);
        }
    }
    async function pause() {
        if (!writable || !data?.can_pause || inFlight.current) return;
        setPausing(true);
        try {
            onTurnChange(await api.pauseConversationRun(workspaceId, conversationId, turnId));
            await refresh();
        } catch (cause) {
            await refresh();
            setError(cause instanceof Error ? cause.message : 'Could not pause this run');
        } finally {
            setPausing(false);
        }
    }

    return <details className="run-inspection" onToggle={event => { setOpen(event.currentTarget.open); if (event.currentTarget.open && !canceling && !pausing)
        void refresh(); }}>
    <summary>Run details</summary>
    {loading && <p role="status">Loading run details…</p>}
    {error && <p role="alert">{error}</p>}
    <button type="button" disabled={loading || pausing || canceling} onClick={() => void refresh()}>Refresh run details</button>
    {data && <><p role="status">{recordedStatus(data)}</p><p><UiBadge domain="run" tone={data.state === 'completed' ? 'success' : ['unknown','failed','blocked','paused','cancelled'].includes(data.state) ? 'warning' : 'info'}>{data.state}</UiBadge>{data.blocked_reason ? ` · ${data.blocked_reason}` : ''}</p>
      {data.resume_from_run_id && <p>Continued from Run <code>{data.resume_from_run_id.slice(0, 12)}</code> · checkpoint <code>{data.resume_checkpoint_sha256?.slice(0, 12)}</code></p>}
      {data.resume_from_run_id && <RunHistory key={data.id} workspaceId={workspaceId} conversationId={conversationId} turnId={turnId} currentRunId={data.id}/>}
      {data.stop_requested && <p role="status">Stop requested. The current provider call will finish or be marked unknown; no new model or tool step will start.</p>}
      {!archived && data.can_pause === true && !data.stop_requested && ['queued','dispatching'].includes(data.state) && <ActionButton permission="edit" type="button" disabled={!writable}
        onClick={() => void pause()}>{data.state === 'queued' ? 'Pause queued run' : 'Pause after current call'}</ActionButton>}
      {!archived && data.can_cancel === true && !data.stop_requested && ['queued','dispatching'].includes(data.state) && <ActionButton permission="edit" type="button" disabled={!writable}
        onClick={() => void cancel()}>{data.state === 'queued' ? 'Cancel queued run' : 'Cancel after current call'}</ActionButton>}
      {receivedAt && <p>Last received: {new Date(receivedAt).toLocaleTimeString()}{error ? ' · last loaded snapshot' : ''}. Automatic checks are bounded and pause while this tab is hidden.</p>}
      <p>Usage: {data.input_tokens_used ?? 'unknown'} input / {data.output_tokens_used ?? 'unknown'} output tokens.</p>
      {data.usage_steps.length > 1 && <p>{data.usage_steps.length} model calls were recorded for this response.</p>}
      {data.configuration_pin?.identity.runtime_skill_activation && <p>
        Skill release {data.configuration_pin.identity.runtime_skill_activation.release_id}
        {' · '}Workspace runtime generation {data.configuration_pin.identity.runtime_skill_activation.generation}
      </p>}
      {!!data.prompt_skills?.revisions.length && <ul aria-label="Prompt Skills">{data.prompt_skills.revisions.map(skill=><li key={skill.slug}>
        {skill.slug} · v{skill.version} · <code>{skill.content_sha256.slice(0,12)}</code>
      </li>)}</ul>}
      {!!data.model_calls?.length && <ol aria-label="Model call evidence">{data.model_calls.map(call => <li key={call.sequence}>
        Call {call.sequence} · {call.state === 'not_sent' ? 'not sent' : call.state}
        {call.state === 'recorded' && <> · {call.input_tokens} input / {call.output_tokens} output tokens</>}
      </li>)}</ol>}
      {data.reservation && <p>Reserved: {formatModelAmount(data.reservation.reserved_microcredits ?? data.reservation.reserved_microusd, data.reservation.currency)} ·
        {data.unknown_close ? ` ${data.reservation.source === 'operator_reviewed_usage' ? 'Charge based on reviewed usage' : 'Full declared maximum charged to the Workspace budget'}: ${formatModelAmount(data.unknown_close.charged_microcredits ?? data.unknown_close.charged_microusd, data.unknown_close.currency)}` :
          data.reservation.actual_microcredits == null && data.reservation.actual_microusd == null ? ' Recorded cost unknown' :
          ` Recorded estimate: ${formatModelAmount(data.reservation.actual_microcredits ?? data.reservation.actual_microusd, data.reservation.currency)}`}.
        {' '}Rates are administrator declared, not a provider invoice.</p>}
      {data.tool_calls.length > 0 && <ul>{data.tool_calls.map(call => <li key={call.id}>
        {call.tool_key} · {call.state} · {new Date(call.created_at).toLocaleString()}
        {call.source_ref?.kind === 'https' && <> · <a href={call.source_ref.url} target="_blank" rel="noopener noreferrer">Open source URL</a></>}
        {call.source_ref?.kind === 'repository' && <> · Commit <code>{call.source_ref.revision_sha.slice(0,12)}</code></>}
        {call.source_ref?.kind === 'knowledge' && <> · Knowledge revision {call.source_ref.revision}</>}
        {call.source_ref?.kind === 'catalog' && <> · SKU <bdi>{call.source_ref.sku}</bdi> · {call.source_ref.status === 'found' ? 'Found' : 'Missing'} · receipt <code>{call.source_ref.report_sha256.slice(0,12)}</code></>}
      </li>)}</ul>}
      {data.tool_calls_truncated && <p>Only the first 50 tool calls are shown.</p>}
      {open && data.workbench_jobs_href && ['completed','paused'].includes(data.state) && <Suspense fallback={<p role="status">Loading Workbench controls…</p>}><WorkbenchJobsPanel key={data.id} workspaceId={workspaceId} conversationId={conversationId} turnId={turnId} runId={data.id}/></Suspense>}
      <h4>Run state history</h4>
      {!historyComplete && <p>The recorded history is incomplete. Earlier transitions may be missing.</p>}
      {events.length ? <ol>{events.map(event => <li key={event.id} className={recentEventIds.has(event.id) ? 'ux-run-event-enter' : undefined}>{event.state}
        {event.reason ? ` · ${event.reason}` : ''} · {new Date(event.created_at).toLocaleString()}</li>)}</ol> :
                <p>No recorded transitions.</p>}
      {eventCursor !== null && <button type="button" disabled={loading || !!error || canceling || pausing} onClick={() => void loadMore()}>Load more events</button>}
    </>}
  </details>;
}