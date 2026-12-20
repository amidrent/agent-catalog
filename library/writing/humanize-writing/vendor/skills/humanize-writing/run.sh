#!/usr/bin/env bash
set -euo pipefail

skill_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
python="${XDG_DATA_HOME:-$HOME/.local/share}/humanize-writing/.venv/bin/python"
case ${1:-} in
    scan|verify) script=$1; shift ;;
    *) echo 'Usage: bash run.sh {scan|verify} [arguments...]' >&2; exit 2 ;;
esac
if [[ ! -x "$python" ]]; then
    printf 'Missing dependencies. Run: bash %q/setup.sh (requires uv and Python 3.11)\n' "$skill_dir" >&2
    exit 1
fi
export HF_HUB_OFFLINE=1
exec "$python" -B "$skill_dir/scripts/$script.py" "$@"
