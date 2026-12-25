#!/usr/bin/env python3
"""BoA - one Kaggle commit, several lip-sync jobs. Fixed formula since 25.12.2026.
Notebook cell (Save Version -> Save & Run All):
  import urllib.request as u; exec(u.urlopen('https://raw.githubusercontent.com/belovedofallahkids/boa-render/<commit>/kaggle/run_batch.py').read().decode().replace('JOBS_FILE_HERE','kaggle/jobs/<file>.json').replace('REF_HERE','<commit>'))
Every job runs in its own runner process (one runner for all jobs ran out of RAM on 21.12), then SyncNet, then a mouth/voice count.
Audio rule: 0.4 s silence before AND after the sentence, no pause inside it, closed-mouth reference image."""
import json, os, subprocess, time, urllib.request
REF, JF = 'REF_HERE', 'JOBS_FILE_HERE'
RAW = 'https://raw.githubusercontent.com/belovedofallahkids/boa-render/' + REF + '/'
W = '/kaggle/working'; O = W + '/out'
os.makedirs(O, exist_ok=True)
def say(*a): print('BATCH', time.strftime('%H:%M:%S'), *a, flush=True)
for src, dst in (('kaggle/run_infinitetalk.py', W + '/run_it.py'), ('kaggle/syncnet_eval.sh', '/tmp/sn.sh')):
    urllib.request.urlretrieve(RAW + src, dst)
jobs = json.loads(urllib.request.urlopen(RAW + JF).read())
say('jobs', [j['name'] for j in jobs])
for j in jobs:
    json.dump([j], open(W + '/jobs.json', 'w'))
    t = time.time(); say('JOB', j['name'])
    r = subprocess.run(f'cd {W} && python -u run_it.py >> {O}/run.log 2>&1', shell=True)
    v = f"{O}/{j['name']}_00001-audio.mp4"
    say('END', j['name'], 'rc', r.returncode, 'file', os.path.exists(v) and os.path.getsize(v), f'{time.time()-t:.0f}s')
    subprocess.run("pkill -f 'main.py --listen 127.0.0.1'; sleep 5", shell=True)
    if not os.path.exists(v):
        print(subprocess.run(f'tail -c 1500 {O}/run.log', shell=True, capture_output=True, text=True).stdout, flush=True); continue
    s = subprocess.run(f"bash /tmp/sn.sh {v} {j['name']}", shell=True, capture_output=True, text=True)
    say('SN', j['name'], ' '.join(s.stdout.split()) or s.stderr[-300:])
say('ALL DONE')
