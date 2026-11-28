#!/bin/sh
# Autopush: setiap commit langsung didorong ke origin.
# Pasang dengan: sh scripts/install-autopush.sh
branch=$(git symbolic-ref --short HEAD 2>/dev/null) || exit 0
# Lewati saat rebase/merge supaya tidak mendorong kondisi setengah jadi.
[ -d "$(git rev-parse --git-dir)/rebase-merge" ] && exit 0
[ -d "$(git rev-parse --git-dir)/rebase-apply" ] && exit 0
[ -f "$(git rev-parse --git-dir)/MERGE_HEAD" ] && exit 0

git push -q origin "$branch" 2>/dev/null || {
  echo ""
  echo "[autopush] push gagal — cek koneksi atau jalankan: git push origin $branch"
}
exit 0
