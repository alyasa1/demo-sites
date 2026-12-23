#!/usr/bin/env python3
"""Build one clinic sample site into the repo root.

Usage: python3 _outreach/build_site.py '<json>'
JSON keys: slug, name, area ("" if none), addr, l1, l2 (address lines),
           phone (display text), wa (digits like 923001234567, or "" if no WhatsApp),
           tel (digits with +, only needed when wa is "", e.g. "+92518732809"; "" for none)
Writes <repo>/<slug>/index.html and prints the public URL.
"""
import json, html, os, re, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
T = open(os.path.join(HERE, 'clinic-template.html'), encoding='utf-8').read()
c = json.loads(sys.argv[1])
slug = c['slug']; assert re.fullmatch(r'[a-z0-9-]+', slug), slug
nm = html.escape(c['name'], quote=False)
wa = c.get('wa', '') or 'NOWA'
vals = {'NAME': nm, 'AREA': c.get('area', ''), 'ADDR': html.escape(c['addr'], quote=False),
        'ADDR_L1': html.escape(c['l1'], quote=False), 'ADDR_L2': html.escape(c['l2'], quote=False),
        'PHONE': html.escape(c['phone']), 'WA': wa,
        'MAPQ': urllib.parse.quote_plus(c['name'] + ' ' + (c.get('area') or '') + ' Islamabad')}
s = T
for k, v in vals.items():
    s = s.replace('{{' + k + '}}', v)
assert '{{' not in s
s = s.replace('NAME = "' + nm + '"', 'NAME = ' + json.dumps(c['name']))
if not c.get('area'):
    s = s.replace('<span style="white-space:nowrap">,</span> ', '')
    s = s.replace('</svg>, Islamabad</span>', '</svg>Islamabad</span>')
    s = s.replace('Dental clinic, </small>', 'Dental clinic, Islamabad</small>')
    s = s.replace(' in , Islamabad', ' in Islamabad')
    s = s.replace('looks after families in  and nearby sectors', 'looks after families across Islamabad')
    bad = [l.strip()[:100] for l in s.splitlines() if re.search(r'in  |, ,| , Islamabad|>, ', l)]
    assert not bad, bad
if wa == 'NOWA':
    tel = c.get('tel') or ''
    s = s.replace('https://wa.me/NOWA', 'https://wa.me/').replace('const WA = "NOWA"', 'const WA = ""')
    s = s.replace('tel:+NOWA', ('tel:' + tel) if tel else '#')
    s = s.replace('/ "NOWA"', '')
    assert 'NOWA' not in s, [l for l in s.splitlines() if 'NOWA' in l][:3]
s = '\n'.join(l for l in s.split('\n') if 'name="claude:search"' not in l)
assert 'claude' not in s.lower()
d = os.path.join(ROOT, slug)
os.makedirs(d, exist_ok=True)
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)
print('https://demo.misbahdigital.com/' + slug + '/')
