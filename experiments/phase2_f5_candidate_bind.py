"""Bind the exact F5 source to a separate CPU research candidate.

Existing 16 runtimes, production code, model approvals and routes are untouched.
No weight payload or model inference is used; metadata compatibility is separate.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


BUILD=r'''
from pathlib import Path
import sys,tarfile,subprocess
with tarfile.open('/redpad/input/jieba-0.42.1.tar.gz') as archive:
    for item in archive.getmembers():
        p=Path(item.name)
        assert not p.is_absolute() and '..' not in p.parts and not item.issym() and not item.islnk()
    archive.extractall('/tmp/jieba-reviewed',filter='data')
subprocess.run([sys.executable,'-m','pip','--isolated','wheel','--no-deps','--no-index',
    '--no-build-isolation','--wheel-dir','/redpad/output/wheels','/tmp/jieba-reviewed/jieba-0.42.1'],
    check=True,timeout=120)
'''

CHILD=r'''
import json,os,sys
from pathlib import Path
from redpad_pipeline.worker_isolation import verify_running_runtime
verify_running_runtime(json.loads(sys.argv[1]))
assert os.readlink('/proc/self/ns/net')!=sys.argv[2]
assert not Path(sys.argv[3]).exists()
def deny(event,args):
    if event in ('socket.connect','socket.getaddrinfo','socket.sendto'):
        raise PermissionError('Offline model-free source startup')
sys.addaudithook(deny)
import torch,torchaudio,importlib.metadata
from vocos import Vocos
from vocos.feature_extractors import MelSpectrogramFeatures
from vocos.models import VocosBackbone
from vocos.heads import ISTFTHead
from redpad_pipeline.native_voice_worker import f5_modules,selected_f5_state,build_selected_f5
from redpad_pipeline.voice_native_contracts import F5_DIT,F5_MEL,f5_vocab
assert importlib.metadata.version('vocos')=='0.1.0+redpad.mel1'
cfm,dit,utils=f5_modules(Path('/redpad/source'))
assert callable(utils.infer_process) and utils.target_sample_rate==24000
assert 'encodec' not in sys.modules and not torch.cuda.is_initialized() and torch.version.cuda is None
startup={'status':'PASS_MODEL_FREE_CANDIDATE','selected_revision':'fb652a96e508091045890dae5bb99fe511facbcf',
 'classes':[cfm.__name__,dit.__name__,Vocos.__name__],
 'exact_utils_imported':True,'custom_model_py_executed':False,
 'vocos_package':'0.1.0+redpad.mel1','torch':torch.__version__,
 'weights_loaded':False,'model_inference':False,'cuda_initialized':False,
 'commercial_checkpoint_rights_verified':False,'production_route_activated':False}
Path('/redpad/output/f5-source-startup.json').write_text(json.dumps(startup,indent=2)+'\n')
vocab,size=f5_vocab(Path('/redpad/source/checkpoints/vocab.txt'))
features=MelSpectrogramFeatures(sample_rate=24000,n_fft=1024,hop_length=256,n_mels=100,padding='center')
with torch.device('meta'):
    transformer=dit(**F5_DIT,text_num_embeds=size,mel_dim=100)
    flow=cfm(transformer=transformer,mel_spec_kwargs=dict(F5_MEL),odeint_kwargs={'method':'euler'},vocab_char_map=vocab)
    backbone=VocosBackbone(input_channels=100,dim=512,intermediate_dim=1536,num_layers=8)
    head=ISTFTHead(dim=512,n_fft=1024,hop_length=256,padding='center')
    wrapper=torch.nn.Module();wrapper.ema_model=flow;wrapper.vocoder=Vocos(feature_extractor=features,backbone=backbone,head=head)
actual={k:list(v.shape) for k,v in wrapper.state_dict().items()}
metadata=json.loads(Path('/redpad/input/indicf5-checkpoint-metadata.json').read_text())
expected={k:v['shape'] for k,v in selected_f5_state(metadata['tensors']).items()}
comparison={'actual_keys':len(actual),'publisher_keys':len(expected),
 'missing':sorted(set(expected)-set(actual)),'unexpected':sorted(set(actual)-set(expected)),
 'shape_mismatches':{k:[v,expected[k]] for k,v in actual.items() if k in expected and v!=expected[k]},
 'all_keys_and_shapes_match':actual==expected,'tensor_values_compared':False,'trained_waveform_tested':False}
Path('/redpad/output/f5-meta-state-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n')
assert actual==expected,comparison
# Exercise the existing native loader's missing-weight boundary before any
# constructor or checkpoint reader can run; metadata is not a weight receipt.
from redpad_pipeline.agents import AgentError
try:
    build_selected_f5(torch,cfm,dit,None,Path('/redpad/source'),lambda *a,**k:(_ for _ in ()).throw(AssertionError('No checkpoint reader allowed')))
except AgentError as error:
    assert 'missing' in str(error).lower()
else:raise AssertionError('Missing checkpoint unexpectedly accepted')
startup.update({'all_447_metadata_keys_and_shapes_match':True,'missing_checkpoint_fail_closed':True})
Path('/redpad/output/f5-source-startup.json').write_text(json.dumps(startup,indent=2)+'\n')
print(json.dumps(startup,sort_keys=True),flush=True)
'''


def main():
    d=Path(sys.argv[1]).resolve(strict=True);sys.path.insert(0,str(d/'studio'))
    from redpad_pipeline.native_local_bundle import digest_file,verify_tree
    from redpad_pipeline.worker_isolation import RuntimeBindings,environment,isolation_command,runtime_identity,source_digest
    from redpad_pipeline.shared_model_services import profile
    from verification.runtime_phase2_20261121.sandbox_probe import dependencies
    from verification.kernel_phase1_20261121.probe import lifecycle,DUMMY
    h=json.loads((d/'kernel-host.json').read_text())
    assert h['result']=='PASS' and h['boot_id']==Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    stage=d/'f5-candidate';out=stage/'acceptance';out.mkdir(exist_ok=True)
    assert not (out/'completed.json').exists(),'Recover completed acceptance; never rerun'
    acquired=json.loads((stage/'acquisition.json').read_text())
    for item in acquired['wheels']:
        assert digest_file(stage/'wheels'/item['filename'])==item['sha256']
    assert acquired['source_archive']['sha256']=='055ca12f62674fafed09427f176506079bc135638a14e23e25be909131928db2'
    assert digest_file(stage/'jieba-0.42.1.tar.gz')==acquired['source_archive']['sha256']
    review=json.loads((stage/'jieba-source-review.json').read_text())
    tree=ast.parse(review['review_files']['jieba-0.42.1/setup.py'])
    calls=[n.func.id for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
    assert calls==['setup'] and not any(isinstance(n,ast.Call) and not isinstance(n.func,ast.Name) for n in ast.walk(tree))
    imports=[n.module for n in tree.body if isinstance(n,ast.ImportFrom)]
    assert imports in (['distutils.core'],['setuptools']) and not any(isinstance(n,ast.Import) for n in tree.body)
    old=json.loads((d/'acceptance/runtime-manifest.json').read_text())
    old_identity=json.loads((d/'acceptance/completed.json').read_text())['runtime_identity']
    RuntimeBindings.validate('indic_speak',{**old,'profile':'indic_speak','revision':profile('indic_speak')['revision']})
    job=out/'request.json';job.write_text('{}')
    build_receipt=stage/'build-receipt.json'
    if not build_receipt.exists():
        command=isolation_command(job,stage,[],runtime=old,worker='native_local_worker',inputs=(stage/'jieba-0.42.1.tar.gz',))
        with (stage/'isolated-build.log').open('w') as log:
            subprocess.run([*command[:-3],'-c',BUILD],env=environment(),check=True,timeout=150,stdout=log,stderr=subprocess.STDOUT)
        built=list((stage/'wheels').glob('jieba-0.42.1-*.whl'));assert len(built)==1
        build_receipt.write_text(json.dumps({'archive_sha256':acquired['source_archive']['sha256'],
            'wheel':built[0].name,'wheel_sha256':digest_file(built[0]),'build_network_isolated':True,
            'setup_review':'One setup call and distutils/setuptools import only'},indent=2)+'\n')
    else:
        saved=json.loads(build_receipt.read_text());assert digest_file(stage/'wheels'/saved['wheel'])==saved['wheel_sha256']
    fork=d/'vocos-0.1.0+redpad.mel1-py3-none-any.whl'
    assert digest_file(fork)=='21a90a7b77a0dd805e599a9f49eee52d9a921a4179924bb7601c97098969ca9c'
    prefix=d/'f5-runtime';ready=stage/'install-completed.json'
    if not prefix.exists():
        size=sum(p.stat().st_size for p in Path(old['prefix']).rglob('*') if p.is_file())
        if shutil.disk_usage(d).free<size+700*1024**2:raise RuntimeError('Not enough private disk for a separate runtime')
        shutil.copytree(old['prefix'],prefix,symlinks=False)
    python=next((d/'python').glob('cpython-3.11.18-linux-*/bin/python3.11'))
    env={'PATH':'/usr/bin:/bin','HOME':str(d/'install-home'),'TMPDIR':str(d/'tmp'),
        'PYTHONDONTWRITEBYTECODE':'1','PIP_CONFIG_FILE':'/dev/null','CUDA_VISIBLE_DEVICES':''}
    if not ready.exists():
        wheels=[*sorted((stage/'wheels').glob('*.whl')),fork];assert len(wheels)==34
        with (stage/'install.log').open('w') as log:
            subprocess.run([str(python),'-m','pip','--isolated','install','--no-index','--no-deps','--no-compile',
                '--prefix',str(prefix),*[str(p) for p in wheels]],env=env,check=True,timeout=180,stdout=log,stderr=subprocess.STDOUT)
            subprocess.run([str(prefix/'bin/python3.11'),'-B','-m','pip','check'],env=env,check=True,timeout=30,stdout=log,stderr=subprocess.STDOUT)
        ready.write_text(json.dumps({'new_wheels':34,'base_versions_changed':False,'pip_check':'PASS'})+'\n')
    for cache in list(prefix.rglob('__pycache__')):shutil.rmtree(cache)
    files={p.relative_to(prefix).as_posix():{'bytes':p.stat().st_size,'sha256':digest_file(p)} for p in sorted(prefix.rglob('*')) if p.is_file()}
    interpreter=prefix/'bin/python3.11'
    lock=json.loads(subprocess.check_output([str(interpreter),'-B','-c',
        "import importlib.metadata,json,re;print(json.dumps({re.sub(r'[-_.]+','-',x.metadata['Name'].lower()):x.version for x in importlib.metadata.distributions()}))"],env=env,text=True,timeout=30))
    assert all(lock[k]==v for k,v in old['dependency_lock'].items())
    assert all(lock[k]==v for k,v in acquired['pins'].items()) and lock['vocos']=='0.1.0+redpad.mel1'
    assert 'encodec' not in lock and not any(k.startswith('nvidia-') for k in lock)
    system,unresolved=dependencies(prefix,interpreter)
    base={'prefix':str(prefix),'interpreter':str(interpreter),'dependency_lock':lock,'files':files,
        'system_files':system,'studio_sha256':source_digest()}
    RuntimeBindings.validate('indicf5',{**base,'profile':'indicf5','revision':profile('indicf5')['revision']})
    raw=json.dumps(base,sort_keys=True,separators=(',',':'));identity=runtime_identity(base,hashlib.sha256(raw.encode()).hexdigest())
    (stage/'runtime-manifest.json').write_text(raw)
    src=json.loads((d/'studio/assets/professional/phase3_voice_selected_source_lock.json').read_text())['models']['indicf5']
    manifest={n:{k:v[k] for k in ('bytes','sha256')} for n,v in src['files'].items()};verify_tree(d/'indicf5',manifest)
    private=stage/'private-marker';private.write_text('synthetic private marker')
    command=isolation_command(job,out,[],runtime=base,worker='native_local_worker',source=(d/'indicf5',manifest),inputs=(d/'indicf5-checkpoint-metadata.json',))
    with (out/'source-startup.log').open('w') as log:
        subprocess.run([*command[:-3],'-c',CHILD,json.dumps(identity),os.readlink('/proc/self/ns/net'),str(private)],
            env=environment(),check=True,timeout=150,stdout=log,stderr=subprocess.STDOUT)
    # New candidate's lifecycle, not a repeat of any accepted profile.
    lifecycle([*command[:-3],'-c',DUMMY],out)
    report={'status':'PASS_MODEL_FREE_CANDIDATE','profile':'indicf5','revision':src['revision'],
        'runtime_identity':identity,'runtime_manifest_files':len(files),'runtime_manifest_sha256':digest_file(stage/'runtime-manifest.json'),
        'source_files':manifest,'system_files':system,'unresolved_optional_sonames':unresolved,
        'source_startup':'PASS','binding':'PASS','timeout_cancel_controller_loss':'PASS',
        'checkpoint_payload_loaded':False,'model_inference':False,'production_activation':False,
        'commercial_trained_checkpoint_acceptance':False,'old_16_profiles_rerun':False,'phase3_started':False}
    (out/'completed.json').write_text(json.dumps(report,indent=2)+'\n')
    print('RP_F5_MODEL_FREE_CANDIDATE_PASS '+json.dumps({'packages':len(lock),'files':len(files),
        'production_activation':False,'trained_checkpoint_acceptance':False}),flush=True)


if __name__=='__main__':main()
