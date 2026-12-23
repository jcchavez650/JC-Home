#!/bin/bash
# resumable render queue: skips frames that already exist
cd "$(dirname "$0")"; . venv/bin/activate; mkdir -p frames logs
python - "$@" <<'P' > queue.txt
import re,sys
src=open('film.py').read(); S=eval('dict('+re.search(r'^S=dict\((.*?)\)\ndef',src,re.S|re.M).group(1)+')'); want=sys.argv[1:] or list(S)
for n in want:
    a,b=S[n]; f0,f1=round(a*24),round(b*24)
    for i in range(f0,f1,30): print(n,i,min(i+30,f1))
P
nice -n 5 xargs -P 2 -L 1 sh -c 'python film.py $0 render $1 $2 >> logs/$0.log 2>&1 || echo FAIL $0 $1 $2 >> logs/fail.txt' < queue.txt
echo queue done
