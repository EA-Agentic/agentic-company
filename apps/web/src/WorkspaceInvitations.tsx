import {useEffect, useRef, useState} from 'react';
import {useAccess} from './Access';
import {api, ApiError, setCSRFToken, type AuthSession, type MemberRole, type WorkspaceInvitation} from './api';
import {readContextVersion} from './pendingReads';
import {workspacePath} from './routes';
import './WorkspaceAdministration.css';

type RoleOption = {value:MemberRole; label:string; access:string};
type SharedLink = {id:string;href:string;expires:number};
type InvitationSecret = {id:string;token:string};

export function readInvitationFragment(fragment:string):InvitationSecret|null {
  const match = /^#workspace-invite=([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.([A-Za-z0-9_-]{43})$/.exec(fragment);
  return match ? {id:match[1],token:match[2]} : null;
}

export function InvitationLanding({invitation}:{invitation:InvitationSecret}) {
  const [auth,setAuth]=useState<AuthSession|null>(null);
  const [loading,setLoading]=useState(true);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const [unknown,setUnknown]=useState(false);
  const generation=useRef(0);
  const submitting=useRef(false);
  async function refresh(){
    const ticket=++generation.current;
    setLoading(true);setError('');setAuth(null);setCSRFToken(null);
    try {
      const session=await api.authSession();
      if(ticket!==generation.current)return;
      setAuth(session);setCSRFToken(session.csrf_token??null);
    } catch { if(ticket===generation.current)setError('Could not check the current sign-in.'); }
    finally {if(ticket===generation.current)setLoading(false);}
  }
  useEffect(()=>{
    void refresh();
    return()=>{++generation.current;};
  },[]);
  async function accept(){
    if(!auth?.authenticated||auth.mode!=='oidc'||submitting.current||unknown)return;
    const ticket=generation.current;
    submitting.current=true;setBusy(true);setError('');
    try {
      const result=await api.acceptWorkspaceInvitation(invitation.id,invitation.token);
      if(ticket===generation.current)window.location.assign(workspacePath(result.workspace_id));
    } catch(cause){
      if(ticket!==generation.current)return;
      const uncertain=!(cause instanceof ApiError)||cause.status===0||cause.status>=500;
      setUnknown(uncertain);
      setError(uncertain?'The acceptance result is unknown. Open your workspace directory to check access before trying again.':
        cause instanceof ApiError&&cause.status===401?'Sign in again and refresh your identity.':
        'Invitation unavailable for this account, expired, revoked or already used. Ask the administrator if you need a new invitation.');
    } finally {submitting.current=false;if(ticket===generation.current)setBusy(false);}
  }
  return <main className="content signin-page workspace-invitation-landing">
    <h1>Workspace invitation</h1>
    <p>Only the intended identity-provider account can accept this invitation. Acceptance grants the reviewed human role. Agent profiles are managed separately.</p>
    {loading&&<p role="status">Checking your sign-in…</p>}
    {error&&<p role="alert">{error}</p>}
    {!loading&&auth?.mode==='local'&&<p>Invitations require OIDC mode.</p>}
    {!loading&&auth?.mode==='oidc'&&!auth.authenticated&&<><a className="primary-button" href="/api/auth/login" target="_blank" rel="noopener noreferrer">Sign in in a new tab</a>
      <p>Return to this tab after sign-in, then refresh your identity. The invitation is not sent to the identity provider or saved in browser storage.</p></>}
    {!loading&&auth?.mode==='oidc'&&auth.authenticated&&<>
      <p>Signed in as <strong><bdi>{auth.display_name??'Current account'}</bdi></strong>.</p>
      <button type="button" disabled={busy||unknown} onClick={()=>void accept()}>Accept invitation</button>
    </>}
    <button type="button" disabled={loading||busy} onClick={()=>void refresh()}>Refresh sign-in</button>
    <a href="/">Open workspace directory</a>
  </main>;
}

