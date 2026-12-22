"""New exact F5 frontend/frame tests, executed only in an existing sandbox.

CPU signal processing, not trained speech, checkpoint loading or model inference.
The caller must bind the selected source and already verified runtime read-only.
"""
import ast
import hashlib
import json
from pathlib import Path
import sys


def main():
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(json.loads(sys.argv[1]))
    source=Path('/redpad/source/f5_tts/model/modules.py');raw=source.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='f72f28273af28cd3f31c660ff7d18136e250e29f1c3b3d3c29440d3bca08a619'
    def deny(event,args):
        if event in ('socket.connect','socket.getaddrinfo','socket.sendto'):
            raise PermissionError('No network in source-only frontend diagnostic')
    sys.addaudithook(deny)
    import torch,torchaudio
    torch.set_num_threads(1)
    names={'get_vocos_mel_spectrogram','MelSpec'}
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert len(nodes)==2
    scope={'torch':torch,'torchaudio':torchaudio,'nn':torch.nn}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),scope)
    candidate=Path('/redpad/input/vocos_mel_candidate.py.txt');body=candidate.read_bytes()
    assert hashlib.sha256(body).hexdigest()=='f5827f41ffd349ad726fe069182cae2d03823f9e9afbee3b9e5eb0b1ac34d6a1'
    mit={};exec(compile(body,str(candidate),'exec'),mit)
    f5=scope['MelSpec'](mel_spec_type='vocos')
    native=mit['MelSpectrogramFeatures'](sample_rate=24000,n_fft=1024,hop_length=256,n_mels=100,padding='center')
    rows=[]
    for length,scale in ((1024,0.0),(4097,1e-9),(8193,0.03)):
        x=scale*torch.sin(2*torch.pi*330*torch.arange(length)/24000).unsqueeze(0)
        actual=f5(x);reference=torch.log(torchaudio.transforms.MelSpectrogram(sample_rate=24000,
            n_fft=1024,win_length=1024,hop_length=256,n_mels=100,power=1,center=True,
            normalized=False,norm=None)(x).clamp(min=1e-5))
        assert list(actual.shape)==[1,100,length//256+1]
        error=float((actual-reference).abs().max());assert error<=1e-6
        difference=float((actual-native(x)).abs().max())
        assert bool(torch.isfinite(actual).all())
        rows.append({'samples':length,'amplitude':scale,'frames':actual.shape[-1],
            'exact_f5_reference_max_error':error,'vocos_feature_extractor_difference':difference})
    assert rows[0]['vocos_feature_extractor_difference']>4.6
    short_rejected=False
    try:f5(torch.zeros(1,512))
    except RuntimeError:short_rejected=True
    assert short_rejected
    expected=json.loads(Path('/redpad/input/vocos-meta-key-shapes.json').read_text())
    expected.update({'feature_extractor.'+n:list(v.shape) for n,v in native.state_dict().items()})
    checkpoint=json.loads(Path('/redpad/input/indicf5-checkpoint-metadata.json').read_text())
    actual={n.removeprefix('vocoder._orig_mod.'):v['shape'] for n,v in checkpoint['tensors'].items()
            if n.startswith('vocoder._orig_mod.')}
    assert actual==expected and len(actual)==83
    assert not torch.cuda.is_initialized() and torch.version.cuda is None
    report={'status':'PASS_SOURCE_FRONTEND_ONLY','source_sha256':hashlib.sha256(raw).hexdigest(),
        'fixture':'New authored zero/near-zero/odd-length CPU signals, not speech',
        'sample_rate':24000,'n_fft':1024,'hop_length':256,'mel_channels':100,
        'frame_contract':'floor(samples / 256) + 1, center=True; reflection requires samples>512',
        'exact_f5_log_floor':1e-5,'vocos_feature_log_floor':1e-7,
        'frontends_interchangeable':False,'cases':rows,'short_input_rejected':short_rejected,
        'all_83_vocoder_metadata_shapes_match':True,'actual_mel_buffer_shapes_checked':True,
        'weights_loaded':False,'trained_decoder_waveform_verified':False,'model_inference':False,
        'full_indicf5_runtime_accepted':False,'production_candidate_activated':False}
    Path('/redpad/output/f5-exact-frontend.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__=='__main__':main()
