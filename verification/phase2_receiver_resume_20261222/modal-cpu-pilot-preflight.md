# Modal CPU pilot preflight, 22 December 2026

Base 859782fe617551514b6b5082529aa34abb76367c. Phase 2 remains blocked at 17/18 model-free. This record updates the historical pilot approval status only. Preserve reference-integrity.json and all existing gates.

Owner authorized one model-free CPU sandbox conditional on verified zero out-of-pocket cost. No sandbox created, authorization unused. No token, app, image build, storage, endpoint, GPU, private data transfer, model load or inference. No automatic retries. TTS 0/1, decoder 1/1, Story 9/11. No Phase 3.

## Prelaunch findings

Authenticated Overview and Usage limit showed USD 1 included monthly compute, USD 1 provider-set usage limit, USD 0 used and charged. A higher limit requires a payment method. [Budget documentation](https://modal.com/docs/guide/budgets) implies USD 0 at default settings. The effective net spend setting was not displayed separately. No billing settings changed.

No reviewed combination of existing app, image digest, SDK version, probe source and controller-loss cleanup was established. Stop before creation. No approval for new backend or auxiliary resources. Verify a single create with no automatic reissue on ambiguous transport errors before launch.

[SDK](https://modal.com/docs/reference/modal.Sandbox) candidate hard ceilings are cpu=(1,1), memory=(1024,1024) MiB, timeout at most 180 seconds, GPU omitted, block_network=True. Enforce the total wall deadline including teardown. A request alone permits bursting. [Lifecycle](https://modal.com/docs/guide/sandbox-lifecycle) counts running exec commands as activity. Idle timeout cannot establish controller-loss cleanup. Require a reviewed independent fail-closed supervisor and external termination evidence. Do not reuse a terminated sandbox or start a second to fill evidence gaps.

## Mandatory contract assessment

All rows unverified on Modal. These are evidence requirements, not test results.

| Guarantee | Remaining evidence |
|---|---|
| Private paths | Synthetic denial tests for reads, enumeration, links and inherited file descriptors |
| Immutable inputs | Exact reviewed source, runtime and ABI hashes plus denied mutation |
| Confined writes | Only output and temp writable, including via links |
| Network | Denied external traffic, DNS, IPv6, host loopback and unauthorized local sockets |
| Process isolation | No host PID disclosure or cross-process memory access |
| Privileges | Sanitized environment and descriptors, no secrets or privilege gain |
| Devices | CPU must expose no GPU. NVIDIA allowlist and ABI cannot be accepted here |
| Limits | Observe hard CPU, memory, wall and output bounds without fallback |
| Cleanup | Observe timeout, cancellation and controller loss with detached descendants. A single terminal event alone cannot prove all three |
| Durable state | Synthetic restart, reservation and consent/QC checks without touching real ledgers |
| Provenance | Immutable evidence, no automatic promotion or synthetic acceptance |

No CUDA proposal triggered. Do not repeat accepted Cloud Shell tests or re-upload private references.
