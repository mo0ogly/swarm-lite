#!/usr/bin/env bash
# client_wait.sh with a frozen copy of the client first on PATH (the app moves ~/.local/bin/claude by itself).
export PATH=/mnt/trials/tmp/lite-chain/client-2.1.354:$PATH DISABLE_AUTOUPDATER=1
exec /mnt/trials/tmp/lite-chain/client_wait.sh "$@"
