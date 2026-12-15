"""Bind native synthesis to current reviewed producer documents."""

from alembic import op
from alembic.script import ScriptDirectory
import sqlalchemy as sa

revision = "0148_native_dependency_inputs"
down_revision = "0147_parent_document_consult"
branch_labels = None
depends_on = None

PROFILE = """
CREATE FUNCTION public.agentic_company_synthesis_inputs(wid text, rid text, material boolean)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $f$
DECLARE binding record; item jsonb; doc record; result jsonb := '[]'::jsonb; edges text[];
BEGIN
    SELECT b.*, r.state AS run_state INTO binding FROM public.mission_task_native_admissions b
      JOIN public.model_runs r ON r.workspace_id=wid AND r.id=b.run_id
      WHERE b.workspace_id=wid AND b.run_id=rid FOR SHARE OF b;
    IF NOT FOUND THEN RETURN NULL; END IF;
    SELECT array_agg(prerequisite_id ORDER BY prerequisite_id COLLATE "C") INTO edges
      FROM public.mission_task_dependencies WHERE workspace_id=wid AND mission_id=binding.mission_id AND task_id=binding.task_id;
    IF binding.dependency_inputs_json IS NULL THEN
        IF edges IS NULL THEN RETURN result; END IF;
        RETURN NULL;
    END IF;
    IF binding.parent_task_id IS NOT NULL OR edges IS NULL OR cardinality(edges) NOT BETWEEN 1 AND 2
       OR (SELECT array_agg(x->>'producer_task_id' ORDER BY (x->>'producer_task_id') COLLATE "C")
           FROM jsonb_array_elements(binding.dependency_inputs_json::jsonb) x) IS DISTINCT FROM edges THEN RETURN NULL; END IF;
    IF material AND (session_user <> 'agentic_company_api' AND
         (session_user <> 'agentic_company_model_worker' OR binding.run_state <> 'dispatching')) THEN RETURN NULL; END IF;
    FOR item IN SELECT value FROM jsonb_array_elements(binding.dependency_inputs_json::jsonb) ORDER BY value->>'producer_task_id' LOOP
        SELECT d.id,d.revision,d.content_sha256,a.content INTO doc
          FROM public.mission_tasks t
          JOIN public.mission_document_outputs d ON d.workspace_id=wid AND d.mission_id=binding.mission_id AND d.task_id=t.id
          JOIN public.mission_task_native_admissions origin ON origin.workspace_id=wid AND origin.run_id=d.run_id
               AND origin.mission_id=binding.mission_id AND origin.task_id=t.id AND origin.parent_task_id IS NULL
               AND origin.dependency_inputs_json IS NULL AND origin.task_version=t.version AND origin.task_attempt=t.attempts
          JOIN public.mission_document_reviews rv ON rv.workspace_id=wid AND rv.output_id=d.id
               AND rv.review_version=d.review_version AND rv.decision='accepted' AND rv.artifact_sha256=d.content_sha256
          JOIN public.managed_artifacts a ON a.workspace_id=wid AND a.id=d.artifact_id AND a.visibility='workspace'
               AND a.status='active' AND a.sha256=d.content_sha256 AND a.size_bytes BETWEEN 1 AND 2500
          WHERE t.id=item->>'producer_task_id' AND t.workspace_id=wid AND t.mission_id=binding.mission_id
               AND t.version=(item->>'producer_version')::integer AND t.state NOT IN ('cancelled','needs_changes')
               AND d.id=item->>'output_id' AND d.revision=(item->>'revision')::integer
               AND d.content_sha256=item->>'sha256' AND d.review_version=(item->>'review_version')::integer
               AND (rv.reviewer='local-operator' OR EXISTS (SELECT 1 FROM public.security_workspace_members sm
                    WHERE sm.workspace_id=wid AND sm.principal_id=rv.reviewer AND sm.role IN ('reviewer','admin') FOR SHARE NOWAIT))
               AND NOT EXISTS (SELECT 1 FROM public.mission_document_outputs newer WHERE newer.workspace_id=wid
                    AND newer.task_id=t.id AND (newer.revision,newer.id)>(d.revision,d.id))
               AND NOT EXISTS (SELECT 1 FROM public.mission_task_dependencies dep WHERE dep.task_id=t.id)
               AND public.agentic_company_native_origin_pin(wid,d.id)=item->>'origin_sha256'
          FOR SHARE OF t,d,origin,rv,a NOWAIT;
        IF NOT FOUND THEN RETURN NULL; END IF;
        IF material THEN
            result := result || jsonb_build_array(jsonb_build_object('task_id',item->>'producer_task_id',
                'revision',doc.revision,'sha256',doc.content_sha256,'text',convert_from(doc.content,'UTF8')));
        END IF;
    END LOOP;
    RETURN result;
EXCEPTION WHEN lock_not_available OR data_exception THEN RETURN NULL;
END; $f$;
"""


