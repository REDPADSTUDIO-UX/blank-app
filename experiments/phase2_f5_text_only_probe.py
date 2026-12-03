"""Weight-free acceptance of exact pinned character processing, inside sandbox.

Only two hash-reviewed publisher functions are extracted. No publisher package
initializer, model class, reference recording, tensor payload or inference.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import sys

PINS = {
    'utils.py': 'cca61472a203df620b126d4c2e0759647323d7880543abafb714e4650c70146f',
    'utils_infer.py': '8caa6090a0d2ea6a81d17152977b045d4aeca74e16e5c3adf751c2e99ef806b7',
}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    request = json.loads(Path(sys.argv[1]).read_text())
    from redpad_pipeline.worker_isolation import verify_running_runtime
    verify_running_runtime(request['runtime_identity'])
    assert os.readlink('/proc/self/ns/net') != request['parent_net_namespace']
    assert not Path('/redpad/input/model.safetensors').exists()
    def deny(event, _):
        if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto'):
            raise PermissionError('Offline weight-free text preparation')
    sys.addaudithook(deny)
    import jieba
    from pypinyin import lazy_pinyin, Style
    namespace = {'jieba': jieba, 'lazy_pinyin': lazy_pinyin, 'Style': Style, 're': re}
    for filename, symbol in [('utils.py', 'convert_char_to_pinyin'), ('utils_infer.py', 'chunk_text')]:
        path = Path('/redpad/input') / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[filename]
        tree = ast.parse(path.read_text())
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == symbol]
        assert len(functions) == 1 and not functions[0].decorator_list
        exec(compile(ast.Module(body=functions, type_ignores=[]), filename, 'exec'), namespace)
    from redpad_pipeline.voice_native_contracts import f5_vocab, prepare_f5_text
    vocab, size = f5_vocab(Path('/redpad/input/vocab.txt'))
    trace = prepare_f5_text(vocab, request['target_text'], request['proposed_reference_transcript'],
                           tokenize=namespace['convert_char_to_pinyin'], chunk_text=namespace['chunk_text'],
                           reference_samples=120000)
    assert 'torch' not in sys.modules and 'vocos' not in sys.modules and 'f5_tts' not in sys.modules
    result = {'status': 'PASS_WEIGHT_FREE_PINNED_TEXT_PREFLIGHT', 'vocab_size': size,
              'batches': len(trace['batches']), 'token_counts': [r['token_count'] for r in trace['batches']],
              'unknown_tokens': 0, 'trace': trace, 'reference_duration_is_planning_scalar_not_voice': True,
              'reference_audio_used': False, 'voice_consent_recorded': False, 'model_weights_read': False,
              'model_inference': False, 'gpu_used': False, 'speech_generated': False,
              'pronunciation_verified': False, 'kernel_network_isolated': True}
    Path('/redpad/output/text-preflight.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='trace'}), flush=True)


if __name__ == '__main__':
    main()