export default function WorkspaceInvitations({workspaceId,roles,onChanged}:{workspaceId:string;roles:RoleOption[];onChanged:()=>void}) {
  const access=useAccess();
  const [items,setItems]=useState<WorkspaceInvitation[]>([]);
  const [cursor,setCursor]=useState<string|null>(null);
  const [subject,setSubject]=useState('');
  const [role,setRole]=useState<MemberRole>('viewer');
  const [duration,setDuration]=useState(86400);
  const [link,setLink]=useState<SharedLink|null>(null);
  const [historyChecked,setHistoryChecked]=useState(false);
  const [available,setAvailable]=useState(false);
  const [busy,setBusy]=useState(false);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState('');
  const [notice,setNotice]=useState('');
  const [revoking,setRevoking]=useState('');
  const [unknown,setUnknown]=useState(false);
  const generation=useRef(0);
  const submitting=useRef(false);
  const requestId=useRef('');
  const secretField=useRef<HTMLInputElement>(null);
  const refreshButton=useRef<HTMLButtonElement>(null);
  const revoked=useRef(false);
  useEffect(()=>{
    if(!busy&&!loading&&revoked.current){
      revoked.current=false;
      refreshButton.current?.focus();
    }
  },[busy,loading]);

  useEffect(()=>{
    if(!link)return;
    secretField.current?.focus();
    const timeout=window.setTimeout(()=>{
      setLink(null);setNotice('The link has expired. Refresh invitations for its current status.');
    },Math.max(0, link.expires*1000-Date.now()));
    return ()=>window.clearTimeout(timeout);
  },[link]);

  async function copyLink(){
    if(!link||!access?.manage||link.expires*1000<=Date.now())return;
    const context=readContextVersion();
    const ticket=generation.current;
    const current=()=>context===readContextVersion()&&ticket===generation.current&&secretField.current?.value===link.href;
    try{
      await navigator.clipboard.writeText(link.href);
      if(current())setNotice('Invitation link copied. Share it privately with the intended person.');
    }catch{
      if(current()){secretField.current?.select();setNotice('Select and copy the link manually.');}
    }
  }

  async function refresh(after?:string){
    if(!access?.manage||access.mode!=='oidc')return;
    setRevoking('');
    if(!after)setHistoryChecked(false);
    const ticket=++generation.current;
    setLoading(true);setError('');
    try {
      const page=await api.workspaceInvitations(workspaceId,after);
      if(ticket!==generation.current)return;
      if(page.items.some(item=>item.workspace_id!==workspaceId))throw new Error('Unexpected invitation scope');
      if(!after){
        setHistoryChecked(true);setAvailable(true);
        setLink(prior=>prior&&page.items.some(item=>item.id===prior.id&&item.state==='pending')?prior:null);
      }
      setItems(prior=>after?[...prior,...page.items]:page.items);setCursor(page.next_cursor);
    } catch(cause){
      if(ticket!==generation.current)return;
      const denied=cause instanceof ApiError&&[401,403,404].includes(cause.status);
      setError('Invitation history unavailable. Refresh access and try again.');
      setLink(null);setNotice('');
      if(!after||denied){setItems([]);setCursor(null);setAvailable(false);setHistoryChecked(false);}
      if(denied){setSubject('');requestId.current='';}
    }
    finally {if(ticket===generation.current)setLoading(false);}
  }
  useEffect(()=>{
    void refresh();
    const clear=()=>{++generation.current;setLink(null);setSubject('');setRole('viewer');setUnknown(false);
      requestId.current='';setRevoking('');setNotice('');setAvailable(false);setHistoryChecked(false);setItems([]);setCursor(null);setError('Access changed. Refresh invitations.');setLoading(false);setBusy(false);};
    window.addEventListener('agentic_company:session-expired',clear);
    window.addEventListener('agentic_company:permissions-refresh',clear);
    return()=>{++generation.current;window.removeEventListener('agentic_company:session-expired',clear);window.removeEventListener('agentic_company:permissions-refresh',clear);};
  },[workspaceId,access?.manage,access?.mode]);

  async function create(){
    if(!available||loading||!access?.manage||!subject||subject!==subject.trim()||submitting.current||unknown)return;
    submitting.current=true;setBusy(true);setError('');setNotice('');setLink(null);setHistoryChecked(false);
    const ticket=generation.current;
    if(!requestId.current)requestId.current=crypto.randomUUID();
    try {
      const created=await api.createWorkspaceInvitation(workspaceId,{request_id:requestId.current,subject,role,expires_in_seconds:duration});
      if(ticket!==generation.current)return;
      const url=new URL(created.invite_link);
      if(created.workspace_id!==workspaceId||created.subject!==subject||created.role!==role||
         created.state!=='pending'||created.expires_at-created.created_at!==duration||
         url.origin!==window.location.origin||url.pathname!=='/'||url.search||url.username||url.password||
         readInvitationFragment(url.hash)?.id!==created.id)throw new Error('Invalid invitation link');
      setLink({id:created.id,href:url.href,expires:created.expires_at});setSubject('');requestId.current='';
      setNotice('Invitation created. Copy the link now. It cannot be recovered.');
      await refresh();onChanged();
    } catch(cause){
      if(ticket!==generation.current)return;
      const uncertain=!(cause instanceof ApiError)||cause.status===0||cause.status>=500;
      setUnknown(uncertain||cause instanceof ApiError&&cause.status===409);
      setError(uncertain?'Creation result unknown. Refresh the invitation history; revoke any unwanted invitation before creating another.':
        cause instanceof ApiError&&cause.status===409?'Invitation or membership changed. Refresh history and inspect current access.':'Invitation creation failed. Check the exact subject and role.');
    } finally {submitting.current=false;setBusy(false);}
  }

  async function revoke(id:string){
    if(!access?.manage||!available||loading||submitting.current||id!==revoking||
       !items.some(item=>item.id===id&&item.state==='pending'))return;
    submitting.current=true;setBusy(true);setError('');setNotice('');
    const ticket=generation.current;
    try {
      setLink(null);
      const result=await api.revokeWorkspaceInvitation(workspaceId,id);
      if(result.workspace_id!==workspaceId||result.id!==id||result.state!=='revoked')throw new Error('Unexpected revocation result');
      if(ticket!==generation.current)return;
      revoked.current=true;setRevoking('');setNotice('Invitation revoked.');await refresh();onChanged();
    } catch(cause){if(ticket===generation.current){
      setRevoking('');setAvailable(false);
      setError(cause instanceof ApiError&&cause.status===409?'Invitation changed. Refresh history and check member access.':'Revocation unconfirmed. Refresh history before retrying.');
    }}
    finally {submitting.current=false;setBusy(false);}
  }

  if(!access?.manage||access.mode!=='oidc')return null;
  return <section aria-labelledby="workspace-invitations-heading">
    <h3 id="workspace-invitations-heading">Invite a person</h3>
    <p className="quiet">Enter the exact OIDC subject. The person must sign in as that identity. Share the one-time link privately. No email will be sent.</p>
    <form className="workspace-invitation-form" onSubmit={event=>{event.preventDefault();void create();}}>
      <label>Identity provider subject<input required maxLength={255} value={subject} disabled={busy||unknown||!available} onChange={event=>{setSubject(event.target.value);requestId.current='';}}/></label>
      <label>Role<select value={role} disabled={busy||unknown||!available} onChange={event=>{setRole(event.target.value as MemberRole);requestId.current='';}}>{roles.map(item=><option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
      <label>Expires after<select value={duration} disabled={busy||unknown||!available} onChange={event=>{setDuration(Number(event.target.value));requestId.current='';}}><option value={3600}>1 hour</option><option value={86400}>1 day</option><option value={604800}>7 days</option></select></label>
      <button type="submit" disabled={busy||loading||unknown||!available||!subject.trim()||subject!==subject.trim()}>Create invitation</button>
    </form>
    {subject!==subject.trim()&&<p role="alert">Remove leading or trailing spaces from the exact subject.</p>}
    <p className="quiet">{roles.find(item=>item.value===role)?.access}</p>
    {notice&&<p role="status">{notice}</p>}
    {error&&<p role="alert">{error}</p>}
    {link&&<div className="workspace-invitation-link">
      <label>One-time share link<input ref={secretField} readOnly autoComplete="off" value={link.href}/></label>
      <button type="button" onClick={()=>void copyLink()}>Copy link</button>
      <button type="button" onClick={()=>{setLink(null);setNotice('Link hidden. Revoke the invitation if a replacement is needed.');refreshButton.current?.focus();}}>Hide link</button>
    </div>}
    <button ref={refreshButton} type="button" disabled={busy||loading} onClick={()=>{setLink(null);setNotice('');void refresh();}}>Refresh invitations</button>
    {unknown&&<button type="button" disabled={busy||loading||!historyChecked} onClick={()=>{requestId.current='';setUnknown(false);setError('');}}>History reviewed — allow a new request</button>}
    {loading&&<p role="status">Loading invitations…</p>}
    {available&&!items.length&&!loading&&<p className="quiet">No invitations loaded.</p>}
    <ul className="workspace-member-list">{items.map(item=><li key={item.id}>
      <div><strong><bdi>{item.subject}</bdi></strong><small>{roles.find(option=>option.value===item.role)?.label??item.role} · {item.state}</small><small>
        {item.state==='accepted'?'Accepted':item.state==='revoked'?'Revoked':item.state==='expired'?'Expired':'Expires'}{' '}
        {new Date((item.accepted_at??item.revoked_at??item.expires_at)*1000).toLocaleString()}
      </small></div>
      {item.state==='pending'&&(revoking===item.id?<div className="workspace-member-actions"><button type="button" disabled={busy||loading||!available} onClick={()=>void revoke(item.id)}>Confirm revoke</button><button type="button" disabled={busy} onClick={()=>setRevoking('')}>Cancel</button></div>:<button type="button" disabled={busy||loading||!available} onClick={()=>setRevoking(item.id)}>Revoke</button>)}
    </li>)}</ul>
    {cursor&&<button type="button" disabled={busy||loading} onClick={()=>void refresh(cursor)}>Load older invitations</button>}
  </section>;
}
