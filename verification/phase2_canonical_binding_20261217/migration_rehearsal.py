"""Check an already verified private snapshot at a new path; never launches a model.

Caller verifies the sealed transfer archive first. This check preserves existing
IDs and does not confirm consent, create a new task, or touch any job ledger.
A successful local check is not remote delivery or worker/kernel acceptance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

SOURCE_COMMIT = '3ff2b0fc12f02e90d4b25cee84615abebb8093d1'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('code', type=Path)
    parser.add_argument('state', type=Path)
    args = parser.parse_args()
    code, root = args.code.absolute(), args.state.absolute()
    if any(p.is_symlink() for p in (code, root, *code.parents, *root.parents)):
        raise RuntimeError('Materialized private code/state required.')
    if (code/'REDPAD_CODE_COMMIT').read_text().strip() != SOURCE_COMMIT:
        raise RuntimeError('Wrong reviewed controller code snapshot.')
    sys.path.insert(0, str(code))
    from redpad_pipeline.agents import AgentStore
    from redpad_pipeline.voice_consent import VoiceConsents
    from redpad_pipeline.shared_model_services import SharedServices
    from redpad_pipeline.producer_references import References
    record = json.loads((root/'owner-reference-registration.json').read_text())
    store = AgentStore(root/'agent_control.sqlite3')
    prepared = SharedServices(store).prepared_offline_request(record['prepared_id'])
    transcript = prepared['original_request']['reference_transcript']
    review = VoiceConsents(store).require(record['consent_id'], actor_id=record['actor_id'],
        reference=record['audio_reference'], document=record['consent_reference'],
        transcript=transcript, scope_task=record['task_id'])
    refs = References(store)
    audio = refs.get(record['audio_reference']['id'], record['audio_reference']['version'])
    if hashlib.sha256(refs.path(audio).read_bytes()).hexdigest() != record['audio_sha256']:
        raise RuntimeError('Transferred audio identity changed.')
    if review['explicit_human_review_recorded'] is not True:
        raise RuntimeError('Actual current human consent required.')
    with store.tx() as db:
        counts = {table: db.execute('SELECT count(*) FROM '+table).fetchone()[0]
                  for table in ('tasks', 'voice_consent_reviews', 'offline_prepared_requests')}
    if counts != {'tasks': 1, 'voice_consent_reviews': 1, 'offline_prepared_requests': 1}:
        raise RuntimeError('Unexpected snapshot identity/count change.')
    if any(m in sys.modules for m in ('torch', 'transformers', 'f5_tts')):
        raise RuntimeError('No inference package should be imported by this check.')
    print(json.dumps({'kind': 'ACTUAL_LOCAL_PATH_MIGRATION_REHEARSAL_NOT_REMOTE_RUNTIME',
        'same_task_consent_reference_and_prepared_ids_preserved': True,
        'prepared_get_after_migration': 'PASS', 'voiceconsents_require_after_migration': 'PASS',
        'counts': counts, 'model_import_or_inference': False,
        'canonical_budget_copied_reset_or_reserved': False,
        'remote_canonical_binding_complete': False}))


if __name__ == '__main__':
    main()
