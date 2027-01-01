#!/bin/bash
# sess-s.sh (MYSQL=1 for MySQL) <log name> <session id or new> <prompt> [project dir]
S=/private/tmp/claude-501/s/482476619610/scratchpad
cd "${4:-$S/run/shop-orders}" || exit 1
export PGHOST=127.0.0.1 PGPORT=5544 PGUSER=tester PGDATABASE=${DB:-shop}
A="Read Write Edit Glob Grep Bash(psql *) Bash(python3 *) Bash(ls *) Bash(wc *) Bash(head *) Bash(tail *) Bash(cat *) Bash(mkdir *) Bash(grep *) Bash(sort *) Bash(diff *) Bash(cut *) Bash(awk *) Bash(sed *) Bash(echo *) Bash(shasum *) Bash(cd *) Bash(find *) Bash(tee *) Bash(date *)"
if [ -n "$MYSQL" ]; then
 A="$A Bash(mysql *) Bash(bash sql/*) Bash(sh sql/*) Bash(chmod *)"
 export PGPORT=1 PGDATABASE=none MYSQL_HOST=127.0.0.1 MYSQL_TCP_PORT=3344 MYSQL_UNIX_PORT=$S/db/m.sock MYSQL_TEST_LOGIN_FILE=$S/db/mylogin.cnf
fi
R=(); [ "$2" != new ] && R=(--resume "$2")
claude -p "$3" "${R[@]}" --model claude-sonnet-5-6 --effort high --setting-sources project --permission-mode acceptEdits \
 --allowedTools "$A" \
 --output-format stream-json --verbose < /dev/null > "$S/logs/$1.jsonl" 2> "$S/logs/$1.err"
python3 - "$S/logs/$1.jsonl" <<'PY'
import json,sys
for l in open(sys.argv[1]):
    try: d=json.loads(l)
    except: continue
    if d.get('type')=='result': print('SESSION',d['session_id'],'| turns',d.get('num_turns'),'| min',round(d.get('duration_ms',0)/60000,1),'| usd',d.get('total_cost_usd'),'| denied',[x.get('tool_input') for x in d.get('permission_denials',[])][:5]); print(d.get('result'))
PY
