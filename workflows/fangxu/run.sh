#!/bin/sh
set -eu
dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
cd "$dir/../.."
out=${1:?Choose a new project output path, e.g. build/fangxu-next}
py=${FONT_PYTHON:-python3}
"$py" "$dir/build.py" "$out"
"$py" "$dir/check-fonts.py" "$out"
"$py" "$dir/check-web.py" "$out"
"$py" "$dir/package.py" "$out"
shasum -a 256 -c build/web-regular/epub-before.sha256
