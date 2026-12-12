#!/bin/sh
# Run from the pinned repository checkout; input is an external analysis JSON.
set -eu
if [ "$#" -ne 1 ]; then
    echo "Usage: scripts/rerun.sh /absolute/path/to/analysis.json" >&2
    exit 2
fi
case "$1" in
    /*) ;;
    *) echo "Use an absolute analysis path" >&2; exit 2 ;;
esac
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
exec python3 -m rerun reproduce "$1"
