#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
venv="${XDG_DATA_HOME:-$HOME/.local/share}/humanize-writing/.venv"
export UV_PYTHON_DOWNLOADS=never

if [[ ! -x "$venv/bin/python" ]]; then
    uv venv --python 3.11 "$venv"
fi
python="$venv/bin/python"

# Keep the CPU wheel index separate from PyPI (Linux x86_64).
if [[ $(uname -sm) == 'Linux x86_64' ]]; then
    uv pip install --python "$python" --index https://download.pytorch.org/whl/cpu 'torch==2.8.0+cpu'
fi
uv pip install --python "$python" -r requirements.txt
uv pip check --python "$python"

"$python" -B - <<'PY'
import stanza
from pathlib import Path
from stanza.resources.common import DEFAULT_MODEL_DIR

stanza.download('ru', package='default_fast', processors='tokenize,pos,lemma,depparse',
                download_json=not (Path(DEFAULT_MODEL_DIR) / 'resources.json').is_file())
PY
"$python" -B scripts/embeddings.py
