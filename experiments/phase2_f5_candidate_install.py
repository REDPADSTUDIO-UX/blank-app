"""Prepare a separate CPU source-import candidate; preserve accepted runtimes.

Only new hash-pinned dependencies from official PyPI are acquired. Jieba's
source archive is staged for review; its build is a separate explicit step.
No model artifacts, production approval or code execution from gated model.py.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import urllib.request


def main():
    p=argparse.ArgumentParser();p.add_argument('task',type=Path);p.add_argument('additions',type=Path);a=p.parse_args()
    d=a.task.resolve(strict=True);os.umask(0o077)
    pins=dict(re.findall(r'(?m)^([a-z][a-z0-9_-]*)==([^\s\\]+)',a.additions.read_text()))
    if len(pins)!=33 or any(n in pins for n in ('torch','torchaudio','transformers','vocos','encodec')):
        raise ValueError('Only the reviewed 33 new CPU diagnostic dependencies allowed')
    stage=d/'f5-candidate';stage.mkdir(exist_ok=True);wheels=stage/'wheels';wheels.mkdir(exist_ok=True)
    if shutil.disk_usage(stage).free<2*1024**3:raise RuntimeError('Insufficient free space; preserve existing runtime')
    rows=[];requirements=[]
    metadata_file=stage/'official-metadata.json'
    if metadata_file.exists():
        previous=json.loads(metadata_file.read_text());assert previous['pins']==pins
        rows=previous['sources']
    else:
        for name,version in pins.items():
            url='https://pypi.org/pypi/'+name+'/'+version+'/json'
            raw=urllib.request.urlopen(url,timeout=30).read();m=json.loads(raw);assert m['info']['version']==version
            kind='sdist' if name=='jieba' else 'bdist_wheel'
            files=[{'filename':v['filename'],'url':v['url'],'bytes':v['size'],'sha256':v['digests']['sha256']}
                   for v in m['urls'] if v['packagetype']==kind]
            if not files:raise ValueError('No official permitted artifact for '+name)
            rows.append({'name':name,'version':version,'metadata_url':url,
                'metadata_sha256':hashlib.sha256(raw).hexdigest(),'license_metadata':m['info'].get('license'),
                'files':files})
        metadata_file.write_text(json.dumps({'pins':pins,'sources':rows},indent=2)+'\n')
    for row in rows:
        if row['name']=='jieba':continue
        requirements.append(row['name']+'=='+row['version']+' \\\n'+' \\\n'.join('    --hash=sha256:'+h for h in sorted({f['sha256'] for f in row['files']}))+'\n')
    lock=stage/'new-wheels.lock';lock.write_text(''.join(requirements))
    env={'PATH':'/usr/bin:/bin','HOME':str(d/'install-home'),'TMPDIR':str(d/'tmp'),
         'PYTHONDONTWRITEBYTECODE':'1','PIP_CONFIG_FILE':'/dev/null','CUDA_VISIBLE_DEVICES':''}
    python=next((d/'python').glob('cpython-3.11.18-linux-*/bin/python3.11'))
    present=list(wheels.glob('*.whl'))
    reusable=len(present)==32 and all(any(f['filename']==p.name and
        f['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() for r in rows for f in r['files']) for p in present)
    if not reusable:
        with (stage/'acquire.log').open('a') as log:
            subprocess.run([str(python),'-m','pip','--isolated','download','--no-deps','--only-binary=:all:',
                '--require-hashes','--index-url','https://pypi.org/simple','--dest',str(wheels),
                '--find-links',str(wheels),'-r',str(lock)],env=env,check=True,timeout=480,stdout=log,stderr=subprocess.STDOUT)
    source=next(x for x in rows if x['name']=='jieba')['files'];assert len(source)==1
    source=source[0];archive=stage/source['filename']
    if not archive.exists():
        assert source['bytes']<50*1024**2
        raw=urllib.request.urlopen(source['url'],timeout=60).read(source['bytes']+1)
        assert len(raw)==source['bytes'] and hashlib.sha256(raw).hexdigest()==source['sha256']
        archive.write_bytes(raw)
    assert archive.stat().st_size==source['bytes'] and hashlib.sha256(archive.read_bytes()).hexdigest()==source['sha256']
    selected=[]
    for file in sorted(wheels.glob('*.whl')):
        digest=hashlib.sha256(file.read_bytes()).hexdigest()
        matches=[(r,f) for r in rows for f in r['files'] if f['filename']==file.name and f['sha256']==digest]
        assert len(matches)==1,file.name
        selected.append({'filename':file.name,'bytes':file.stat().st_size,'sha256':digest,'source_url':matches[0][1]['url']})
    assert len(selected)==32
    with tarfile.open(archive) as t:
        names={m.name:m for m in t.getmembers()}
        files={}
        for name in ('jieba-0.42.1/setup.py','jieba-0.42.1/PKG-INFO'):
            m=names[name];assert m.isfile() and m.size<10000
            files[name]=t.extractfile(m).read().decode()
    (stage/'jieba-source-review.json').write_text(json.dumps({'archive':source,'review_files':files,
        'source_executed':False,'build_performed':False},indent=2)+'\n')
    (stage/'acquisition.json').write_text(json.dumps({'pins':pins,'wheels':selected,'source_archive':source,
        'existing_44_wheels_redownloaded':False,'weights_downloaded':False,'source_build_performed':False},indent=2)+'\n')
    print('RP_F5_NEW_DEPS_STAGED '+json.dumps({'new_wheels':len(selected),'bytes':sum(v['bytes'] for v in selected),
        'jieba_source_review_required':True,'existing_runtime_modified':False}),flush=True)


if __name__=='__main__':main()
