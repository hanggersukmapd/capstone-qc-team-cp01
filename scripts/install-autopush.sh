#!/bin/sh
# Pasang hook post-commit untuk autopush. Jalankan sekali per clone:
#   sh scripts/install-autopush.sh
set -e
root=$(git rev-parse --show-toplevel)
hook="$root/.git/hooks/post-commit"
cp "$root/scripts/autopush-hook.sh" "$hook"
chmod +x "$hook"
echo "autopush aktif: $hook"
echo "Setiap 'git commit' otomatis 'git push origin <branch>'."
echo "Matikan sementara dengan: git commit --no-verify"
