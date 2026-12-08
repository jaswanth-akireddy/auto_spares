import json, re
items = json.load(open('list.json'))

MAKES = [
 ('volkswagen', r'\b(vw|volkswagen|polo|vento|virtus|jetta|ameo|golf|taigun|tiguan|t ?roc|dsg)\b'),
 ('skoda', r'\b(skoda|octavia(mk[\d.]+)?|laura|slavia|kushaq|rapid|fabia|karoq|superb|kodiaq|dsg)\b'),
 ('maruti-suzuki', r'\b(maruti|swift|ertiga|jimny|baleno|brezza)\b'),
 ('hyundai', r'\b(hyundai|i ?20|elantra|creta|verna|venue)\b'),
 ('honda', r'\b(honda|jazz|civic|city)\b'),
 ('toyota', r'\b(toyota|innova|fortuner|hycross|hilux|crysta)\b'),
 ('bmw', r'\b(bmw|f10|f30|g30)\b'),
 ('mercedes-benz', r'\b(mercedes|benz|gla200|w212)\b'),
 ('audi', r'\b(audi)\b'),
 ('mahindra', r'\b(mahindra|thar)\b'),
 ('land-rover', r'\b(land rover|defender)\b'),
]
TYPES = [  # first match wins
 ('Gear knobs', r'gear knob'),
 ('Paddle shifters', r'paddle'),
 ('Steering', r'steering'),
 ('Brakes', r'brake|rotor'),
 ('Suspension', r'spring|shock|coilover'),
 ('Air filters', r'filter'),
 ('Spark plugs', r'spark plug'),
 ('Exhaust', r'exhaust|end can|tips?\b'),
 ('Tail lights', r'tail ?lights?|taillight|tailight'),
 ('Headlights', r'headlight'),
 ('Fog lamps and LED', r'fog lamp(s)?(?! grill)|flash bar'),
 ('Eyelids', r'eye ?lid|eyebrow'),
 ('Badges and logos', r'\blogos?\b|badge'),
 ('Side skirts', r'skirt'),
 ('Bonnets', r'\bhood\b|bonnet'),
 ('Grilles', r'grill'),
 ('Bumpers and diffusers', r'bumper|diffuser|splitter|front lip|\blip\b(?!.*spoiler)'),
 ('Spoilers', r'spoiler'),
 ('Body kits', r'body kit|kit|conversion|fender'),
 ('Interior', r'pedal|armrest|key cover|headlight switch|switch'),
 ('Exterior trim', r'louver|quater|quarter|mirror|antenna|mud flap|valve cap'),
]
BRANDS = [('Brembo', r'brembo'), ('BMC', r'\bbmc\b'), ('Bilstein', r'bilstein'), ('Eibach', r'eibach'), ('Triple S', r'triple s'),
          ('Lumax', r'lumax'), ('NGK', r'\bngk\b'), ('Brake Kraft', r'brake kraft'), ('Dr Nano', r'dr nano'), ('Esperer Motors', r'esperer')]
STYLE = ['Mugen RR', 'Mugen', 'Oettinger', 'AMG', 'Type R', 'TRD', 'M Sport', 'M Performance', 'GTI', 'GLI', 'R Line', 'WRC', 'vRS', 'GR']
KEEP = {'vw':'VW','bmw':'BMW','gti':'GTI','gli':'GLI','wrc':'WRC','vrs':'vRS','mk8':'MK8','mk7':'MK7','mk5':'MK5','mk3':'MK3','mk3.5':'MK3.5','abs':'ABS','pp':'PP',
        'led':'LED','drl':'DRL','dsg':'DSG','tsi':'TSI','tdi':'TDI','trd':'TRD','amg':'AMG','uu':'UU','iq':'IQ','oem':'OEM','lci':'LCI','e63':'E63','g30':'G30','f10':'F10',
        'f30':'F30','m3':'M3','m5':'M5','gr':'GR','bmc':'BMC','ngk':'NGK','rs':'RS','gt':'GT','r':'R','i20':'i20','6r':'6R','6c':'6C','5e':'5E','fd2':'FD2','g60':'G60','g68':'G68',
        'w212':'W212','w213':'W213','gla200':'GLA200','lm':'LM','f1':'F1','p85121':'P85121','fb576':'FB576','cb':'CB','rr':'RR','abs.':'ABS','1.2l':'1.2L','t':'T','roc':'Roc'}
