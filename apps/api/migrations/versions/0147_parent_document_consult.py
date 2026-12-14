"""Pin a selected child document to a scoped parent consultation."""

from alembic import op
import sqlalchemy as sa

revision = "0147_parent_document_consult"
down_revision = "0146_native_document_proofs"
branch_labels = None
depends_on = None

# The API first checks the complete document/return authorization in application
# code. Its database pin is a conservative equality fence over the bounded profile.
# Only the API may obtain a new pin. Workers can consume only an existing exact pin.
PROOF = """
CREATE FUNCTION public.agentic_company_parent_doc_proof(wid text, cid text, ret text, actor text)
RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $f$
DECLARE
    snapshot jsonb; original_run text; admitted boolean; members jsonb; principal text; member_role text;
    native_pin jsonb; decision jsonb; contract_pin jsonb; item record;
BEGIN
    SELECT jsonb_build_array(to_jsonb(x), to_jsonb(l), to_jsonb(childreq),
              to_jsonb(d), to_jsonb(rv), a.sha256, a.visibility, a.owner_principal_id,
              to_jsonb(p), to_jsonb(t), to_jsonb(m), to_jsonb(ap), to_jsonb(lead)-'worker_lock',
              to_jsonb(g)-'worker_lock', to_jsonb(rel), to_jsonb(cv), to_jsonb(msg),
              to_jsonb(tr), to_jsonb(r), to_jsonb(c), to_jsonb(s), to_jsonb(e),
              req.from_agent_id,req.to_agent_id,req.purpose,req.expected_result, actor),
           r.id, d.source_refs_json::jsonb->'task_delivery' ? 'native_admission',
           jsonb_build_array(actor,x.receipt_json::jsonb->>'issued_by',d.created_by,rv.reviewer)
      INTO snapshot,original_run,admitted,members
      FROM public.mission_task_consultations q
      JOIN public.collaboration_requests req ON req.workspace_id=wid AND req.id=q.collaboration_id AND req.kind='consult'
      JOIN public.mission_task_document_returns x ON x.id=ret AND x.workspace_id=wid AND x.mission_id=q.mission_id
           AND q.delegation_return_id IS NULL AND x.parent_task_id=q.task_id
      JOIN public.mission_task_interactions l ON l.workspace_id=wid AND l.collaboration_id=x.collaboration_id
           AND l.mission_id=q.mission_id AND l.task_id=x.parent_task_id AND l.child_task_id=x.child_task_id AND l.state='returned'
      JOIN public.collaboration_requests childreq ON childreq.workspace_id=wid AND childreq.id=l.collaboration_id
           AND childreq.state='accepted' AND childreq.kind='delegate' AND childreq.hops=1
      JOIN public.mission_tasks p ON p.workspace_id=wid AND p.id=x.parent_task_id AND p.mission_id=q.mission_id
      JOIN public.mission_tasks t ON t.workspace_id=wid AND t.id=x.child_task_id AND t.mission_id=q.mission_id
      JOIN public.organization_agents lead ON lead.workspace_id=wid AND lead.id=p.owner_agent_id AND lead.enabled
      JOIN public.organization_agents g ON g.workspace_id=wid AND g.id=t.owner_agent_id AND g.enabled
      JOIN public.organization_relations rel ON rel.workspace_id=wid AND rel.source_id=lead.id AND rel.target_id=g.id AND rel.kind='delegates_to'
      JOIN public.mission_document_outputs d ON d.workspace_id=wid AND d.id=x.output_id AND d.task_id=t.id AND d.mission_id=q.mission_id
      JOIN public.mission_document_reviews rv ON rv.workspace_id=wid AND rv.output_id=d.id AND rv.review_version=x.review_version
           AND rv.decision='accepted' AND rv.artifact_sha256=d.content_sha256 AND d.review_version=rv.review_version
      JOIN public.managed_artifacts a ON a.workspace_id=wid AND a.id=d.artifact_id AND a.status='active'
           AND a.visibility='workspace' AND a.owner_principal_id=d.created_by AND a.sha256=d.content_sha256
           AND a.size_bytes=octet_length(a.content) AND a.size_bytes BETWEEN 1 AND 2500
           AND encode(sha256(a.content),'hex')=d.content_sha256
      JOIN public.missions m ON m.workspace_id=wid AND m.id=q.mission_id
      JOIN public.mission_approvals ap ON ap.workspace_id=wid AND ap.mission_id=m.id AND ap.plan_sha256=d.task_plan_sha256
      JOIN public.conversation_turns tr ON tr.workspace_id=wid AND tr.id=d.turn_id AND tr.run_id=d.run_id AND tr.state='completed'
      JOIN public.conversations cv ON cv.workspace_id=wid AND cv.id=tr.conversation_id AND cv.id=d.conversation_id AND cv.owner_principal_id=d.created_by
      JOIN public.conversation_messages msg ON msg.workspace_id=wid AND msg.id=tr.message_id AND msg.conversation_id=cv.id AND msg.sequence=1
      JOIN public.model_runs r ON r.workspace_id=wid AND r.id=d.run_id AND r.agent_id=g.id AND r.state='completed'
      JOIN public.model_run_calls c ON c.workspace_id=wid AND c.run_id=r.id AND c.sequence=1
      JOIN public.model_budget_reservations s ON s.workspace_id=wid AND s.run_id=r.id AND s.state='settled'
      JOIN public.mission_task_events e ON e.workspace_id=wid AND e.task_id=t.id AND e.id=d.source_refs_json::jsonb->'task_delivery'->>'attempt_start_event_id'
     WHERE q.workspace_id=wid AND q.collaboration_id=cid AND req.mission_id=m.id
       AND req.from_agent_id=lead.id AND req.to_agent_id=g.id AND childreq.from_agent_id=lead.id AND childreq.to_agent_id=g.id
       AND tr.response_text IS NOT NULL AND encode(sha256(convert_to(tr.response_text,'UTF8')),'hex')=d.content_sha256
       AND r.tool_grant_id IS NULL AND r.reference_claims_json IS NULL AND r.resume_from_run_id IS NULL
       AND r.attachment_manifest_sha256 IS NULL AND r.prompt_skill_pins_json IS NULL
       AND g.skill_ids_json::jsonb='[]' AND d.source_refs_json::jsonb->'initial'->>'state'='current'
       AND jsonb_array_length(d.source_refs_json::jsonb->'initial'->'items')=1
       AND d.source_refs_json::jsonb->'initial'->'items'->0->>'kind'='history'
       AND NOT EXISTS (SELECT 1 FROM public.model_run_calls extra WHERE extra.run_id=r.id AND extra.sequence<>1)
       AND NOT EXISTS (SELECT 1 FROM public.conversation_compactions cc WHERE cc.target_message_id=msg.id)
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_document_returns newer WHERE newer.collaboration_id=l.collaboration_id AND newer.generation>x.generation)
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_delegation_returns advisory WHERE advisory.collaboration_id=l.collaboration_id)
       AND NOT EXISTS (SELECT 1 FROM public.mission_document_outputs newer WHERE newer.workspace_id=wid AND newer.task_id=t.id AND newer.id<>d.id AND (newer.revision,newer.id)>(d.revision,d.id))
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_interactions other WHERE other.workspace_id=wid AND other.collaboration_id<>l.collaboration_id AND (other.task_id IN (p.id,t.id) OR other.child_task_id IN (p.id,t.id)) AND EXISTS (SELECT 1 FROM public.collaboration_requests cr WHERE cr.id=other.collaboration_id AND cr.kind='delegate'))
       AND NOT EXISTS (SELECT 1 FROM public.project_mission_links a WHERE a.workspace_id=wid AND a.mission_id=m.id)
       AND NOT EXISTS (SELECT 1 FROM public.project_task_links a WHERE a.workspace_id=wid AND a.task_id IN (t.id,p.id))
       AND NOT EXISTS (SELECT 1 FROM public.project_conversations a WHERE a.workspace_id=wid AND a.conversation_id=cv.id)
       AND NOT EXISTS (SELECT 1 FROM public.project_model_runs a WHERE a.workspace_id=wid AND a.run_id=r.id)
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_events ee WHERE ee.workspace_id=wid AND ee.task_id=t.id AND ee.event_kind IN ('started','advisory_dispatched') AND ee.to_state='active' AND ee.version>e.version)
     FOR SHARE OF x,l,childreq,d,rv,a,p,t,m,ap,lead,g,rel,cv,msg,tr,r,c,s,e NOWAIT;
    IF NOT FOUND THEN RETURN NULL; END IF;
    SELECT to_jsonb(b) INTO native_pin FROM public.mission_task_native_admissions b WHERE b.workspace_id=wid AND b.run_id=original_run FOR SHARE NOWAIT;
    IF admitted <> (native_pin IS NOT NULL) THEN RETURN NULL; END IF;
    -- A reviewed document is consumed after the delegation has transitioned from
    -- child_created to returned. Verify the settled admission and its return
    -- here; the provider-send predicate correctly rejects this terminal link.
    IF admitted AND (NOT public.agentic_company_native_sources_current(wid,original_run)
        OR NOT EXISTS (
            SELECT 1 FROM public.mission_task_native_admissions b
            JOIN public.mission_task_document_returns x ON x.id=ret AND x.workspace_id=b.workspace_id
                 AND x.collaboration_id=b.collaboration_id AND x.mission_id=b.mission_id
                 AND x.child_task_id=b.task_id AND x.parent_task_id=b.parent_task_id
            JOIN public.mission_document_outputs d ON d.id=x.output_id AND d.run_id=b.run_id
                 AND d.turn_id=b.turn_id AND d.conversation_id=b.conversation_id AND d.created_by=b.actor
            JOIN public.mission_tasks p ON p.id=b.parent_task_id AND p.state='active' AND p.owner_agent_id=b.parent_agent_id
                 AND p.attempts=b.parent_attempt AND p.version=b.parent_task_version
                 AND (p.owner_principal_id IS NULL OR p.owner_principal_id=b.actor)
            JOIN public.mission_tasks t ON t.id=b.task_id AND t.owner_agent_id=b.agent_id
                 AND t.version=b.task_version AND t.attempts=b.task_attempt AND t.plan_sha256=b.plan_sha256
                 AND t.contract_revision=b.contract_revision AND t.contract_sha256=b.contract_sha256
            JOIN public.mission_contract_revisions cr ON cr.workspace_id=wid AND cr.mission_id=b.mission_id
                 AND cr.revision=b.contract_revision AND cr.state='approved' AND cr.contract_sha256=b.contract_sha256
            WHERE b.workspace_id=wid AND b.run_id=original_run
                AND NOT EXISTS (SELECT 1 FROM public.mission_task_dependencies dep WHERE dep.task_id=b.task_id)
                AND NOT EXISTS (SELECT 1 FROM public.mission_task_consultations followup WHERE followup.task_id=b.task_id)
        )) THEN RETURN NULL; END IF;
    IF EXISTS (SELECT 1 FROM public.mission_task_native_continuations cont WHERE cont.workspace_id=wid AND (cont.root_run_id=original_run OR cont.run_id=original_run)) THEN RETURN NULL; END IF;
    SELECT to_jsonb(n) INTO decision FROM public.native_decisions n WHERE n.workspace_id=wid AND n.run_id=original_run FOR SHARE NOWAIT;
    IF decision IS NOT NULL AND (decision->>'kind' <> 'final' OR jsonb_array_length(coalesce((decision->>'decision_json')::jsonb->'output_refs','[]'))<>0) THEN RETURN NULL; END IF;
    SELECT to_jsonb(cr) INTO contract_pin FROM public.mission_contract_revisions cr
      JOIN public.mission_task_consultations q ON q.workspace_id=wid AND q.mission_id=cr.mission_id AND q.collaboration_id=cid
      WHERE cr.workspace_id=wid AND cr.state='approved' ORDER BY cr.revision DESC LIMIT 1 FOR SHARE OF cr NOWAIT;
    FOR item IN SELECT DISTINCT value FROM jsonb_array_elements_text(members) ORDER BY value LOOP
        principal := item.value;
        IF principal='local-operator' THEN CONTINUE; END IF;
        SELECT role INTO member_role FROM public.security_workspace_members WHERE workspace_id=wid AND principal_id=principal FOR SHARE NOWAIT;
        IF NOT FOUND THEN RETURN NULL; END IF;
        snapshot := snapshot || jsonb_build_array(principal,member_role);
    END LOOP;
    RETURN encode(sha256(convert_to(jsonb_build_array(snapshot,native_pin,decision,contract_pin)::text,'UTF8')),'hex');
EXCEPTION WHEN lock_not_available OR data_exception THEN RETURN NULL;
END; $f$;
"""

