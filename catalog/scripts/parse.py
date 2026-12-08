import re, json, glob
items = {}
order = []
for f in sorted(glob.glob('raw_*.txt')):
    cat = None
    for line in open(f):
        line = line.rstrip('\n')
        if line.startswith('##'):
            cat = line[2:].strip().split(' (')[0]
            continue
        if '|' not in line: continue
        parts = [p.strip() for p in line.split('|')]
        name, price, unit, slug = parts[:4]
        img = parts[4] if len(parts) > 4 else 'NONE'
        m = re.search(r'(\d{8,})$', slug)
        pid = m.group(1) if m else None
        key = pid or ('noid:' + name.lower())
        rec = items.get(key)
        if not rec:
            rec = dict(id=pid, name=name, price=int(price or 0), unit=unit, slug=None if slug in ('NOURL',) or slug.startswith('?') else slug, img=None, cats=[])
            items[key] = rec; order.append(key)
        if slug and not slug.startswith('?') and slug != 'NOURL' and not rec['slug']:
            rec['slug'] = slug
        if img and img != 'NONE' and not rec['img']:
            rec['img'] = img
        if cat and cat not in rec['cats'] and not cat.startswith('other') and not cat.startswith('extras'):
            rec['cats'].append(cat)
json.dump([items[k] for k in order], open('list.json','w'), indent=0)
print(len(order), 'unique;', sum(1 for k in order if items[k]['slug']), 'with slug;', sum(1 for k in order if not items[k]['slug']), 'without slug;', sum(1 for k in order if items[k]['price']==0), 'no price')
