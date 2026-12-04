#!/bin/sh
# Keeps bot.py running: restarts it after a browser crash. Stop with: touch STOP (bot exits 0, loop ends).
cd "$(dirname "$0")" || exit 1
mkdir -p logs
# macOS: keep the machine awake while the worker runs; other systems have no caffeinate
KEEP_AWAKE=""; command -v caffeinate >/dev/null 2>&1 && KEEP_AWAKE="caffeinate -ims"
while :; do
    $KEEP_AWAKE .venv/bin/python bot.py >> logs/stdout.log 2>&1
    code=$?
    [ "$code" -eq 0 ] && break            # clean exit (STOP file)
    echo "$(date '+%F %T') bot exited with $code, restarting in 20 s" >> logs/stdout.log
    sleep 20
done
