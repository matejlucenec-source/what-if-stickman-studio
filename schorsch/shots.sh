cd /home/claude/what-if-stickman-studio; T=$(python3 - "$@" <<'P'
import json,sys
e={s['id']:s for s in json.load(open('schorsch/idiot.json'))['shots']}
print(','.join('%.2f'%(e[a.split(':')[0]]['t0']+(e[a.split(':')[0]]['t1']-e[a.split(':')[0]]['t0'])*float((a.split(':')+['.6'])[1])) for a in sys.argv[1:]))
P
); bash /tmp/one.sh idiot schorsch13 $T b
