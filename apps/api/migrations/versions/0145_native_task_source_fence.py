"""Recheck the declared inputs of an exact admitted Task without exposing bytes."""
from alembic import op


revision = "0145_native_task_source_fence"
down_revision = "0144_knowledge_document_origins"
branch_labels = None
depends_on = None

FUNCTION = """
CREATE FUNCTION public.agentic_company_native_sources_current(wid text, rid text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $function$
DECLARE
    body jsonb;
    actor_id text;
    local_private boolean;
    ref jsonb;
    backing text;
    expected_hash text;
BEGIN
    SELECT c.contract_json::jsonb, b.actor, b.security_mode = 'local' AND b.actor = 'local-operator'
      INTO body, actor_id, local_private FROM public.mission_task_native_admissions b
      JOIN public.mission_contract_revisions c ON c.workspace_id=b.workspace_id
       AND c.mission_id=b.mission_id AND c.revision=b.contract_revision
     WHERE b.workspace_id=wid AND b.run_id=rid AND c.contract_sha256=b.contract_sha256
       AND encode(sha256(convert_to(c.contract_json,'UTF8')), 'hex')=b.contract_sha256;
    IF NOT FOUND THEN RETURN false; END IF;
    FOR ref IN SELECT value FROM jsonb_array_elements(coalesce(body->'source_refs', '[]'::jsonb))
               ORDER BY value->>'kind', value->>'object_id', value->>'revision'
    LOOP
        backing := NULL;
        expected_hash := NULL;
        IF ref->>'kind' = 'artifact' THEN
            IF ref->>'revision' <> '1' THEN RETURN false; END IF;
            backing := ref->>'object_id';
            expected_hash := ref->>'sha256';
        ELSIF ref->>'kind' = 'knowledge' THEN
            SELECT r.artifact_id INTO backing FROM public.knowledge_sources s
              JOIN public.knowledge_revisions r ON r.workspace_id=s.workspace_id AND r.source_id=s.id
                AND r.revision=s.current_revision
             WHERE s.workspace_id=wid AND s.id=ref->>'object_id' AND r.revision::text=ref->>'revision'
               AND s.status='active' AND (s.visibility='workspace' OR
                    (local_private AND s.visibility='private' AND s.owner_principal_id=actor_id))
               AND r.content_sha256=ref->>'sha256' AND length(r.content) BETWEEN 1 AND 60000
               AND encode(sha256(convert_to(r.content,'UTF8')), 'hex')=r.content_sha256
             FOR SHARE OF s,r NOWAIT;
            IF NOT FOUND THEN RETURN false; END IF;
        ELSIF ref->>'kind' = 'skill' THEN
            -- The native Skill schema contains scalar strings. Rebuild its canonical
            -- UTF-8 bytes with the same defaults and sorted keys as the API.
            PERFORM 1 FROM public.active_skills p JOIN public.skill_revisions s
               ON s.workspace_id=p.workspace_id AND s.id=p.revision_id AND s.slug=p.slug
             WHERE p.workspace_id=wid AND p.slug=ref->>'object_id'
               AND ref->>'revision' IN (s.id, s.version::text)
               AND s.evaluation_state='schema_valid' AND s.content_sha256=ref->>'sha256'
               AND s.manifest_json::jsonb->>'slug'=s.slug
               AND (SELECT encode(sha256(convert_to('{' ||
                    string_agg(to_json(k)::text || ':' || to_json(v)::text, ',' ORDER BY k COLLATE "C")
                    || '}', 'UTF8')), 'hex') FROM jsonb_each_text(
                      '{"mode":"advisory_prompt","scope":"consultation"}'::jsonb || s.manifest_json::jsonb
                    ) AS fields(k,v))=s.content_sha256
             FOR SHARE OF p,s NOWAIT;
            IF NOT FOUND THEN RETURN false; END IF;
        ELSE
            RETURN false;
        END IF;
        IF backing IS NOT NULL THEN
            PERFORM 1 FROM public.managed_artifacts a
             WHERE a.workspace_id=wid AND a.id=backing AND a.status='active'
               AND (a.visibility='workspace' OR (local_private AND a.visibility='private' AND a.owner_principal_id=actor_id))
               AND (expected_hash IS NULL OR a.sha256=expected_hash)
               AND a.size_bytes=octet_length(a.content)
               AND a.size_bytes <= CASE WHEN a.media_type IN ('image/png','image/jpeg','image/webp') THEN 2097152 ELSE 262144 END
               AND encode(sha256(a.content),'hex')=a.sha256
               AND NOT EXISTS (SELECT 1 FROM public.mission_document_outputs d
                               WHERE d.workspace_id=a.workspace_id AND d.artifact_id=a.id)
             FOR SHARE OF a NOWAIT;
            IF NOT FOUND THEN RETURN false; END IF;
        END IF;
    END LOOP;
    RETURN true;
EXCEPTION WHEN lock_not_available OR data_exception THEN RETURN false;
END;
$function$;
"""


def upgrade():
    if op.get_bind().dialect.name == "postgresql":
        op.execute(FUNCTION)
        op.execute("REVOKE ALL ON FUNCTION public.agentic_company_native_sources_current(text,text) FROM PUBLIC")
        op.execute("""DO $$ BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
            GRANT EXECUTE ON FUNCTION public.agentic_company_native_sources_current(text,text) TO agentic_company_model_worker;
          END IF;
        END $$""")


def downgrade():
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP FUNCTION public.agentic_company_native_sources_current(text,text)")