FIX = [(r'mettalic', 'metallic'), (r'metalic', 'metallic'), (r'quater', 'quarter'), (r'replacment', 'replacement'), (r'converstion', 'conversion'),
       (r'\bstich\b', 'stitch'), (r'tailight', 'tail light'), (r'octaviamk', 'octavia mk'), (r'\bpain rotors', 'plain rotors'), (r'middle peace', 'middle piece'),
       (r'\bi 20\b', 'i20'), (r'\bsuitable for\b', 'for'), (r'\bin abs material\b', 'ABS'), (r'\s+,', ','), (r'\s*/\s*', ' / '), (r'\s+', ' '),
       (r'batman spoiler', 'batwing spoiler'), (r'\bsunzet\b', 'sunset')]

def tc(s):
    out = []
    for w in s.split(' '):
        lw = w.lower()
        core = re.sub(r'[^\w.]+$', '', lw); tail = lw[len(core):]
        lead = re.match(r'^[^\w]*', core).group(0); core2 = core[len(lead):]
        if core2 in KEEP: out.append(lead + KEEP[core2] + tail)
        elif re.match(r'^\d', core2): out.append(w if not w.isupper() else lead + core2 + tail)
        else: out.append(lead + core2[:1].upper() + core2[1:] + tail)
    t = ' '.join(out)
    t = re.sub(r'\b(And|With|For|In|On|Of|To|The|Or)\b', lambda m: m.group(1).lower(), t)
    return t[0].upper() + t[1:]

def clean_title(n):
    s = n.strip().rstrip('.')
    for a, b in FIX: s = re.sub(a, b, s, flags=re.I)
    s = tc(s)
    s = s.replace('Volkswagen Polo', 'VW Polo').replace('Volkswagen ', 'VW ') if s.startswith('Volkswagen') else s
    for st in STYLE:
        s = re.sub(r'\b' + re.escape(st) + r'\b(?!-Style)', st + '-Style', s)
    s = re.sub(r'(\w)-Style-Style', r'\1-Style', s)
    s = s.replace('Mugen-Style RR', 'Mugen RR-Style').replace('Batwing Spoiler', 'Batwing-Style Spoiler')
    s = s.replace('Esperer Motors ', '').replace('Esperer Brand ', '').replace('Esperer ', '')
    return s.strip()

def classify(it):
    n = it['name'].lower()
    makes = [m for m, rx in MAKES if re.search(rx, n)]
    if 'universal' in n or 'all cars' in n: makes.append('universal')
    t = next((t for t, rx in TYPES if re.search(rx, n)), 'Accessories')
    v = next((b for b, rx in BRANDS if re.search(rx, n)), 'Red Line')
    return makes, t, v

plan, skipped = [], []
for it in items:
    n = it['name'].lower()
    if 'akrapovic' in n: skipped.append((it['name'], 'replica of a trademarked brand')); continue
    if it['price'] == 0: skipped.append((it['name'], 'no price on IndiaMART')); continue
    if 'honda highness' in n: skipped.append((it['name'], 'motorcycle part')); continue
    makes, t, v = classify(it)
    if not makes: makes = ['universal']
    plan.append(dict(id=it['id'], slug=it['slug'], name=it['name'], title=clean_title(it['name']), price=it['price'], unit=it['unit'].title(),
                     type=t, makes=makes, vendor=v, img=it['img']))
json.dump(plan, open('plan.json', 'w'), indent=0)
json.dump(skipped, open('skipped.json', 'w'), indent=0)
from collections import Counter
print(len(plan), 'to import;', len(skipped), 'skipped')
print('TYPES', Counter(p['type'] for p in plan).most_common())
print('MAKES', Counter(m for p in plan for m in p['makes']).most_common())
print('VENDORS', Counter(p['vendor'] for p in plan).most_common())
print('SKIPPED', skipped)
