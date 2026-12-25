#!/bin/bash
cd "$(dirname "$0")"; export APP_URL=file:///home/claude/japanese-with-yuri/app/src/main/assets/index.html
for l in "$@"; do
 CAPLANG=$l timeout 500 python3 capk.py 2 talk kq word gbook je me > /tmp/cap_$l.txt 2>&1
 CAPLANG=$l CAPCOLOR=light CAPDIR=$PWD/out/lt_$l timeout 200 python3 capk.py 2 dday >> /tmp/cap_$l.txt 2>&1
 python3 jftcap.py $l >> /tmp/cap_$l.txt 2>&1
 echo done >> /tmp/cap_$l.txt
done
