import json, re
p = json.load(open('plan.json'))
skip_idx = {29, 58, 164}   # duplicate listings, and a Jimny NGK plug you already sell from N1 Racing
type_fix = {8: 'Body kits', 45: 'Bumpers and diffusers', 46: 'Bumpers and diffusers', 152: 'Exterior trim', 162: 'Interior',
            179: 'Gear knobs', 189: 'Spoilers', 205: 'Steering', 206: 'Steering', 224: 'Eyelids'}
make_fix = {39: ['volkswagen'], 194: ['volkswagen'], 196: ['volkswagen'], 197: ['volkswagen'], 198: ['volkswagen'], 199: ['volkswagen']}
title_fix = {
 1: 'BMW 5 Series F10 to G30 Conversion Body Kit', 2: 'Skoda Octavia vRS-Style Front Body Kit (MK3, 2014-2016)', 3: 'Honda Jazz RS-Style Body Kit',
 15: 'Honda Civic FD2 Mugen RR-Style Body Kit (Taiwan ABS)', 19: 'Mercedes-Benz W212 to W213 E63 AMG-Style Conversion Body Kit',
 83: 'VW Virtus / Taigun Automatic Gear Knob, Aluminium with Perforated Sides', 84: 'VW Virtus / Taigun Automatic Gear Knob, Aluminium with Black Leather',
 85: 'VW Virtus / Taigun Automatic Gear Knob, Aluminium with Black Alcantara Sides', 204: 'VW Virtus / Taigun Automatic Gear Knob, Aluminium with Red Alcantara',
 109: 'BMC Performance Air Filter (Car and Bike)', 112: 'BMC Performance Air Filter (Type 2)', 122: 'Hyundai i20 N Line Paddle Shifter Extenders (Red, Black, White)',
 131: 'Hyundai i20 N Line Spoiler', 140: 'Universal LED Flash Bar, 4 Bars, 24 Modes', 174: 'Mercedes-Benz GLA200 AMG-Style Body Kit',
 179: 'DSG Gear Knob, Brushed Aluminium with Alcantara Sides & Black Middle Piece', 213: 'Brembo Rear Brake Discs for Audi, Skoda & VW (Audi A3 8V 2012+ / Q2)',
 162: 'Auto Headlight Switch with Light Sensor for VW Polo', 2: 'Skoda Octavia vRS-Style Front Body Kit (MK3, 2014-2016)',
}
out = []
for i, x in enumerate(p):
    if i in skip_idx: continue
    if i in type_fix: x['type'] = type_fix[i]
    if i in make_fix: x['makes'] = make_fix[i]
    t = title_fix.get(i, x['title'])
    t = re.sub(r'\bMk (\d)', r'MK\1', t).replace('-Style-Style', '-Style').replace('Body Kits', 'Body Kit').replace('Mercedes Benz', 'Mercedes-Benz')
    t = re.sub(r'\s*\(\s*', ' (', t).replace('( ', '(')
    if t.startswith('Polo '): t = 'VW ' + t
    t = re.sub(r'\s+', ' ', t).strip()
    x['title'] = t
    x['n'] = len(out)
    out.append(x)
json.dump(out, open('plan.json', 'w'), indent=0)
print(len(out), 'products in plan')
for i in (1, 2, 3, 8, 15, 35, 45, 83, 140, 152):
    pass
