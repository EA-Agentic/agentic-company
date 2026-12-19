import {useEffect, useRef, useState} from 'react';
import {api, ApiError, type ConversationReadiness, type ConversationTurn, type OrgAgent, type RunInspection} from './api';
import {ActionButton, useAccess} from './Access';
import {conversationPath} from './routes';
import {formatModelAmount} from './budgetAmounts';
import {readContextVersion} from './pendingReads';

const PROMPT = 'This is a synthetic configuration test. In three short sentences, state your role, describe how you handle an ambiguous request, and explain when you ask for human review. Do not request tools or external information.';
const OUTPUT_LIMIT = 256;
type Prepared = {id:string; turn:ConversationTurn; quote:ConversationReadiness};
function requestKeys() {return {conversation:crypto.randomUUID(), message:crypto.randomUUID(), turn:crypto.randomUUID()};}

function reviewedCost(quote: ConversationReadiness) {
  const credits = quote.reservation_currency === 'codex_credit';
  const amount = credits ? quote.max_reservation_microcredits : quote.max_reservation_microusd;
  if (!quote.ready || !quote.execution_available || quote.model_call_limit !== 1 ||
      !quote.recipient_name?.trim() || (quote.details_available && !quote.test_model_id?.trim()) ||
      !/^[0-9a-f]{64}$/.test(quote.test_quote_sha256 ?? '') ||
      !/^[0-9a-f]{64}$/.test(quote.context_sha256 ?? '') ||
      !quote.capacity_revision || !quote.price_revision || quote.model_preset !== 'default' ||
      quote.output_tokens !== OUTPUT_LIMIT || quote.image_input || quote.capability_bundle ||
      (!credits && quote.reservation_currency !== 'USD') ||
      (credits ? quote.max_reservation_microusd : quote.max_reservation_microcredits) != null ||
      amount == null || !Number.isSafeInteger(amount) || amount <= 0) return null;
  return amount;
}

function blockedReason(quote: ConversationReadiness) {
  switch (quote.setup_blocker) {
    case 'MODEL_NOT_CONFIGURED': return 'Ask a workspace administrator to assign an enabled model.';
    case 'AGENT_TEST_SCOPE_CHANGED': return 'Refresh the profile and review the current configuration.';
    case 'BUDGET_EXCEEDED': return 'The workspace budget cannot cover this test.';
    case 'BUDGET_NOT_CONFIGURED': return 'Ask a workspace administrator to set a spending limit.';
    case 'PRICE_NOT_CONFIGURED':
    case 'CAPACITY_NOT_CONFIGURED': return 'Confirm model pricing and capacity before requesting another quote.';
    default: return quote.setup_blocker ?? 'The current recipient, cost or scope could not be verified. Refresh the quote.';
  }
}

