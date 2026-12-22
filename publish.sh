#!/usr/bin/env bash
# Build and test the committed tree. Upload only with an explicit version and --upload.
set -euo pipefail
cd "$(dirname "$0")"
die() { echo "$*" >&2; exit 1; }

[[ $# -eq 1 || ( $# -eq 2 && $2 == --upload ) ]] || die "Usage: ./publish.sh VERSION [--upload]"
version=$1
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || die "Expected a version like 1.6.0"
revision=$(git rev-parse HEAD)
git diff --quiet "$revision" -- || die "Commit tracked changes first."
echo "Building $version from $revision"

if [[ ${2:-} == --upload ]]; then
    [[ $(git ls-remote --exit-code origin refs/heads/master | cut -f1) == "$revision" ]] ||
        die "Could not confirm that HEAD matches origin/master."
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/src"
git archive "$revision" | tar -x -C "$work/src"
python="${PYTHON:-$PWD/.venv-release/bin/python}"
if [[ ! -x $python ]]; then
    python3 -m venv .venv-release
    python="$PWD/.venv-release/bin/python"
fi
"$python" -m pip install setuptools build twine -r "$work/src/pip-req.txt"
cd "$work"
[[ $(cd src && "$python" setup.py --version) == "$version" ]] ||
    die "setup.py does not declare $version."
"$python" -m build --outdir "$work/dist" src
wheels=(dist/*.whl)
sources=(dist/*.tar.gz)
[[ ${#wheels[@]} == 1 && ${#sources[@]} == 1 ]] || die "Expected one wheel and one source archive."
"$python" -m twine check --strict "${wheels[0]}" "${sources[0]}"
"$python" -m pip install --no-deps --no-index --target site "${wheels[0]}"
export PYTHONPATH="$work/site"
"$python" - "$version" <<'PY'
import sys
from importlib.metadata import version
import readability
if version("py-readability-metrics") != sys.argv[1] or readability.__version__ != sys.argv[1]:
    sys.exit("Wheel and runtime versions must match the requested release.")
PY
"$python" -c "import nltk; nltk.data.find('tokenizers/punkt_tab/english/')" 2>/dev/null ||
    "$python" -m nltk.downloader -q -e punkt_tab
"$python" -m unittest discover -v -s src/test

if [[ ${2:-} == --upload ]]; then
    "$python" -m twine upload --repository-url https://upload.pypi.org/legacy/ \
        --username __token__ "${wheels[0]}" "${sources[0]}"
else
    echo "Checks passed. To publish, run ./publish.sh $version --upload"
fi
