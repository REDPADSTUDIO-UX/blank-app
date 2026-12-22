# REDPAD Phase 2 workstation kit

Base `dad9d6da88a2b29c89711b17669fda674e430a71` on `feature/video-music-editing-studio`. Run from a clean checkout of the kit commit on an authorized, dedicated Linux workstation. The scripts depend on the rest of this repository. Installing only this directory will fail. No service, credentials, remote desktop, runner, production database or Internet access is required for diagnostics. No pilot or inference call is part of this kit.

## Scope and handoff

[18-profile matrix](planning.json) is generated from the pinned profile registry and worker dependency contracts. It includes model revisions, selected weight bytes, adapter status, minimum package names and planning targets. The historical asset filenames do not enable Phase 3. Keep the earlier 17/18 results. Only native Wan is missing at the profile stage. Do not re-run the other profiles for acceptance.

| Target | Single device plan | Available RAM | Diagnostic purpose |
|---|---:|---:|---|
| Native Wan Animate 2 | 80 GiB total and 72 GiB free | 128 GiB | Remaining model-free native profile, exact BF16 recipe |
| IndicF5 | 8 GiB total and 7.2 GiB free | 16 GiB | New CUDA binding only, FP32, reuse existing CPU evidence |
| Wan distilled | 64 GiB total and 57.6 GiB free | 96 GiB | Different profile, no substitution |

These are conservative registry gates, not measured model peaks. Check exact reported bytes. Even a nominal 80 GB card may report less than 80 GiB. RAM is MemAvailable limited by cgroup v2 ancestors. A 24 GiB 4090 can be screened for speech and model-free CUDA imports. It cannot satisfy the native Wan full-run gate, and the main Wan weight alone is 32,789,901,704 bytes (~30.54 GiB). Do not pool cards, quantize, offload or switch models. A small allocation is diagnostic only. Planning failure blocks any full run, not a separately approved source-only import.

## 1. Secure host preparation

Use an existing authorized machine. Stop if no approved local operator or trusted Linux installation is available. Do not change an editing workstation while it is in production use.

