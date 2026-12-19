import { useEffect, useRef, useState } from 'react';
import { ActionButton, ActionForm } from './Access';
import { api, type BudgetCurrency, type ModelBudget } from './api';
import { formatBudgetUsd, formatModelAmount, parseBudgetUsd } from './budgetAmounts';
import UnknownModelRuns from './UnknownModelRuns';

export default function ModelBudgetPolicy({workspaceId}: {workspaceId: string}) {
  const [policy, setPolicy] = useState<ModelBudget | null>(null);
  const [currency, setCurrency] = useState<BudgetCurrency>('USD');
  const [value, setValue] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const generation = useRef(0);
  async function load() {
    const ticket = ++generation.current;
    try {
      const result = await api.modelBudget(workspaceId, currency);
      if (ticket !== generation.current) return;
      if (result.currency !== currency) throw new Error('The budget currency changed. Load this budget again.');
      const limit = currency === 'codex_credit' ? result.limit_microcredits : result.limit_microusd;
      setPolicy(result); setValue(limit == null ? '' : formatBudgetUsd(limit)); setError('');
    } catch (cause) {if (ticket === generation.current) {
      setPolicy(null); setValue(''); setError(cause instanceof Error ? cause.message : 'Unable to load budget');
    }}
  }
  useEffect(() => {setPolicy(null); void load(); return () => {generation.current++;};}, [workspaceId, currency]);
  const amount = parseBudgetUsd(value);
  const label = currency === 'USD' ? 'USD' : 'Codex credits';
  async function save() {
    if (!policy || policy.currency !== currency || amount === null || busy || error) return;
    setBusy(true); setError('');
    try {const result = await api.setModelBudget(workspaceId, amount, policy.version, currency); if(result.currency!==currency)throw new Error('Unexpected budget currency.');
      setPolicy(result);
      const saved=currency==='codex_credit'?result.limit_microcredits:result.limit_microusd;
      setValue(saved==null?'':formatBudgetUsd(saved));}
    catch (cause) {setError((cause instanceof Error ? cause.message : 'Unable to save budget') + ' Reload before retrying.');}
    finally {setBusy(false);}
  }
  return <section aria-label="Model budget">
    <h4>Model budget</h4>
    <p>Fixed Workspace limits for model runs. Recorded costs use the declared rates.</p>
    <label>Budget currency <select value={currency} disabled={busy} onChange={event => setCurrency(event.target.value === 'codex_credit' ? 'codex_credit' : 'USD')}>
      <option value="USD">USD</option><option value="codex_credit">Codex credits</option>
    </select></label>
    {error && <p role="alert">{error} <button type="button" onClick={() => void load()}>Reload budget</button></p>}
    {!policy || policy.currency !== currency ? <p role="status">Budget information is unavailable or loading.</p> : <>
      <p>{label} · Budget revision {policy.version}</p>
      <p>{policy.configured ? `Limit ${formatModelAmount(currency === 'codex_credit' ? policy.limit_microcredits : policy.limit_microusd, currency)} · Reserved ${formatModelAmount(currency === 'codex_credit' ? policy.reserved_microcredits : policy.reserved_microusd, currency)} · Recorded ${formatModelAmount(currency === 'codex_credit' ? policy.spent_microcredits : policy.spent_microusd, currency)}` : 'No budget configured.'}</p>
      <ActionForm permission="manage" onSubmit={event => {event.preventDefault(); void save();}}>
        <label>Fixed limit in {label} <input inputMode="decimal" value={value} maxLength={15} onChange={event => setValue(event.target.value)} placeholder="e.g. 25.00"/></label>
        <ActionButton permission="manage" type="submit" disabled={busy || !!error || amount === null}>{busy ? 'Saving…' : 'Save budget limit'}</ActionButton>
        {value && amount === null && <p>Enter an amount from 0 to 1,000,000 with up to six decimal places.</p>}
      </ActionForm>
    </>}
    <UnknownModelRuns workspaceId={workspaceId} onClosed={load}/>
  </section>;
}
