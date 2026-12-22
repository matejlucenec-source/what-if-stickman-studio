"""Push a private Kaggle GPU kernel that runs Kimodo for the jobs in a JSON file, wait, download the BVH files.
python3 kimodo_push.py jobs.json outdir   (env KAGGLE_API_TOKEN, HF_TOKEN)"""
import json, os, subprocess, sys, time, tempfile
jobs, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
user = os.environ.get('KAGGLE_USER') or subprocess.run("kaggle config view | awk -F': ' '/username/{print $2}'", shell=True, capture_output=True, text=True).stdout.strip()
print('kaggle user:', repr(user))
src = open(here + '/run_template.py').read().replace('__HF_TOKEN__', os.environ['HF_TOKEN'].strip()).replace('__JOBS__', json.dumps(json.load(open(jobs))))
d = tempfile.mkdtemp(); open(d + '/run.py', 'w').write(src)
kid = f'{user}/klaus-kimodo'
json.dump({'id': kid, 'title': 'klaus-kimodo', 'code_file': 'run.py', 'language': 'python', 'kernel_type': 'script', 'is_private': True,
           'enable_gpu': True, 'enable_internet': True, 'dataset_sources': [], 'competition_sources': [], 'kernel_sources': []}, open(d + '/kernel-metadata.json', 'w'))
r = subprocess.run(['kaggle', 'kernels', 'push', '-p', d], capture_output=True, text=True); print(r.stdout, r.stderr)
if r.returncode:
    sys.exit(1)
time.sleep(60)
while True:
    s = subprocess.run(['kaggle', 'kernels', 'status', kid], capture_output=True, text=True).stdout.strip(); print(time.strftime('%H:%M'), s, flush=True)
    if any(k in s.lower() for k in ('complete', 'error', 'cancel')):
        break
    time.sleep(60)
subprocess.run(['kaggle', 'kernels', 'output', kid, '-p', out])
print(open(out + '/log.txt').read()[-5000:] if os.path.exists(out + '/log.txt') else 'no log')
