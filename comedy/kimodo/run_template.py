# Kaggle GPU job: Kimodo text-to-motion -> BVH (filled in by kimodo_push.py; private kernel)
import os, subprocess, json, sys, time
os.environ['HF_TOKEN'] = os.environ['HUGGING_FACE_HUB_TOKEN'] = '__HF_TOKEN__'
os.environ['TEXT_ENCODER_DEVICE'] = 'cpu'
W = '/kaggle/working'
log = open(W + '/log.txt', 'w')
def sh(c):
    log.write('$ ' + c + '\n'); log.flush()
    r = subprocess.run(c, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    log.write(r.stdout[-6000:] + '\n'); log.flush(); return r.returncode
sh('nvidia-smi; free -g; python --version')
sh('pip install -q "git+https://github.com/nv-tlabs/kimodo.git"')
JOBS = json.loads('''__JOBS__''')
for j in JOBS:
    t = time.time()
    c = f'kimodo_gen "{j["text"]}" --model {j.get("model", "Kimodo-SOMA-RP-v1")} --duration "{j["dur"]}" --output {W}/{j["name"]} --bvh --bvh_standard_tpose --seed {j.get("seed", 1)}'
    if j.get('constraints'):
        json.dump(j['constraints'], open(f'{W}/{j["name"]}_c.json', 'w')); c += f' --constraints {W}/{j["name"]}_c.json'
    rc = sh(c); log.write(f'JOB {j["name"]} rc={rc} {time.time() - t:.0f}s\n'); log.flush()
sh(f'ls -la {W}')
