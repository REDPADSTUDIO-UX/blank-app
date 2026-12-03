"""Check this new safe checkpoint only; no model, old suites, host or network."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def main():
    checks = []

    def require(condition, label):
        if not condition:
            raise AssertionError(label)
        checks.append(label)

    read = lambda name: json.loads((HERE / name).read_text())
    matrix = read('18-profile-current-gates.json')
    prior = json.loads((ROOT / matrix['source_matrix']).read_text())
    require(set(matrix['profiles']) == set(prior['profiles']) and len(matrix['profiles']) == 18,
            'Exact original eighteen profiles retained')
    for pid, row in matrix['profiles'].items():
        require(all(row[key] == prior['profiles'][pid].get(key)
                    for key in ('repo', 'revision', 'registry_adapter', 'cpu_startup', 'secure_binding')),
                'Original selected profile and startup evidence preserved: ' + pid)
    require(sum(row['model_free_verdict'].startswith('PASS')
                for row in matrix['profiles'].values()) == 17, 'Seventeen historical PASS, no new profile promoted')
    scope = read('tts-owner-amendment.json')
    require(hashlib.sha256((ROOT / scope['proposal']).read_bytes()).hexdigest() == scope['proposal_sha256'],
            'New conditional authorization bound to unchanged original proposal')
    ledger = read('tts-call-ledger.json')
    require((ledger['reserved_jobs'], ledger['submitted_jobs'], ledger['remaining_jobs']) == (0, 0, 1),
            'No real TTS reservation or submission')
    private = read('private-tts-authorization-receipt.json')
    require(private['authorization_retained'] is True and private['existing_reservation'] is False,
            'Actual canonical private authorization receipt, no unresolved prior reservation')
    host = read('hf-private-host-result.json')
    require(host['actual_cpu_preflight']['returncode'] == 1 and
            host['actual_cpu_preflight']['stderr'] == 'unshare: unshare failed: Operation not permitted\n'
            and host['final_state'] == 'PAUSED' and not host['actual_gpu_allocation_verified'],
            'New actual host failure preserved without GPU or fabricated PASS')
    require(host['visibility'] == 'private' and host['hardware_selected'] == 'ZeroGPU Free',
            'New host remained private and free')
    progress = read('progress.json')
    require(progress['old_decoder_forward_budget'] == {'consumed': 1, 'ceiling': 1, 'remaining': 0},
            'Exhausted decoder budget remains exhausted')
    require(progress['reference_consent'] == 'OWNER_CONFIRMED_NOT_SUBMITTED',
            'No fabricated reference or actor consent')
    require(progress['new_model_calls'] == 0 and progress['new_checkpoint_downloads'] == 0
            and progress['new_checkpoint_hashes'] == 0 and progress['phase3_started'] is False,
            'No repeated inference, weights, hashes or Phase 3')
    render = read('render-save-safety.json')
    require(len(render['services']) == 3 and all(s['autoDeploy'] == 'no' and
            s['autoDeployTrigger'] == 'off' and s['preview_generation'] == 'off'
            for s in render['services']), 'Read-only Render deployment safeguards')
    recovery = json.loads((ROOT / 'verification/phase2_recovery_20261201/progress.json').read_text())
    require(recovery['latest_verified_continuation']['progress'] == str(HERE.relative_to(ROOT) / 'progress.json'),
            'Recovery index points to current state, not stale authorization')
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip()
    require(branch == 'feature/video-music-editing-studio', 'Authorized feature branch only')
    untouched = subprocess.check_output(['git', 'diff', 'c6956e31e2bbec2a729375263bd7d7e0591ea375', '--',
        'verification/phase2_decoder_20261202/call-ledger.json',
        'verification/phase2_final_tts_20261203',
        'redpad_pipeline', 'streamlit_app.py', 'assets/professional'], cwd=ROOT)
    require(not untouched, 'Historical ledgers, worker, Dashboard and model selections unchanged')
    require(read('new-cpu-tests.json')['distinct_tests'] == 7, 'Only seven new unit tests counted')
    result = {'status': 'PASS_CHECKPOINT_CONSISTENCY_ONLY', 'checks': checks,
              'count': len(checks), 'model_generation': False,
              'independent_review': False, 'old_accepted_suites_repeated': False}
    (HERE / 'evidence-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'checks': len(checks)}))


if __name__ == '__main__':
    main()
