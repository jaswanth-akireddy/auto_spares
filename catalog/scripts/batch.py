import json, sys
p = json.load(open('plan.json'))
try: done = json.load(open('progress.json'))
except Exception: done = {}
g = {n for v in json.load(open('groups.json')).values() for n in v}
todo = [x for x in p if str(x['n']) not in done and x['slug'] and x['n'] not in g]
k = int(sys.argv[1]) if len(sys.argv) > 1 else 7
for x in todo[:k]:
    print(f"{x['n']}|{x['title']}|{x['type']}|{x['vendor']}|{x['price']}|{x['unit']}|{','.join(x['makes'])}|{x['id']}|{x['handle']}|{x['slug']}")
print('left', len(todo), 'done', len(done))
