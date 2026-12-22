# Phase 2 decision record — 22 December 2026

Base 3996e1f3589d4f3f95209b5e6b989ef821f0bca0. Keep 17/18 model-free, Phase 3 closed. This supersedes the upload and pilot-approval instructions in historical progress records. Preserve reference-integrity.json. No re-upload or new consent. Conditional CPU pilot authorized and unused. No sandbox creation request sent. TTS 0/1, historical decoder 1/1, Story 9/11 with no retry. Launch authorization for speech remains false.

## Review outcome

The recorded USD 1 provider cap matches the USD 1 monthly compute allowance. [Modal budget rules](https://modal.com/docs/guide/budgets) establish a hard workspace cap and a default net limit equal to usage limit less credits. For the recorded cycle and covered compute only this bounds net spend at zero under those conditions. A second UI field is not intrinsically required. Do not transfer this conclusion across billing resets, changed limits, uncovered charges or stale balances. No account recheck performed.

Pinned vendor source review, not an installed wheel attestation:

- [Python V2 create](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/py/modal/sandbox/_impl_v2.py#L241-L255) does not pass a retry override. [Unary transport](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/py/modal/_grpc_client.py#L73-L140) selects Retry by default. [Default count](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/py/modal/_utils/grpc_utils.py#L320) is five, [policy](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/py/modal/_utils/grpc_utils.py#L627) uses that count. A request identifier can deduplicate operations without preventing transmission retries.
- [Go V2](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/go/sandbox_impl_v2.go#L93) and [JS V2](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/js/src/sandbox_impl_v2.ts#L209-L235) also call through clients with retry defaults ([Go](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/go/client.go#L384), [JS](https://github.com/modal-labs/modal-client/blob/3b9bc61718895899aa27af36f5735785e27df0ac/js/src/client.ts#L369-L408)). No end-to-end one-send guarantee established for the reviewed defaults. This does not rule out future supported configurations. Do not patch private transports, substitute a Function, or test by firing a live request.
- No reviewed existing app/image digest, installed SDK hash, ABI closure or provider-enforced cleanup on controller loss established. [Lifecycle](https://modal.com/docs/guide/sandbox-lifecycle) treats active commands as activity. Idle timeout cannot serve as the controller lease. One sandbox cannot demonstrate three independent final shutdown causes on the same instance. Separate child-level tests must never be represented as provider-level teardown evidence.

## Fail-closed design and self-review

No adapter or new security backend. The offline model has no I/O except its result. It assumes trusted event classification, serialized durable updates and an independent supervisor. These assumptions are unverified on Modal.

1. Bind the approval, unique run nonce, existing app, immutable SDK/image/probe digests, specific runtime and budget cycle in one record. Refuse missing, stale or mismatched evidence. Require one CPU, hard memory 1024 MiB, CPU only, network blocked, no secrets in worker, no endpoints, mounts, model assets, private data, persistence or retries. Enforce the full existing isolation contract and output cap. No inference ledger writes.
2. Atomically claim one slot and durably mark it spent before issuing any create. A concurrent contender must lose. If the process crashes between commit and send, consume the slot conservatively. Never resend after restart, delayed acknowledgement or ambiguous failure. Use only read-only reconciliation by nonce and identity. Without conclusive evidence, quarantine indefinitely.
3. Start a monotonic 180-second outer deadline before dispatch. Require a provider-enforced absolute cutoff including queue delay, teardown and a measured safety margin. Do not send if a delayed create can outlive it. Bound every RPC by remaining time. A runtime-relative timeout alone cannot prove this property.
4. Before permitting any child, require an independent supervisor outside worker control with authority to terminate the whole containment unit. Bind authenticated heartbeat sequence, run identity and expiry to a short non-renewable-on-loss lease capped by the outer deadline. Reject replay or stale events. Missing heartbeat, supervisor failure, cancellation, output overflow or deadline must revoke execution and trigger external teardown. A local finally block cannot handle controller death. No extra cloud resource authorized.
5. Require fresh same-run provider termination and independent absence of descendants, including detached processes, before closing. Retain a failure even after cleanup. No terminal status alone promotes a profile. Preserve original evidence and pending claims against rollback. No private logs in Git.

Run python3 -I -B controller_model.py in this directory. Python 3.12 offline review explored 1024 gate combinations, malformed and missing fields, 13 reachable abstract states and 338 transitions. During review, gate revocation was moved ahead of normal exit handling. Checked single dispatch, sticky failure, denial on missing evidence, terminal states, and two-part closure. No proof of physical cleanup, timing, atomic storage, SDK behavior or live security. All eleven Modal contract rows remain unverified. No CUDA validation approval requested.

## Remaining work by dependency

| Requires actual GPU under the existing project rules | Evidence still needed |
|---|---|
| Secure device boundary | Actual NVIDIA device allowlist, matching driver and ioctl ABI, isolated CUDA imports, usable VRAM and no forced fallback on the chosen host |
| Native Wan Animate 2 | Outstanding profile 18 on a compatible isolated CUDA host, then separately gated real video output |
| IndicF5 approved research path | CUDA runtime binding and eventual single authorized speech run under the current plan. Static reference checks are complete. This is a project constraint, not a claim that all speech synthesis needs CUDA |

Separate non-GPU dependencies include controller and runtime attestation, executable authorization, commercial rights and provenance, full approved bundle verification where incomplete, and downstream human listening and creative QC. LTX publisher digest already recorded. Do not infer missing work from outdated receipts or treat extra Story calls as authorized. No generated output from this review.

## Other free hosts

- [ZeroGPU](https://huggingface.co/docs/hub/main/en/spaces-zerogpu) permits qualifying free accounts but requires Gradio. No verified compatible worker boundary, existing approved Space or device contract. No Space created.
- [Lightning](https://lightning.ai/docs/platform/overview/faq/billing) includes a CPU Studio. GPU credit coverage, hard zero charge and worker isolation not established for an authorized account.
- [SageMaker Studio Lab](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-lab.html) is closed to new users. No eligible existing session established. Do not substitute billed SageMaker.
- Retain past Colab and Kaggle results. No unchanged probes. An existing owner-controlled Linux NVIDIA machine is a candidate only after authorized access and host-specific acceptance. No device access inferred.

Resume on materially new evidence of supported single-send transport and independent bounded teardown with reviewed immutable runtime, or an authorized compatible existing free host. Do not recheck unchanged dashboards or recreate the reference.