PAYLOAD = """
CREATE FUNCTION public.agentic_company_parent_doc_context(wid text, cid text)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $f$
DECLARE result jsonb;
BEGIN
    SELECT jsonb_build_object('child_task_id',x.child_task_id,'receipt_sha256',x.receipt_sha256,'answer',convert_from(a.content,'UTF8'))
      INTO result FROM public.parent_document_consultations b
      JOIN public.mission_task_document_returns x ON x.id=b.return_id AND x.workspace_id=wid
      JOIN public.mission_document_outputs d ON d.workspace_id=wid AND d.id=x.output_id
      JOIN public.managed_artifacts a ON a.workspace_id=wid AND a.id=d.artifact_id
      JOIN public.mission_task_consultations q ON q.workspace_id=wid AND q.collaboration_id=cid
      JOIN public.collaboration_requests req ON req.workspace_id=wid AND req.id=q.collaboration_id
      JOIN public.collaboration_runs cr ON cr.workspace_id=wid AND cr.collaboration_id=req.id
      WHERE b.collaboration_id=cid AND (session_user='agentic_company_api' OR
             (req.state='pending' AND q.state='waiting' AND cr.attempts>0)) AND b.authority_sha256=public.agentic_company_parent_doc_proof(wid,cid,x.id,b.actor);
    IF result IS NULL AND EXISTS (SELECT 1 FROM public.parent_document_consultations b JOIN public.mission_task_consultations q ON q.collaboration_id=b.collaboration_id WHERE q.workspace_id=wid AND b.collaboration_id=cid) THEN
        RETURN '{}'::jsonb;
    END IF;
    RETURN result;
EXCEPTION WHEN lock_not_available OR data_exception THEN RETURN '{}'::jsonb;
END; $f$;
"""


