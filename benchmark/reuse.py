import json, os, shutil, subprocess, filecmp
reused = 0
while True:
    out = subprocess.run(['bash', 'show3.sh'], capture_output=True, text=True).stdout
    st = json.load(open('run_v03/state.json'))
    jobs = [b['job'] for b in st['branches'].values() if b['job'] and not os.path.exists(b['job']['reply'])]
    n = 0
    for j in jobs:
        old_p = j['payload'].replace('/run_v03/', '/run_v02/')
        old_r = j['reply'].replace('/run_v03/', '/run_v02/')
        if os.path.exists(old_p) and os.path.exists(old_r) and filecmp.cmp(old_p, j['payload'], shallow=False):
            shutil.copy(old_r, j['reply']); n += 1
    reused += n
    if n == 0:
        break
print('reused', reused)
print(out)
