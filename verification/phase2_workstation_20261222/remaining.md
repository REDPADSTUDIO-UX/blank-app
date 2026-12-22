# Phase 2 remaining gates — 22 December 2026

Base dad9d6da88a2b29c89711b17669fda674e430a71. Scope is offline integration engineering. No live host, GPU allocation, pilot, download, inference, rights change or launch approval. Preserve 17/18 model-free profiles. This fraction does not measure overall Phase 2 completion.

## What actually needs the device

1. On the selected Linux boot, enumerate the real GPU, driver and device nodes. Check exclusive access, real free VRAM and cgroup-adjusted RAM for each target. Reconcile the CUDA driver ABI and permitted device operations inside the existing isolated runtime. Confirm device visibility and denial of unapproved devices, no driver override and no fallback. The kit checks node identity, one visible device, CUDA allocation and import. Full ioctl policy and GPU process cleanup require separate real-host evidence.
2. Native Wan Animate 2 is the only missing model-free profile. Validate the approved source against the real CUDA stack, native BF16, imports, isolated startup and the existing project's complete profile acceptance criteria. Record one profile result only after full review. No inference or weights needed for the kit's import check. Treat the 80 GiB capacity gate separately from import success.
3. Bind IndicF5 to the approved GPU runtime. Validate FP32 CUDA:0 tensor placement, no meta or CPU tensors, matched torchaudio ABI, reviewed mel-only decoder and actual available memory before generation. Prior CPU binding and static reference integrity remain valid for their original scope. The kit stops at the model-free import and allocation stage.
4. When all independent gates are closed, measure actual peak memory and run only separately authorized trained workloads under the isolated controller. For IndicF5 use the existing reservation root and original prepared ID, at most one authorized job, no retries. Validate the resulting 24 kHz waveform and preserve raw output. For a native Wan generation require its own job authority and verify real frames, duration and provenance. Neither generation is part of profile 18's model-free count. No other model is assumed authorized by this list.

## Dependencies that a GPU alone cannot resolve

- New host access, installation authority, exact offline Python and binary locks, immutable source staging, approved ABI paths, independent review of the generated spec and kernel boundary on that boot. These require the target filesystem and trusted operator evidence. Do not invent hashes. The kit ships no third-party binaries, hardware-specific lock, credential, model weight or private data.
- Existing model bundle, safe loader, auxiliary source and rights reviews remain mandatory where incomplete. LTX metadata already verified. No fresh license, download or commercial clearance follows from a model-free test. Keep alternate profiles separate.
- The private v2 reference is already verified on Cloud Shell. The Studio launch flag was false. Do not copy private material, fork the one-job ledger, recreate consent or reserve another attempt. Future host transfer, if needed, requires its own authorized secure path and reconciliation with the original ledger.
- Human listening and creative review require genuine outputs. Do not substitute a test marker or generate a review sample outside authorization. Preserve TTS 0/1, old decoder 1/1 and Story 9/11 with no authorized retry.
- Modal pilot remains unused at 0/1. Prior SDK and lifecycle blockers stand. No alternative provider retested. Do not start Phase 3 based on profile count alone.

## Verification performed for this package only

14 offline unit tests passed on Python 3.12. Tests exercised the pinned profile registry, Studio resource preflight including the free-memory boundary, rejection of invalid or multiple GPUs, duplicate JSON keys, wrong hashes, insecure paths, links, duplicate receipts, source omissions, ABI exclusions, package metadata and the 16-line boundary parser. A synthetic command construction test substituted filesystem fixtures and inspected the actual launcher arguments without executing Bubblewrap. Direct child invocation was denied. Plan output matched planning.json. Runbook Bash blocks passed syntax checking. No hardware compatibility or security acceptance has been inferred from these tests.

The authoring environment did not qualify as the target host. Its system tools failed the root-ownership prerequisite. No kernel probe or CUDA step executed there. No final creative output is available from the kit.
