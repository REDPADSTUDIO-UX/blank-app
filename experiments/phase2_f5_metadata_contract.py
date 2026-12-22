"""Metadata-only candidate preflight; cannot authorize weights or production.

This reads the publisher's rendered tensor metadata and prior meta-device
receipt. It does not read checkpoint bytes, execute source or construct models.
"""
import argparse
import hashlib
import json
from pathlib import Path

REVISION='fb652a96e508091045890dae5bb99fe511facbcf'
CHECKPOINT_SHA256='ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c'
CHECKPOINT_BYTES=1402789408
MEL_BUFFERS={'feature_extractor.mel_spec.mel_scale.fb':[513,100],
             'feature_extractor.mel_spec.spectrogram.window':[1024]}


def inspect_metadata(metadata,prior_architecture):
    if (metadata.get('repo'),metadata.get('revision'),metadata.get('path'),
        metadata.get('sha256'),metadata.get('bytes')) != (
        'ai4bharat/IndicF5',REVISION,'model.safetensors',CHECKPOINT_SHA256,CHECKPOINT_BYTES):
        raise ValueError('Exact authenticated publisher pointer identity required')
    tensors=metadata.get('tensors')
    if not isinstance(tensors,dict) or len(tensors)!=447:
        raise ValueError('Complete 447-tensor metadata view required')
    sizes=0
    for name,row in tensors.items():
        if not isinstance(name,str) or not name.startswith(('ema_model._orig_mod.','vocoder._orig_mod.')):
            raise ValueError('Mixed or unreviewed wrapper state prefix')
        if not isinstance(row,dict) or set(row)!={'shape','dtype'} or row['dtype']!='F32':
            raise ValueError('Exact published FP32 tensor metadata required')
        shape=row['shape']
        if not isinstance(shape,list) or len(shape)>8 or any(type(n) is not int or n<1 or n>1_000_000 for n in shape):
            raise ValueError('Bounded positive tensor shape required')
        count=1
        for n in shape:count*=n
        sizes+=count*4
    if sizes>CHECKPOINT_BYTES or CHECKPOINT_BYTES-sizes>1_000_000:
        raise ValueError('Tensor payload estimate inconsistent with pointer size')
    expected={**prior_architecture,**MEL_BUFFERS}
    if len(prior_architecture)!=81 or len(expected)!=83:
        raise ValueError('Complete reviewed MIT architecture receipt required')
    actual={k.removeprefix('vocoder._orig_mod.'):v['shape']
            for k,v in tensors.items() if k.startswith('vocoder._orig_mod.')}
    if actual!=expected:
        raise ValueError('Exact trained vocoder key/shape metadata does not match candidate')
    report={'status':'PASS_METADATA_ONLY','checkpoint_revision':REVISION,
        'checkpoint_sha256_from_pointer':CHECKPOINT_SHA256,'checkpoint_bytes_from_pointer':CHECKPOINT_BYTES,
        'tensor_rows':len(tensors),'vocoder_rows':len(actual),'ema_rows':len(tensors)-len(actual),
        'tensor_payload_bytes_from_metadata':sizes,'header_bytes_inferred_not_read':CHECKPOINT_BYTES-sizes,
        'decoder_architecture':'Vocos mel, ConvNeXt 512/1536/8, ISTFT 1024/256',
        'all_83_vocoder_keys_and_shapes_match':True,'compiled_prefix_mapping':'vocoder._orig_mod. -> vocoder.',
        'model_free_metadata_preflight':True,'checkpoint_payload_verified':False,
        'tensor_values_compared':False,'trained_decoder_waveform_verified':False,
        'commercial_checkpoint_rights_verified':False,'production_or_runtime_approval':False}
    return report


def require_trained_acceptance(report):
    # Metadata, old signal fixtures and a JSON PASS cannot establish learned
    # compatibility, legal rights or production approval.
    raise ValueError('Trained checkpoint payload/state/waveform/rights acceptance is absent; candidate remains inactive')


def main():
    p=argparse.ArgumentParser();p.add_argument('metadata',type=Path);p.add_argument('architecture',type=Path)
    p.add_argument('output',type=Path);a=p.parse_args()
    report=inspect_metadata(json.loads(a.metadata.read_text()),json.loads(a.architecture.read_text()))
    report['metadata_receipt_sha256']=hashlib.sha256(a.metadata.read_bytes()).hexdigest()
    report['prior_architecture_receipt_sha256']=hashlib.sha256(a.architecture.read_bytes()).hexdigest()
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
