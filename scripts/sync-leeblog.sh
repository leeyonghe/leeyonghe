#!/usr/bin/env bash
# leeblog.store 의 발행 글 목록을 README.md 의 LEEBLOG 표시 사이에 반영하고,
# 바뀐 것이 있을 때만 커밋·푸시한다. cron 으로 주기 실행.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
exec 9>/tmp/sync-leeblog.lock
flock -n 9 || exit 0

git pull -q --rebase origin main

section="$(docker exec -i leeblog-web python manage.py shell < scripts/leeblog_section.py 2>/dev/null \
  | sed -n '/^@@BEGIN@@$/,/^@@END@@$/p' | sed '1d;$d')"
[ -n "$section" ] || { echo "$(date '+%F %T') 블로그 목록을 가져오지 못함" >&2; exit 1; }

SECTION="$section" python3 - <<'PY'
import os, re
p = "README.md"
s = open(p, encoding="utf-8").read()
new = "<!-- LEEBLOG:START -->\n" + os.environ["SECTION"] + "\n<!-- LEEBLOG:END -->"
s2, n = re.subn(r"<!-- LEEBLOG:START -->.*?<!-- LEEBLOG:END -->", lambda m: new, s, flags=re.S)
assert n == 1, "README 에 LEEBLOG 표시가 없음"
if s2 != s:
    open(p, "w", encoding="utf-8").write(s2)
PY

if ! git diff --quiet -- README.md; then
  git add README.md
  git commit -q -m "Sync leeblog.store posts"
  git push -q origin main
  echo "$(date '+%F %T') README 갱신·푸시"
fi