def _prior(name, attr):
    scripts = ScriptDirectory.from_config(op.get_context().config)
    return getattr(scripts.get_revision(name).module, attr)


def _grant():
    op.execute("""REVOKE ALL ON FUNCTION public.agentic_company_synthesis_inputs(text,text,boolean),
        public.agentic_company_synthesis_material(text,text) FROM PUBLIC""")
    op.execute("""DO $f$ BEGIN
        IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_api') THEN
            GRANT EXECUTE ON FUNCTION public.agentic_company_synthesis_material(text,text) TO agentic_company_api;
        END IF;
        IF EXISTS (SELECT FROM pg_roles WHERE rolname='agentic_company_model_worker') THEN
            GRANT EXECUTE ON FUNCTION public.agentic_company_synthesis_material(text,text) TO agentic_company_model_worker;
        END IF;
    END; $f$""")


def upgrade():
    op.add_column("mission_task_native_admissions", sa.Column("dependency_inputs_json", sa.Text()))
    if op.get_bind().dialect.name != "postgresql":
        return
    op.execute(PROFILE)
    op.execute("""CREATE FUNCTION public.agentic_company_synthesis_material(wid text,rid text)
        RETURNS jsonb LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $f$
        SELECT public.agentic_company_synthesis_inputs(wid,rid,true) $f$""")
    prior = _prior("0140_task_native_admissions", "CURRENT_SQL")
    guard = """NOT EXISTS (SELECT 1 FROM public.mission_task_dependencies d
           WHERE d.workspace_id = b.workspace_id AND d.mission_id = b.mission_id AND d.task_id = b.task_id)"""
    assert prior.count(guard) == 1
    op.execute(prior.replace("CREATE FUNCTION", "CREATE OR REPLACE FUNCTION")
               .replace(guard, "public.agentic_company_synthesis_inputs(wid,rid,false) IS NOT NULL"))
    origin = _prior("0146_native_document_proofs", "ORIGIN")
    guard = "AND b.parent_task_id IS NULL"
    assert origin.count(guard) == 1
    op.execute(origin.replace("CREATE FUNCTION", "CREATE OR REPLACE FUNCTION")
               .replace(guard, guard + " AND b.dependency_inputs_json IS NULL"))
    _grant()


def downgrade():
    if op.get_bind().execute(sa.text(
        "SELECT 1 FROM mission_task_native_admissions WHERE dependency_inputs_json IS NOT NULL LIMIT 1"
    )).first():
        raise RuntimeError("Cannot remove retained synthesis admission proofs")
    if op.get_bind().dialect.name == "postgresql":
        for rev, value in (("0140_task_native_admissions","CURRENT_SQL"),("0146_native_document_proofs","ORIGIN")):
            op.execute(_prior(rev,value).replace("CREATE FUNCTION", "CREATE OR REPLACE FUNCTION"))
        op.execute("DROP FUNCTION public.agentic_company_synthesis_material(text,text)")
        op.execute("DROP FUNCTION public.agentic_company_synthesis_inputs(text,text,boolean)")
    op.drop_column("mission_task_native_admissions", "dependency_inputs_json")