CURRENT = """
CREATE FUNCTION public.agentic_company_parent_doc_current(wid text, cid text)
RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $f$
    SELECT NOT EXISTS (SELECT 1 FROM public.parent_document_consultations b JOIN public.mission_task_consultations q ON q.collaboration_id=b.collaboration_id WHERE q.workspace_id=wid AND b.collaboration_id=cid)
        OR coalesce(public.agentic_company_parent_doc_context(wid,cid) ? 'receipt_sha256',false)
$f$;
"""


CLAIM_ARGS = "(text,text,text,text,text,integer,integer)"
CLAIM = """
CREATE FUNCTION public.agentic_company_claim_advisory_model(
    handoff_id text, new_run_id text, snapshot text, price_id text, capacity_id text,
    input_bound integer, output_bound integer) RETURNS text LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp AS $f$
DECLARE handoff record;
BEGIN
    SELECT workspace_id, collaboration_id INTO handoff FROM public.advisory_model_handoffs
      WHERE id=handoff_id FOR UPDATE;
    IF NOT FOUND THEN RETURN 'ADVISORY_CLAIM_STALE'; END IF;
    IF NOT public.agentic_company_parent_doc_current(handoff.workspace_id,handoff.collaboration_id) THEN
        RETURN 'ADVISORY_CONTEXT_CHANGED';
    END IF;
    RETURN public.agentic_company_claim_advisory_without_document(handoff_id,new_run_id,snapshot,price_id,capacity_id,input_bound,output_bound);
END; $f$;
"""


