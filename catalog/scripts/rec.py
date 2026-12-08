# usage: python3 rec.py 'n:id n:id' ['n=title=New title' 'n=makes=a,b']
import json, sys
try: d = json.load(open('progress.json'))
except Exception: d = {}
for pair in sys.argv[1].split():
    n, i = pair.split(':'); d.setdefault(n, {})['id'] = i
for o in sys.argv[2:]:
    n, k, v = o.split('=', 2); d.setdefault(n, {})[k] = v.split(',') if k == 'makes' else v
json.dump(d, open('progress.json', 'w'))
print(len(d), 'recorded')