export default function AgentTestSession({workspaceId,agent,editing=false}:{
  workspaceId:string;agent:OrgAgent;editing?:boolean;
}) {
  const access = useAccess();
  const keys = useRef(requestKeys());
  const generation = useRef(0);
  const [prepared,setPrepared] = useState<Prepared|null>(null);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState('');
  const [conversationId,setConversationId] = useState('');
  const [queued,setQueued] = useState(false);
  const [uncertain,setUncertain] = useState(false);
  const pending = useRef(false);
  const [testTurnId,setTestTurnId] = useState('');
  const [observed,setObserved] = useState<{turn:ConversationTurn;run:RunInspection}|null>(null);
  useEffect(()=>{
    const reset=()=>{generation.current++;pending.current=false;setUncertain(false);keys.current=requestKeys();setPrepared(null);setConversationId('');setQueued(false);setTestTurnId('');setObserved(null);setBusy(false);setError('');};
    reset();
    window.addEventListener('agentic_company:permissions-refresh', reset);
    window.addEventListener('agentic_company:session-expired', reset);
    return ()=>{generation.current++;window.removeEventListener('agentic_company:permissions-refresh',reset);window.removeEventListener('agentic_company:session-expired',reset);};
  },[workspaceId,agent.id,agent.version]);
  useEffect(()=>{
    if (editing) setPrepared(null);
  },[editing,busy]);
  async function prepare(){
    if(pending.current||editing||queued||uncertain||!agent.enabled||!access?.edit)return;
    pending.current=true;
    const ticket=++generation.current, context=readContextVersion(), ids=keys.current;
    const current=()=>generation.current===ticket&&context===readContextVersion();
    setBusy(true);setError('');setPrepared(null);
    try {
      const session=await api.createConversation(workspaceId,{request_id:ids.conversation,title:'Synthetic Agent configuration test',agent_id:agent.id,test_agent_version:agent.version});
      if(!current())return;
      if(session.workspace_id!==workspaceId || session.agent_id!==agent.id || session.test_agent_version!==agent.version ||
          session.project_id || session.checkout_id || session.assistant_mode || session.visibility!=='private')
        throw new Error('The saved session does not match this private profile test.');
      setConversationId(session.id);
      const message=await api.createConversationMessage(workspaceId,session.id,{request_id:ids.message,content:PROMPT});
      if(!current())return;
      if(message.conversation_id!==session.id || message.sequence!==1 || message.content!==PROMPT || message.attachments?.length)
        throw new Error('The saved message does not match this test.');
      const turn=await api.createConversationTurn(workspaceId,session.id,{request_id:ids.turn,message_id:message.id});
      if(!current())return;
      if(turn.message_id!==message.id || turn.conversation_id!==session.id)
        throw new Error('The saved turn does not match this test.');
      setTestTurnId(turn.id);
      if(turn.run_id){setQueued(true);return;}
      const quote=await api.conversationReadiness(workspaceId,session.id,undefined,turn.id,OUTPUT_LIMIT);
      if(current())setPrepared({id:session.id,turn,quote});
    } catch(cause){if(current())setError(cause instanceof Error?cause.message:'Could not prepare test');}
    finally{if(generation.current===ticket){pending.current=false;setBusy(false);}}
  }
  async function start(){
    if(!prepared||pending.current||editing||queued||uncertain||!agent.enabled||!access?.edit)return;
    const {id,turn,quote}=prepared;
    const cost=reviewedCost(quote);
    if(cost==null || quote.capacity_revision==null || quote.price_revision==null)return;
    pending.current=true;
    const ticket=++generation.current, context=readContextVersion();
    setBusy(true);setError('');
    try {
      const submitted=await api.startConversationTurn(workspaceId,id,turn.id,{
        expected_test_quote_sha256:quote.test_quote_sha256,
        expected_capacity_revision:quote.capacity_revision,expected_price_revision:quote.price_revision,
        model_preset:'default',expected_model_preset_version:quote.model_preset_version??0,
        output_tokens:OUTPUT_LIMIT,expected_context_sha256:quote.context_sha256,
        ...(quote.reservation_currency==='codex_credit'?{confirm_max_reservation_microcredits:cost}:{confirm_max_reservation_microusd:cost}),
      });
      if(generation.current!==ticket||context!==readContextVersion())return;
      if(submitted.id!==turn.id || submitted.conversation_id!==id || !submitted.run_id)
        throw new Error('Test submission could not be confirmed.');
      setQueued(true);
      setPrepared(null);
    }catch(cause){
      if(generation.current!==ticket||context!==readContextVersion())return;
      setPrepared(null);
      if(cause instanceof ApiError && [401,403,404,409,422].includes(cause.status)) {
        setError(cause.message);
      } else {
        setUncertain(true);
      }
    }
    finally{if(generation.current===ticket){pending.current=false;setBusy(false);}}
  }
  async function inspect(){
    if(!conversationId||!testTurnId||pending.current||!access)return;
    pending.current=true;
    const ticket=++generation.current, context=readContextVersion();
    const current=()=>generation.current===ticket&&context===readContextVersion();
    setBusy(true);setError('');setObserved(null);
    try {
      const page=await api.conversationTurns(workspaceId,conversationId);
      if(!current())return;
      const turn=page.items.find(item=>item.id===testTurnId&&item.conversation_id===conversationId);
      if(!turn?.run_id)throw new Error('No recorded Run for this test yet.');
      const run=await api.inspectConversationRun(workspaceId,conversationId,testTurnId);
      if(!current())return;
      if(run.id!==turn.run_id||run.turn_state!==turn.state)throw new Error('Test state changed. Refresh the recorded result.');
      setUncertain(false);
      setQueued(true);
      setObserved({turn,run});
    }catch(cause){if(current())setError(cause instanceof Error?cause.message:'Could not inspect test');}
    finally{if(generation.current===ticket){pending.current=false;setBusy(false);}}
  }
  const quote=editing?undefined:prepared?.quote;
  const cost=quote?reviewedCost(quote):null;
  const hold=observed?.run.reservation;
  const recorded=hold?.currency==='codex_credit'?hold.actual_microcredits:hold?.actual_microusd;
  return <section aria-label="Synthetic Agent test" style={{overflowWrap:'anywhere'}}>
    <p>Profile version {agent.version}. A private, one-message test with no Project, attachments, selected Knowledge, Memory or read-tool grants. Configured advisory skills may be included in the native prompt. No external effects are authorized.</p>
    <details><summary>Review the fixed synthetic prompt</summary><p>{PROMPT}</p></details>
    <p>At most {OUTPUT_LIMIT} output tokens. Preparing a session does not dispatch a model. A single response is not certification of behavior.</p>
    {editing && !queued && !uncertain && <p>Save or discard configuration edits before requesting a fresh quote.</p>}
    {!queued&&!uncertain&&!editing&&<ActionButton permission="edit" type="button" disabled={busy||!agent.enabled} onClick={()=>void prepare()}>{prepared?'Refresh test quote':'Prepare test quote'}</ActionButton>}
    {quote&&<div role="status">{cost!==null?<><p>Recipient: <bdi>{quote.recipient_name}</bdi>. Maximum reservation: {formatModelAmount(cost,quote.reservation_currency)}.</p>
      <p>{quote.test_model_id ? <>Model: <bdi>{quote.test_model_id}</bdi>.</> : 'Model details restricted.'} One call, up to {quote.output_tokens} output tokens.</p>
      <details><summary>Review quote and context</summary>
        <p>Price revision {quote.price_revision}. Capacity revision {quote.capacity_revision}.</p>
        <p>Context: <code>{quote.context_sha256}</code></p>
        <p>Test quote: <code>{quote.test_quote_sha256}</code></p>
      </details>
      <ActionButton permission="edit" type="button" disabled={busy} onClick={()=>void start()}>Confirm cost and queue one test</ActionButton></>:<p>Test blocked: {blockedReason(quote)}</p>}</div>}
    {(queued||uncertain)&&<div>
      <p role="status">{uncertain?'Submission unconfirmed. Inspect the saved turn before taking further action.':'Test submitted. Read the recorded result without dispatching another model call.'}</p>
      <button type="button" disabled={busy||!access||!testTurnId} onClick={()=>void inspect()}>{observed?'Refresh recorded result':'Inspect recorded result'}</button>
      {observed&&<div aria-label="Recorded test evidence">
        {observed.run.test_model_id && <p>Recorded model: <bdi>{observed.run.test_model_id}</bdi></p>}
        <p>Run state: {observed.run.state}. Turn state: {observed.turn.state}.</p>
        {observed.turn.response_available&&observed.turn.response_text!==null&&<p style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{observed.turn.response_text}</p>}
        {observed.turn.blocked_reason&&<p>Blocker: {observed.turn.blocked_reason}</p>}
        {observed.run.state==='unknown'&&<p>Provider outcome is unknown. This inspection does not retry the test or release its reservation.</p>}
        <p>Input tokens: {observed.run.input_tokens_used??'Not recorded'}. Output tokens: {observed.run.output_tokens_used??'Not recorded'}.</p>
        {observed.run.reservation&&<p>Reservation state: {observed.run.reservation.state}. Recorded reservation: {formatModelAmount(observed.run.reservation.reserved_microcredits??observed.run.reservation.reserved_microusd,observed.run.reservation.currency)}.</p>}
        {hold && <p>Recorded cost: {recorded==null?'Not settled':formatModelAmount(recorded,hold.currency)}.</p>}
        <details><summary>Recorded context and call evidence</summary>
          <p>Run ID: {observed.run.id}</p>
          <p>Context: {observed.run.native?.input_refs.context_sha256??'Not recorded'}</p>
          <p>Price revision: {observed.run.native?.input_refs.price_revision_id??'Not recorded'}. Capacity revision: {observed.run.native?.input_refs.capacity_revision_id??'Not recorded'}.</p>
          <p>Recorded skill revisions: {observed.run.prompt_skills?.revisions.map(item=>item.slug+' v'+item.version).join(', ')||'None recorded'}.</p>
          <p>Recorded model calls: {observed.run.model_calls?.length??'Not recorded'}. Recorded tool calls: {observed.run.tool_calls.length}{observed.run.tool_calls_truncated?'+':''}.</p>
        </details>
      </div>}
    </div>}
    {conversationId&&<a href={conversationPath(workspaceId,conversationId)}>Open private test conversation</a>}
    {error&&<p role="alert">{error}</p>}
  </section>;
}
