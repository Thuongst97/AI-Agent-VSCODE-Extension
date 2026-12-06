RUN_DIR=run_v03 MODES=lean TG_VERSION=0.3 python3 harness.py step 2>&1 | python3 -c "
import sys,json
for l in sys.stdin:
  l=l.strip()
  if l.startswith('{'): j=json.loads(l); print('JOB', j['id'], j['model'])
  else: print(l)"
python3 -c "
import json;s=json.load(open('run_v03/state.json'))
for k,b in s['branches'].items():
  print(k, ' | '.join(f\"{x['kind'][0]}{x.get('turn','')}:{x.get('passed','')}/{x.get('total','')} in{x.get('in',x.get('haiku_in'))} out{x.get('out',x.get('haiku_out'))}\" for x in b['steps']), 'DONE '+str(b.get('final')) if b['done'] else '')"
