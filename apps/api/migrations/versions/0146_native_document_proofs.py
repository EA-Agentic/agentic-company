"""Pin a bounded native document's live origin without exposing source rows."""
from alembic import op
from alembic.script import ScriptDirectory
import sqlalchemy as sa


revision = "0146_native_document_proofs"
down_revision = "0145_native_task_source_fence"
branch_labels = None
depends_on = None


ORIGIN = """
CREATE FUNCTION public.agentic_company_native_origin_pin(wid text, did text)
RETURNS text LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
SET timezone = 'UTC'
AS $function$
DECLARE
    pin jsonb;
    origin_run text;
    actor text;
    actor_role text;
    decision jsonb;
BEGIN
    -- Admission already authorizes document_bytes. Limit this proof to a
    -- single native text origin whose entire mutable read set is bounded.
    -- Lock parent identities against newly inserted scope or generation links.
    SELECT jsonb_build_array(to_jsonb(d), a.owner_principal_id, a.visibility, a.media_type, a.sha256, to_jsonb(m), to_jsonb(ap), to_jsonb(t),
                  to_jsonb(c), to_jsonb(b), to_jsonb(r), to_jsonb(tr), to_jsonb(cv),
                  to_jsonb(msg), to_jsonb(g) - 'worker_lock', to_jsonb(rs), to_jsonb(cl), to_jsonb(started)),
           b.run_id, d.created_by INTO pin, origin_run, actor
      FROM public.mission_document_outputs d
      JOIN public.managed_artifacts a ON a.workspace_id=d.workspace_id AND a.id=d.artifact_id
            AND a.status='active' AND a.media_type=d.media_type AND a.sha256=d.content_sha256
            AND a.owner_principal_id=d.created_by AND a.size_bytes=d.size_bytes
            AND octet_length(a.content)=d.size_bytes AND encode(sha256(a.content),'hex')=d.content_sha256
      JOIN public.missions m ON m.workspace_id=d.workspace_id AND m.id=d.mission_id
      JOIN public.mission_approvals ap ON ap.workspace_id=d.workspace_id AND ap.mission_id=m.id
      JOIN public.mission_tasks t ON t.workspace_id=d.workspace_id AND t.mission_id=m.id AND t.id=d.task_id
      JOIN public.mission_task_events started ON started.workspace_id=d.workspace_id AND started.task_id=t.id
            AND started.id=d.source_refs_json::jsonb->'task_delivery'->>'attempt_start_event_id'
      JOIN public.mission_contract_revisions c ON c.workspace_id=d.workspace_id AND c.mission_id=m.id
            AND c.revision=t.contract_revision AND c.state='approved' AND c.contract_sha256=t.contract_sha256
      JOIN public.mission_task_native_admissions b ON b.workspace_id=d.workspace_id AND b.run_id=d.run_id
            AND b.task_id=t.id AND b.mission_id=m.id AND b.contract_sha256=c.contract_sha256
            AND b.contract_revision=c.revision AND b.task_attempt=t.attempts AND b.actor=d.created_by
      JOIN public.model_runs r ON r.workspace_id=d.workspace_id AND r.id=b.run_id
      JOIN public.model_budget_reservations rs ON rs.workspace_id=d.workspace_id AND rs.run_id=r.id
      JOIN public.conversation_turns tr ON tr.workspace_id=d.workspace_id AND tr.id=d.turn_id AND tr.run_id=r.id
      JOIN public.conversations cv ON cv.workspace_id=d.workspace_id AND cv.id=d.conversation_id
            AND cv.id=tr.conversation_id AND cv.id=b.conversation_id
      JOIN public.conversation_messages msg ON msg.workspace_id=d.workspace_id AND msg.id=tr.message_id
            AND msg.conversation_id=cv.id AND msg.sequence=1
      JOIN public.organization_agents g ON g.workspace_id=d.workspace_id AND g.id=r.agent_id AND g.enabled
      JOIN public.model_run_calls cl ON cl.workspace_id=d.workspace_id AND cl.run_id=r.id AND cl.sequence=1
     WHERE d.workspace_id=wid AND d.id=did AND b.parent_task_id IS NULL
       AND b.turn_id=tr.id AND r.state='completed' AND tr.state='completed' AND rs.state='settled'
       AND r.native_policy_sha256 IS NULL AND r.resume_from_run_id IS NULL AND r.tool_grant_id IS NULL AND r.reference_claims_json IS NULL
       AND r.attachment_manifest_sha256 IS NULL AND g.skill_ids_json::jsonb='[]'
       AND cl.tool_call_id IS NULL AND cl.context_manifest_json::jsonb->>'kind'='conversation'
       AND d.source_refs_json::jsonb->'task_delivery'->'native_admission'->>'run_id'=r.id
       AND NOT EXISTS (SELECT 1 FROM public.conversation_messages earlier WHERE earlier.workspace_id=wid
                       AND earlier.conversation_id=cv.id AND earlier.sequence<1)
       AND NOT EXISTS (SELECT 1 FROM public.model_run_calls other WHERE other.run_id=r.id AND other.sequence<>1)
       AND NOT EXISTS (SELECT 1 FROM public.mission_contract_revisions newer WHERE newer.workspace_id=wid
                       AND newer.mission_id=m.id AND newer.state='approved' AND newer.revision>c.revision)
       AND NOT EXISTS (SELECT 1 FROM public.project_mission_links l WHERE l.workspace_id=wid AND l.mission_id=m.id)
       AND NOT EXISTS (SELECT 1 FROM public.project_task_links l WHERE l.workspace_id=wid AND l.task_id=t.id)
       AND NOT EXISTS (SELECT 1 FROM public.project_conversations l WHERE l.workspace_id=wid AND l.conversation_id=cv.id)
       AND NOT EXISTS (SELECT 1 FROM public.project_model_runs l WHERE l.workspace_id=wid AND l.run_id=r.id)
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_native_continuations l WHERE l.root_run_id=r.id)
       AND NOT EXISTS (SELECT 1 FROM public.conversation_compactions l WHERE l.target_message_id=msg.id)
       AND NOT EXISTS (SELECT 1 FROM public.mission_task_interactions l WHERE l.workspace_id=wid AND l.child_task_id=t.id)
       AND EXISTS (SELECT 1 FROM public.mission_task_events e WHERE e.workspace_id=wid AND e.task_id=t.id
                   AND e.id=d.source_refs_json::jsonb->'task_delivery'->>'attempt_start_event_id'
                   AND e.event_kind IN ('started','advisory_dispatched') AND e.to_state='active'
                   AND e.version=(d.source_refs_json::jsonb->'task_delivery'->>'attempt_start_version')::integer
                   AND NOT EXISTS (SELECT 1 FROM public.mission_task_events later WHERE later.workspace_id=wid
                         AND later.task_id=t.id AND later.event_kind IN ('started','advisory_dispatched')
                         AND later.to_state='active' AND (later.version,later.id)>(e.version,e.id)))
     FOR UPDATE OF d,m,t,r,cv,tr,msg NOWAIT
     FOR SHARE OF a,ap,c,b,rs,cl,g,started NOWAIT;
    IF NOT FOUND THEN RETURN NULL; END IF;
    SELECT to_jsonb(n) INTO decision FROM public.native_decisions n
      WHERE n.workspace_id=wid AND n.run_id=origin_run FOR SHARE NOWAIT;
    IF decision IS NOT NULL AND (decision->>'kind' <> 'final' OR
        coalesce((decision->>'decision_json')::jsonb->'output_refs','[]'::jsonb) <> '[]'::jsonb) THEN
        RETURN NULL;
    END IF;
    IF actor <> 'local-operator' THEN
        SELECT role INTO actor_role FROM public.security_workspace_members
          WHERE workspace_id=wid AND principal_id=actor FOR SHARE NOWAIT;
        IF NOT FOUND THEN RETURN NULL; END IF;
    END IF;
    IF NOT public.agentic_company_native_direct_sources(wid, origin_run) THEN RETURN NULL; END IF;
    RETURN encode(sha256(convert_to(jsonb_build_array(pin,actor_role,decision)::text,'UTF8')), 'hex');
EXCEPTION WHEN lock_not_available OR data_exception THEN RETURN NULL;
END;
$function$;
"""


