---
name: ml-gpu-runtime
description: Check GPU memory and precision, restore CUDA after installing rtmlib, and preserve decimal timestamps in clip filenames.
---

# ML GPU runtime

## Check the allocated GPU first

Before writing a training or inference loop, run `nvidia-smi --query-gpu=name,memory.total,memory.free,compute_cap --format=csv` in the actual job environment. A 32B model needs about 65 GB for BF16 weights alone. Budget separately for activations, the inference cache or training state.

- **H100 (80 GB):** Check free VRAM and test native FP8 with the intended runtime and checkpoint. Hardware support alone does not guarantee the runtime uses FP8.
- **A100 (40 GB):** The BF16 weights do not fit, and Ampere lacks native FP8. For inference, pin a compatible 4-bit AWQ/GPTQ checkpoint by revision and test it at the target context length. Do not assume the same memory budget covers training.

## Restore CUDA after installing rtmlib

`rtmlib` can silently pull in CPU `onnxruntime` alongside `onnxruntime-gpu`. Both install the same Python module, so removing the CPU package alone can leave a broken import. In the project's Python environment, install in this order with a GPU wheel compatible with the installed CUDA and cuDNN versions:

```sh
python -m pip install rtmlib &&
python -m pip uninstall -y onnxruntime &&
python -m pip install --force-reinstall --no-deps onnxruntime-gpu
```

On Linux with PyTorch's NVIDIA wheels, prepend their `nvidia/*/lib` directories before starting the job. Stop if the expected libraries are missing.

```sh
nvidia_libs=$(python - <<'PY'
from pathlib import Path
import torch

root = Path(torch.__file__).resolve().parent.parent
libs = sorted(p for p in root.glob("nvidia/*/lib") if p.is_dir())
if not libs:
    raise SystemExit("No NVIDIA wheel libraries found beside PyTorch")
print(":".join(map(str, libs)))
PY
) && export LD_LIBRARY_PATH="$nvidia_libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

## Verify execution before a long run

Check the provider on the actual ONNX session, not just the installed package. Replace `model.onnx` with the target model.

```python
import onnxruntime as ort

cuda = "CUDAExecutionProvider"
if cuda not in ort.get_available_providers():
    raise RuntimeError("CUDA provider unavailable")
session = ort.InferenceSession("model.onnx", providers=[cuda, "CPUExecutionProvider"])
if session.get_providers()[0] != cuda:
    raise RuntimeError("Session fell back to CPU")
```

Run a short batch of representative inputs while watching `nvidia-smi -l 1` in another terminal. Confirm the job's process, memory use and GPU activity. If utilization stays flat, inspect ONNX Runtime profiling for operators assigned to CPU before scaling up.

## Preserve decimal timestamps

`Path.with_suffix(".mp4")` treats the last `.00` in `clip_0.00_98.00` as an extension and produces `clip_0.00_98.mp4`. Format the full filename for both writes and cache lookups instead:

```python
from pathlib import Path

start, end = 0.0, 98.0
output = Path(f"clip_{start:.2f}_{end:.2f}.mp4")  # clip_0.00_98.00.mp4
```
