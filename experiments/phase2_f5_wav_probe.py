"""Authored WAV I/O in the candidate sandbox; never generated speech.

The first execution's original receipt and trailing-newline envelope correction
are preserved separately. This reusable form writes a canonical JSON envelope.
"""
import hashlib
import json
from pathlib import Path
import sys

def main():
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(json.loads(sys.argv[1]))
    import torch,torchaudio,soundfile,numpy as np
    from pydub import AudioSegment
    from redpad_pipeline.voice_native_contracts import inspect_f5_reference
    from redpad_pipeline.native_voice_worker import validate_wav
    path=Path('/redpad/output/authored-contract.wav')
    x=(.03*np.sin(2*np.pi*315*np.arange(4800)/24000)).astype('float32')
    soundfile.write(str(path),x,24000,subtype='PCM_16')
    audio,rate=torchaudio.load(str(path));segment=AudioSegment.from_file(str(path))
    assert rate==24000 and list(audio.shape)==[1,4800] and torch.isfinite(audio).all()
    assert segment.frame_rate==24000 and segment.channels==1 and segment.sample_width==2
    inspect_f5_reference(path);validate_wav(path,24000)
    error=float(np.max(np.abs(audio.numpy()[0]-x)));assert error<=1/32768+1e-7
    report={'status':'PASS_AUTHORED_WAV_IO_ONLY','sample_rate':24000,'frames':4800,
        'channels':1,'width':2,'torchaudio_default_backend_load':'PASS','pydub_wav_without_ffmpeg':'PASS',
        'reference_and_native_wav_guards':'PASS','max_pcm16_roundtrip_error':error,
        'fixture_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'real_speech_generated':False,
        'trained_vocoder_executed':False,'model_inference':False,'gpu':False}
    Path('/redpad/output/wav-io.json').write_text(json.dumps(report,indent=2)+'\n')
    path.unlink();print(json.dumps(report),flush=True)

if __name__=='__main__':main()
