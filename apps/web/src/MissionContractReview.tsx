import {useEffect, useState} from 'react';
import {ActionButton, useAccess} from './Access';
import {api, type ReviewedContract} from './api';

type MissionTarget = {workspaceId:string; missionId:string};

export default function MissionContractReview(target: MissionTarget) {
  const access = useAccess();
  if (!access) return null;
  return <CurrentContractReview key={[target.workspaceId,target.missionId,access.mode,access.role,
    access.role_source,access.edit,access.review].join(':')} {...target}/>;
}

function CurrentContractReview({workspaceId, missionId}: MissionTarget) {
  const [epoch, setEpoch] = useState(0);
  const [items, setItems] = useState<ReviewedContract[]>([]);
  const latest = items.at(-1);
  const previous = items.at(-2);
  const [error, setError] = useState('');
  useEffect(() => {
    let current = true;
    api.missionContracts(workspaceId, missionId).then(({items}) => {
      if (current) { setItems(items); setError(''); }
    }).catch(() => { if (current) setError('Contract review could not be loaded.'); });
    return () => { current = false; };
  }, [workspaceId, missionId, epoch]);

  if (error) return <p role="alert">{error} <button type="button" onClick={()=>setEpoch(n=>n+1)}>Refresh review</button></p>;
  if (!latest) return null;
  if (latest.state === 'approved' && (previous?.clarification || latest.contract.native_task_policy))
    return <><p role="status">{previous?.clarification ? 'Revised contract approved' : 'Contract approved'} · Revision {latest.revision}</p>
      {latest.contract.native_task_policy && <p><NativeTaskLimits contract={latest.contract}/></p>}</>;
  if (!latest.clarification && latest.state !== 'draft') return null;
  return <ContractReviewForm key={[latest.revision,latest.state,latest.contract_sha256,latest.coverage_sha256,previous?.coverage_sha256].join(':')} revision={latest} previous={previous} workspaceId={workspaceId}
    missionId={missionId} refresh={()=>setEpoch(n=>n+1)}/>;
}

function NativeTaskLimits({contract}: {contract: ReviewedContract['contract']}) {
  const limits = contract.native_task_policy;
  if (!limits) return null;
  const amount = new Intl.NumberFormat(undefined, {maximumFractionDigits: 6})
    .format(limits.max_reservation_millionths / 1_000_000);
  return <>Native Task limit per reservation: {amount} {limits.budget_unit === 'USD' ? 'USD' : 'Codex credits'}. Tools disabled.</>;
}