def _prior():
    scripts = ScriptDirectory.from_config(op.get_context().config)
    return scripts.get_revision(down_revision).module.FUNCTION


def upgrade():
    op.add_column("mission_task_native_admissions", sa.Column("origin_proof_sha256", sa.String(64)))
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute("ALTER FUNCTION public.agentic_company_native_sources_current(text,text) RENAME TO agentic_company_native_direct_sources")
    op.execute("REVOKE ALL ON FUNCTION public.agentic_company_native_direct_sources(text,text) FROM PUBLIC")
    op.execute(ORIGIN)
    op.execute("REVOKE ALL ON FUNCTION public.agentic_company_native_origin_pin(text,text) FROM PUBLIC")
    direct = _prior()
    start = direct.index("AND NOT EXISTS (SELECT 1 FROM public.mission_document_outputs d")
    end = direct.index("        END IF;\n    END LOOP;", start)
    # Lock each checked backing before discovering its possible document
    # origin. An added or lost origin must change the inventory digest.
    collect = """FOR UPDATE OF a NOWAIT;
            IF NOT FOUND THEN RETURN false; END IF;
            FOR doc IN SELECT id FROM public.mission_document_outputs
                       WHERE workspace_id=wid AND artifact_id=backing ORDER BY id
            LOOP
                proof := public.agentic_company_native_origin_pin(wid,doc);
                IF proof IS NULL THEN RETURN false; END IF;
                inventory := inventory || jsonb_build_object(doc,proof);
            END LOOP;
"""
    guarded = (direct[:start] + collect + direct[end:]).replace(
        "    body jsonb;", """    body jsonb;
    doc text;
    proof text;
    expected_origin text;
    inventory jsonb := '{}'::jsonb;""").replace(
        "INTO body, actor_id, local_private", ", b.origin_proof_sha256 INTO body, actor_id, local_private, expected_origin")
    compare = """SELECT encode(sha256(convert_to(string_agg(k || ':' || v, chr(10) ORDER BY k COLLATE "C"),'UTF8')),'hex')
                   INTO proof FROM jsonb_each_text(inventory) AS pins(k,v);
                 RETURN proof IS NOT DISTINCT FROM expected_origin;"""
    op.execute(guarded.replace("RETURN true;", compare))
    op.execute("REVOKE ALL ON FUNCTION public.agentic_company_native_sources_current(text,text) FROM PUBLIC")
    op.execute("""DO $$ BEGIN
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
        REVOKE ALL ON FUNCTION public.agentic_company_native_direct_sources(text,text) FROM agentic_company_model_worker;
        GRANT EXECUTE ON FUNCTION public.agentic_company_native_sources_current(text,text) TO agentic_company_model_worker;
      END IF;
      IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='agentic_company_api') THEN
        GRANT EXECUTE ON FUNCTION public.agentic_company_native_origin_pin(text,text) TO agentic_company_api;
      END IF;
    END $$""")


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM mission_task_native_admissions WHERE origin_proof_sha256 IS NOT NULL")):
        raise RuntimeError("Refusing to discard recorded native document input proofs")
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP FUNCTION public.agentic_company_native_sources_current(text,text)")
        op.execute("DROP FUNCTION public.agentic_company_native_origin_pin(text,text)")
        op.execute("ALTER FUNCTION public.agentic_company_native_direct_sources(text,text) RENAME TO agentic_company_native_sources_current")
        op.execute("""DO $$ BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
            GRANT EXECUTE ON FUNCTION public.agentic_company_native_sources_current(text,text) TO agentic_company_model_worker;
          END IF;
        END $$""")
    op.drop_column("mission_task_native_admissions", "origin_proof_sha256")
