#!/bin/sh
# macOS Terminal entry point. The shared runner owns all campaign logic.
set -eu
here=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
exec /bin/sh "$here/demo-retex.sh" "$@"
