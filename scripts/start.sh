#!/data/data/com.termux/files/usr/bin/bash
set -e
cd "$HOME/awam"

if [ -f run/server.pid ] &&
   kill -0 "$(cat run/server.pid)" 2>/dev/null; then
    echo "AWAM already running."
    exit 0
fi

nohup python -u server.py > logs/server.log 2>&1 &
echo $! > run/server.pid
sleep 2

if curl -fsS http://127.0.0.1:5088/api/health; then
    echo
    echo "AWAM CORE ONLINE"
else
    echo "Server failed. Check logs/server.log"
    exit 1
fi