- Target native x86-64 Linux with cgroup v2, systemd, procfs, unprivileged user/mount/network/PID namespaces and non-setuid /usr/bin/bwrap. Use a dedicated unprivileged user. Keep AppArmor/SELinux, firewall, Secure Boot and system namespace policy intact. If user namespaces are denied, stop. Never enable privileged containers or change global sysctls to force a pass.
- Require distribution-signed Bubblewrap, util-linux (findmnt), coreutils, libc-bin (ldd), git and the host-approved signed NVIDIA driver and utilities. Match installed driver, libcuda SONAME and the reviewed CUDA build of Torch. See [NVIDIA Linux driver guide](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/ubuntu.html) and [NVIDIA SMI](https://docs.nvidia.com/deploy/nvidia-smi/index.html). No automatic driver installation or reboot. Reject driver overrides, emulation and unsupported ABI combinations. Use a single dedicated physical device at index 0, with nvidiactl and nvidia-uvm. No MIG, MPS, shared jobs or rendering during validation.
- A trusted standalone CPython 3.11+ controller must have its own complete standard library and no extra site startup hooks. Do not use /usr, /usr/local, a pyvenv, or a model runtime as the controller. Confirm the binary and entire prefix against independent trusted records. The kernel probe mounts this prefix read-only. Use a separate, fully hashed standalone runtime per target. Source, runtime, checkout and private state must be disjoint.
- Use a clean checkout with no secrets or untracked Python files. Compare the commit against the independently verified handoff SHA. Do not copy the private voice ZIP, Cloud Shell home, SQLite, model weights, API tokens or application credentials. Keep the checkout, controller, source, system libraries and runtime immutable during review and execution. Use read-only mounts for source/runtime. Reject writable parent paths controlled by other users. Restrict the private evidence directory to 0700 and files to 0600 on encrypted local storage.
- Use a dedicated cgroup with hard memory, process and wall limits, no swap and a private bounded temporary filesystem. The example below limits the diagnostic process tree to 16 GiB RAM, 2 CPU cores, 128 tasks, 180 seconds, with kill-on-unit-stop. These are local diagnostic limits, not a Modal authorization. Keep filesystem quotas on scratch. For the device inventory, use the target workload's actual cgroup so that measured memory reflects that workload. Host boundary and CUDA children also apply a CPU-time limit, 100 s wall timeout and 1 MiB per-file limit. If local containment is unavailable, stop.

## 2. Offline inventory and new-host boundary

Use Bash at repository root. Supply actual trusted absolute paths and the verified kit commit. Do not run the boundary against an already verified identical host. Preserve state across sessions. Never erase a started record to enable a retry.

```bash
set -euo pipefail
umask 077
: "${KIT_COMMIT:?verified commit required}" "${PY:?standalone controller absolute path required}"
test "$(git rev-parse HEAD)" = "$KIT_COMMIT"
test -z "$(git status --porcelain --untracked-files=all)"
git diff --exit-code dad9d6da88a2b29c89711b17669fda674e430a71 HEAD -- redpad_pipeline assets tests verification/kernel_phase1_20261121 redpad_video_studio.py
K="$PWD/verification/phase2_workstation_20261222"
S="$HOME/.redpad-phase2-workstation"
if [[ ! -e "$S" ]]; then mkdir -m 700 "$S"; fi
test ! -L "$S" && test "$(stat -c '%a:%u' "$S")" = "700:$(id -u)"
clean() { /usr/bin/env -i PATH=/usr/bin:/bin LANG=C HOME=/nonexistent "$PY" -I -B "$@"; }
bounded() {
  systemd-run --user --wait --pipe --collect --quiet --working-directory="$PWD" \
    -p MemoryMax=16G -p MemorySwapMax=0 -p TasksMax=128 -p CPUQuota=200% \
    -p RuntimeMaxSec=180 -p KillMode=control-group -p NoNewPrivileges=yes \
    /usr/bin/env -i PATH=/usr/bin:/bin LANG=C HOME=/nonexistent "$PY" -I -B "$@"
}
set -C
clean "$K/workstation.py" plan | cmp - "$K/planning.json"
clean "$K/workstation.py" inventory > "$S/inventory.json"
bounded "$K/workstation.py" boundary --state "$S"
```

Review inventory before continuing. A new host requires the unchanged 16-check kernel boundary for both workers. The kit rejects the known Cloud Shell boot, duplicate boundary attempts and missing checks. Exit 2 or any nonzero exit is blocked. A .started file without a matching result is an unresolved attempt. Reconcile manually and leave all evidence intact. On a new boot retain the old state and archive the old inventory/device snapshots under unique names before collecting new snapshots. Never carry forward a boundary across boots. Local evidence assumes trusted operator custody and is not an independent attestation.

## 3. Inventory the GPU only on the authorized workstation

```bash
clean "$K/workstation.py" device --state "$S" > "$S/device.json"
cat "$S/device.json"
```

This is the first step requiring a physical GPU. It calls nvidia-smi and checks the three device nodes. Record driver version and hashed GPU identity. Its planning report uses the Studio resource preflight. No memory peak, kernel policy, ioctl safety or actual inference is certified by nvidia-smi.

## 4. Prepare exact offline software

No internet installation or model download. Reuse only already approved offline artifacts. For any new runtime obtain independently reviewed locks for this OS, Python ABI and CUDA build. Do not substitute unpinned package names for a lock. Starting from a dedicated clean self-contained prefix in an offline build environment, the following optional staging command applies only to an independently verified wheelhouse and a complete transitive requirements file with SHA-256 hashes. Never execute it on an already frozen runtime.

```bash
: "${RUNTIME_PY:?}" "${WHEELHOUSE:?}" "${HASH_LOCK:?}"
/usr/bin/env -i HOME=/nonexistent PATH=/usr/bin:/bin PIP_CONFIG_FILE=/dev/null \
  "$RUNTIME_PY" -I -B -m pip --isolated install --no-index --no-cache-dir --no-compile \
  --require-hashes --only-binary=:all: --find-links "$WHEELHOUSE" -r "$HASH_LOCK"
```

Use only local files, with networking disabled. Reject remote URLs, editable requirements, extra indexes and scripts. Exclude symlinks, hardlinks, .git, bytecode and cache directories during trusted staging. Include all transitive distributions and native libraries. Review .pth startup files separately. Freeze the trees before hashing.

- Wan requires torch with CUDA and native BF16 support, OmegaConf, transformers and the reviewed pipeline's full import closure. Source revision 3ad2fef7d61d6200c9c653e0fe47be7616b323f3. Match all four publisher files in the [native source lock](../../assets/professional/phase3_native_source_lock.json). Include every reviewed import dependency under its original relative path. Keep weights out. The future complete install separately requires the registered main safetensors, T5, VAE, CLIP and both tokenizer directories. Retain the safe loader and origin review for each .pth asset.
- IndicF5 requires matching CUDA torch and torchaudio, transformers, soundfile, numpy, safetensors and the reviewed mel-only vocos 0.1.0+redpad.mel1. No Encodec or stock Vocos. Use the [selected voice source lock](../../assets/professional/phase3_voice_selected_source_lock.json) for f5_tts Python files and checkpoints/vocab.txt. No model.py execution, trained decoder, audio or transcript is needed for diagnostics.
- Prepare a private file named abi.paths in the state folder, one approved absolute Linux library mount destination per line. Include the runtime's ELF loader, complete dependency closure and libcuda.so.1 with the exact host SONAMEs. Use trusted package metadata and static ELF inspection. Never invoke ldd on untrusted inputs. Only the repository ABI allowlist is accepted. The helper hashes resolved root-owned files and preserves mount labels. No broad /usr or /dev binding.

```bash
: "${PROFILE:?wan_animate2 or indicf5}" "${SOURCE:?absolute source tree}" "${RUNTIME_PY:?}"
clean "$K/abi.py" "$S/abi.paths" "$S/$PROFILE.abi.json"
clean "$K/prepare.py" --profile "$PROFILE" --python "$RUNTIME_PY" --source "$SOURCE" \
  --inventory "$S/inventory.json" --device "$S/device.json" --state "$S" --abi "$S/$PROFILE.abi.json"
```

The result is an unapproved candidate. An authorized reviewer must compare every dependency, source and system file against independent approved origins, verify the controller and driver, and approve the exact digest and diagnostic scope. A digest generated from an unchecked local file is insufficient. Do not use production runtime approval as a shortcut. The kit does not write the Studio approval database.

## 5. Model-free CUDA validation only

After independent review, supply the approved SHA-256 out of band. Do not derive it automatically in this command. Use each profile only when its new host binding is required.

```bash
: "${APPROVED_SPEC_SHA256:?review required}"
bounded "$K/workstation.py" cuda --state "$S" --profile "$PROFILE" \
  --spec "$S/$PROFILE.candidate.json" --sha256 "$APPROVED_SPEC_SHA256"
```

The fixed diagnostic uses the existing Bubblewrap command, separate user/mount/net/PID namespaces, no capabilities, read-only input, pinned runtime and ABI, sanitized environment, native audit hook and device allowlist. It verifies an isolated CUDA allocation of one scalar and imports the reviewed profile source. No checkpoint or private reference mount, model construction, forward, output generation or inference reservation. A source import failure remains blocked. Review the JSON locally. No automatic retry, external transmission, promotion or inference follows. Exit 0 means only that the requested diagnostic completed.

## 6. Acceptance and remaining work

See [the remaining gates](remaining.md). Keep receipts private. Only redacted status, approved hashes, scope and pass/fail evidence belong on the feature branch. Do not change main, deploy, publish, or start Phase 3.