def upgrade():
    op.create_table(
        "parent_document_consultations",
        sa.Column(
            "collaboration_id",
            sa.String(36),
            sa.ForeignKey("mission_task_consultations.collaboration_id"),
            primary_key=True,
        ),
        sa.Column(
            "return_id",
            sa.String(36),
            sa.ForeignKey("mission_task_document_returns.id"),
            nullable=False,
            unique=True,
        ),
        sa.Column("actor", sa.String(255), nullable=False),
        sa.Column("authority_sha256", sa.String(64), nullable=False),
    )
    if op.get_bind().dialect.name == "postgresql":
        op.execute(PROOF)
        op.execute(PAYLOAD)
        op.execute(CURRENT)
        op.execute(
            "ALTER FUNCTION public.agentic_company_claim_advisory_model"
            + CLAIM_ARGS
            + " RENAME TO agentic_company_claim_advisory_without_document"
        )
        op.execute(CLAIM)
        op.execute(
            "REVOKE ALL ON FUNCTION public.agentic_company_claim_advisory_model"
            + CLAIM_ARGS
            + " FROM PUBLIC"
        )
        op.execute(
            "REVOKE ALL ON FUNCTION public.agentic_company_claim_advisory_without_document"
            + CLAIM_ARGS
            + " FROM PUBLIC"
        )
        op.execute(
            """DO $f$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
          REVOKE ALL ON FUNCTION public.agentic_company_claim_advisory_without_document(text,text,text,text,text,integer,integer) FROM agentic_company_model_worker;
          GRANT EXECUTE ON FUNCTION public.agentic_company_claim_advisory_model(text,text,text,text,text,integer,integer) TO agentic_company_model_worker;
        END IF; END; $f$"""
        )
        for func in (
            "parent_doc_proof(text,text,text,text)",
            "parent_doc_context(text,text)",
            "parent_doc_current(text,text)",
        ):
            op.execute("REVOKE ALL ON FUNCTION public.agentic_company_" + func + " FROM PUBLIC")
        op.execute(
            """DO $f$ BEGIN
          IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_api') THEN REVOKE UPDATE, DELETE ON public.parent_document_consultations FROM agentic_company_api; GRANT SELECT, INSERT ON public.parent_document_consultations TO agentic_company_api; GRANT EXECUTE ON FUNCTION public.agentic_company_parent_doc_proof(text,text,text,text),public.agentic_company_parent_doc_context(text,text) TO agentic_company_api; END IF;
          IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_advisory_worker') THEN GRANT EXECUTE ON FUNCTION public.agentic_company_parent_doc_context(text,text) TO agentic_company_advisory_worker; END IF;
          IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN GRANT EXECUTE ON FUNCTION public.agentic_company_parent_doc_current(text,text) TO agentic_company_model_worker; END IF;
        END; $f$"""
        )


def downgrade():
    if (
        op.get_bind()
        .execute(sa.text("SELECT 1 FROM parent_document_consultations LIMIT 1"))
        .first()
    ):
        raise RuntimeError("Cannot downgrade while parent document consultation receipts exist")
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP FUNCTION public.agentic_company_claim_advisory_model" + CLAIM_ARGS)
        op.execute(
            "ALTER FUNCTION public.agentic_company_claim_advisory_without_document"
            + CLAIM_ARGS
            + " RENAME TO agentic_company_claim_advisory_model"
        )
        op.execute(
            """DO $f$ BEGIN IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
          GRANT EXECUTE ON FUNCTION public.agentic_company_claim_advisory_model(text,text,text,text,text,integer,integer) TO agentic_company_model_worker;
        END IF; END; $f$"""
        )
        op.execute("DROP FUNCTION public.agentic_company_parent_doc_current(text,text)")
        op.execute("DROP FUNCTION public.agentic_company_parent_doc_context(text,text)")
        op.execute("DROP FUNCTION public.agentic_company_parent_doc_proof(text,text,text,text)")
    op.drop_table("parent_document_consultations")
