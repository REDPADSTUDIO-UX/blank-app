"""Private owner-declared reference intake through existing REDPAD APIs only.

No audio conversion, ASR, model import, inference, public upload or production
store. An explicit human declaration is recorded as such, never as biometric
verification or independent listening acceptance.
"""
import hashlib
import json
import os
from pathlib import Path

from redpad_pipeline.agents import AgentError, AgentStore
from redpad_pipeline.agent_engine import Engine
from redpad_pipeline.producer_references import References
from redpad_pipeline.shared_model_services import SharedServices
from redpad_pipeline.voice_consent import VoiceConsents
from redpad_pipeline.voice_native_contracts import inspect_f5_reference, pcm_voice_metrics

REPO = Path(__file__).resolve().parents[1]
PROPOSAL = REPO/'verification/phase2_final_tts_20261203/bounded-bengali-tts-proposal.json'


def register(private_root, original, *, expected_sha256, transcript, declaration):
    """Human-provided declaration/transcript only; no model may call to approve itself."""
    if (declaration.get('speaker_declares_own_voice') is not True
            or declaration.get('one_private_research_tts_job') is not True
            or declaration.get('publication_or_commercial_permission') is not False
            or declaration.get('transcript_supplied_by_owner') is not True
            or not isinstance(declaration.get('source'), str) or not declaration['source'].strip()):
        raise AgentError('Exact explicit human owner/reference/research declaration required.')
    if not isinstance(transcript,str) or not transcript.strip() or len(transcript)>1000:
        raise AgentError('Original owner-confirmed verbatim transcript required.')
    if transcript.strip() in (
        '[এখানে ৫.২০ সেকেন্ডের অডিওতে বলা কথাগুলো লিখুন]',
        '[মালিক পূরণ করবেন]',
    ):
        raise AgentError('Placeholder is not an owner-confirmed verbatim transcript.')
    root = Path(private_root).absolute(); original = Path(original).absolute()
    if root.is_relative_to(REPO) or any(p.is_symlink() for p in (root,*root.parents)):
        raise AgentError('Private research root outside the Git repository required.')
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    if root.stat().st_mode & 0o077 or root.stat().st_uid != os.getuid():
        raise AgentError('Owner-private research directory required.')
    if original.is_symlink() or not original.is_file() or not 0<original.stat().st_size<=1024*1024:
        raise AgentError('Bounded original local reference required.')
    raw = original.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
    if sha!=expected_sha256:raise AgentError('Original attached reference identity differs.')
    reference_info=inspect_f5_reference(original)
    duration=reference_info['samples']/24000
    if not 4<=duration<=6:raise AgentError('This approved job requires an original 4–6s reference.')
    qc=pcm_voice_metrics(original)
    transcript_sha=hashlib.sha256(transcript.encode()).hexdigest()
    proposal_bytes=PROPOSAL.read_bytes()
    if hashlib.sha256(proposal_bytes).hexdigest()!='2254a22f4f37e85a8480f6294a1dca635d535a3f586fe1d84cbcd32be804d0ae':
        raise AgentError('Original approved one-job proposal changed.')
    proposal=json.loads(proposal_bytes)
    key=hashlib.sha256(json.dumps([proposal['id'],sha,transcript_sha,declaration],sort_keys=True).encode()).hexdigest()
    record_path=root/'owner-reference-registration.json'
    store=AgentStore(root/'agent_control.sqlite3');refs=References(store);consents=VoiceConsents(store)
    if record_path.exists():
        if record_path.is_symlink() or record_path.stat().st_size>32768:raise AgentError('Unsafe registration receipt.')
        old=json.loads(record_path.read_text())
        if old['registration_key']!=key:raise AgentError('Do not silently replace transcript/voice/consent for this one-job task.')
        consents.require(old['consent_id'],actor_id=old['actor_id'],reference=old['audio_reference'],
            document=old['consent_reference'],transcript=transcript,scope_task=old['task_id'])
        SharedServices(store).prepared_offline_request(old['prepared_id'])
        return old
    engine=Engine(store)
    run=engine.enqueue('voice',{'research_only':True,'benchmark':proposal['id'],
        'original_audio_sha256':sha,'original_transcript_sha256':transcript_sha},
        mode='media',idempotency_key='indicf5-owner-reference:'+key)
    with store.tx() as db:task=store._task(db,db.execute('SELECT task FROM agent_runs WHERE id=?',(run,)).fetchone()[0])
    if task['revision']!=0:raise AgentError('Original research task revision changed.')
    source='Owner explicit declaration in ChatGPT; registration '+key
    def reference(name,data,category,note,rights):
        matches=[r for r in refs.rows() if r['source']==source and r['notes']==note]
        if len(matches)>1:raise AgentError('Ambiguous existing reference; recover before registration.')
        if matches:
            row=matches[0]
            if row['sha256']!=hashlib.sha256(data).hexdigest():raise AgentError('Interrupted reference identity differs.')
            refs.path(row);return row
        return refs.put(name,data,category,notes=note,source=source,rights=rights)
    audio=reference('owner-original-reference.wav',raw,'audio','Original supplied bytes; no transformation; listening not certified','authorized_person')
    actor='owner-self-declared-'+sha[:16]
    document={'kind':'owner_declaration_transcription_not_signed_document_or_biometric_verification',
        'source':declaration['source'],'declaration':declaration,'actor_id':actor,'audio_sha256':sha,
        'transcript':transcript,'transcript_sha256':transcript_sha,'task_id':task['id'],
        'task_revision':0,'scope':'ONE private noncommercial IndicF5 Bengali research TTS/voice-cloning evaluation',
        'target_text':proposal['scope']['target_text'],'model':proposal['model'],
        'publication':False,'commercial_voice_deployment':False}
    doc=reference('owner-research-consent-declaration.txt',json.dumps(document,ensure_ascii=False,indent=2).encode(),
        'casting','Actual owner declaration and exact one-task scope; not independent identity verification','reference_only')
    pin=lambda row:{'id':row['id'],'version':row['version']}
    refs.pin(task['id'],[audio,doc])
    spec={'actor_id':actor,'reference':pin(audio),'document':pin(doc),'transcript_sha256':transcript_sha,
        'uses':['voice_clone'],'reviewer':'Owner explicit request and transcript supplied in ChatGPT',
        'scope_task':task['id'],'note':'Record the actual owner declaration only. One private research job; no publication/commercial deployment; no biometric or listening approval.'}
    consent_id=consents.confirm(spec,confirmed=True)
    verified=consents.require(consent_id,actor_id=actor,reference=pin(audio),document=pin(doc),
        transcript=transcript,scope_task=task['id'])
    request={'text':proposal['scope']['target_text'],'language':'bn','speaker_id':actor,'seed':1234,
        'reference':pin(audio),'reference_transcript':transcript,'consent_reference':pin(doc)}
    services=SharedServices(store);stage=services.stage_request(run,'indicf5','reference_voice',request)
    voice_spec={'style_notes':'','pronunciation_notes':'','reference_metadata':{'reference':pin(audio),
        'sample_rate':24000,'channels':1,'duration_ms':round(duration*1000),'transcript':transcript},
        'permission':{'identity_kind':'authorized_person','actor_ids':[actor],'uses':['voice_clone'],
            'reference_ids':[audio['id']],'consent_reference':pin(doc)},'consent_review':consent_id}
    prepared=services.prepare_offline_request(stage['id'],spec=voice_spec)
    record={'registration_key':key,'task_id':task['id'],'task_revision':0,'agent_run_id':run,
        'stage_id':stage['id'],'prepared_id':prepared['prepared_id'],'actor_id':actor,
        'audio_reference':pin(audio),'consent_reference':pin(doc),'consent_id':consent_id,
        'audio_sha256':sha,'transcript_sha256':transcript_sha,'waveform_qc':qc,
        'consent_check':verified,'transcript_source':'Owner-provided; not independent ASR/listening',
        'speaker_identity':'Owner self-declaration only; no biometric verification',
        'listening_acceptance':False,'inference_executed':False,'tts_job_reserved':False,
        'publication_or_commercial_permission':False,'store_location':'PRIVATE_LOCAL_RESEARCH_STAGE'}
    with record_path.open('x') as stream:
        json.dump(record,stream,ensure_ascii=False,indent=2);stream.flush();os.fsync(stream.fileno())
    record_path.chmod(0o600)
    return record