function ContractReviewForm({revision, previous, workspaceId, missionId, refresh}: {
  revision:ReviewedContract; previous?:ReviewedContract; workspaceId:string; missionId:string; refresh:()=>void;
}) {
  const access = useAccess();
  const [ids, setIds] = useState<string[]>([]);
  const [note, setNote] = useState('');
  const [edits, setEdits] = useState<Record<string,string>>({});
  const [criteria, setCriteria] = useState<Record<string,string>>({});
  const [confirmedDigest, setConfirmedDigest] = useState<string|null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const finding = revision.clarification;
  const requirements = revision.contract.requirements;
  const changed = requirements.some(item=>edits[item.id] !== undefined && edits[item.id].trim() !== item.statement);
  async function submit() {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      if (finding) {
        const updated = {...revision.contract,
          requirements:requirements.map(item=>({...item,statement:edits[item.id]?.trim() ?? item.statement})),
          criteria:revision.contract.criteria.map(item=>({...item,description:criteria[item.id]?.trim() ?? item.description}))};
        await api.reviseMissionContract(workspaceId, missionId, revision, note.trim(), updated, crypto.randomUUID());
      } else {
        await api.requestContractChanges(workspaceId, missionId, revision, ids, note.trim());
      }
      refresh();
    } catch { setError('Could not confirm the change. Refresh the review to check the current revision.'); }
    finally { setBusy(false); }
  }
  const priorCoverage = previous?.clarification ? previous.coverage : null;
  const coverage = revision.coverage ?? priorCoverage;
  const coverageDigest = revision.coverage_sha256 ?? (priorCoverage ? previous?.coverage_sha256 : null);
  const confirmed = Boolean(coverageDigest && confirmedDigest === coverageDigest);
  async function confirmReview() {
    if (!coverage || !confirmed || busy) return;
    setBusy(true);
    setError('');
    try {
      if (revision.coverage) await api.approveMissionContract(workspaceId, missionId, revision);
      else await api.confirmContractCoverage(workspaceId, missionId, revision, coverage);
      refresh();
    } catch { setError('Review could not be confirmed. Refresh the review to check the current revision.'); }
    finally { setBusy(false); }
  }
  return <details className="technical-details">
    <summary>{finding ? 'Clarification requested' : 'Review contract requirements'} · Revision {revision.revision}</summary>
    {revision.contract.native_task_policy && <p><NativeTaskLimits contract={revision.contract}/></p>}
    {finding && <p dir="auto">{finding.question}</p>}
    <fieldset disabled={busy}><legend>{finding?'Requirements to clarify':'Requirements under review'}</legend>
      {requirements.filter(item=>!finding || finding.requirement_ids.includes(item.id)).map(item=><div key={item.id}>
        {finding && access?.edit ? <label>Requirement {item.id}<textarea aria-label={'Requirement '+item.id} dir="auto" maxLength={1200} value={edits[item.id] ?? item.statement}
          onChange={event=>setEdits({...edits,[item.id]:event.target.value})}/></label>
          : <label>{!finding && access?.review && <input type="checkbox" checked={ids.includes(item.id)}
            onChange={event=>setIds(event.target.checked ? [...ids,item.id] : ids.filter(id=>id!==item.id))}/>}
            <span dir="auto">{item.id} · {item.statement}</span></label>}
      </div>)}
      {finding && access?.edit && revision.contract.criteria.filter(item=>finding.requirement_ids.includes(item.requirement_id)).map(item=>
        <label key={item.id}>Acceptance criterion {item.id}<textarea dir="auto" maxLength={1200}
          value={criteria[item.id] ?? item.description} onChange={event=>setCriteria({...criteria,[item.id]:event.target.value})}/></label>)}
    </fieldset>
    {(finding ? access?.edit : access?.review) && <>
      <label>{finding?'How was the conflict resolved?':'What needs clarification?'}<textarea dir="auto" value={note}
        maxLength={1200} disabled={busy} onChange={event=>setNote(event.target.value)}/></label>
      <ActionButton type="button" permission={finding?'edit':'review'}
        disabled={busy || note.trim().length<4 || (finding ? !changed || [...Object.values(edits),...Object.values(criteria)].some(value=>value.trim().length<4) : ids.length===0)}
        onClick={()=>void submit()}>{finding?'Submit revised draft':'Return draft for clarification'}</ActionButton>
    </>}
    {!finding && previous?.clarification && <section aria-label="Revised contract">
      <h4>Revised contract</h4>
      <p dir="auto">{previous.clarification.question}</p>
      <details><summary>Inspect the complete contract</summary>
        <pre style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{JSON.stringify(revision.contract,null,2)}</pre></details>
      {coverage ? <>
        <h5>{revision.coverage ? 'Recorded Task coverage' : 'Coverage proposed from the previous revision'}</h5>
        <ul>{coverage.map(item=><li key={item.target_kind+':'+item.target_id}>
          {item.target_id} · Checks {item.check_ids.join(', ')} · Tasks {item.task_ids.join(', ')}</li>)}</ul>
        {(revision.coverage ? access?.review : access?.edit) && <>
          <label><input type="checkbox" checked={confirmed} disabled={busy}
            onChange={event=>setConfirmedDigest(event.target.checked ? coverageDigest ?? null : null)}/>I reviewed the revised contract and its Task coverage.</label>
          <ActionButton type="button" permission={revision.coverage?'review':'edit'} disabled={busy || !confirmed}
            onClick={()=>void confirmReview()}>{revision.coverage?'Approve revised contract':'Confirm coverage for this revision'}</ActionButton>
        </>}
      </> : <p>A Task coverage map is required before this draft can be approved.</p>}
    </section>}
    {error && <p role="alert">{error} <button type="button" onClick={refresh}>Refresh review</button></p>}
  </details>;
}
