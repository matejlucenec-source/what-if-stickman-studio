"""Sends one complete package with a 2-second test video through the real Telegram and removes every message again (nothing stays in the chat)."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tgpack as T
subprocess.run('ffmpeg -v error -y -f lavfi -i testsrc=s=1080x1920:d=2:r=30 -f lavfi -i sine=d=2 -shortest -pix_fmt yuv420p /tmp/t.mp4 && ffmpeg -v error -y -i /tmp/t.mp4 -frames:v 1 /tmp/t.jpg', shell=True, check=True)
real, ids = T.call, []
def call(m, f, files=None, must=True):
    r = real(m, {**f, 'disable_notification': 'true'} if m.startswith('send') else f, files, must)
    if m.startswith('send'): ids.append(r['message_id']); print(m, r['message_id'], {k: (r[k] if k != 'video' else {x: r[k].get(x) for x in ('width', 'height', 'duration')}) for k in ('text', 'video') if k in r}, [e['type'] for e in r.get('entities', [])])
    return r
T.call = call
try: T.package('pribehobox', 'LONG', '/tmp/t.mp4', '/tmp/t.jpg', 'Skúšobný názov', 'Popis.\n\nDruhý odsek.\n\n#a #b', 'tag, tag dva', 'Text\n\n#a #b')
finally: [real('deleteMessage', {'message_id': i}, must=False) for i in ids[1:]]
assert ids[1:] == list(range(ids[1], ids[1] + 7)), ids; print('OK: 7 messages in order')
