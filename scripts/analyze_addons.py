#!/usr/bin/env python3
import json,glob,sys
files=sorted(glob.glob('addons/*.json'))
print('ANALYSIS START')
from collections import defaultdict
key_files=defaultdict(list)
for f in files:
    try:
        d=json.load(open(f))
    except Exception as e:
        print(f'{f} -> ERROR: {e}')
        continue
    keys=sorted(d.keys())
    print(f'{f}: keys={keys}')
    if 'css' in d:
        css=d['css']
        findings=[]
        if '#panel' in css or '#top-bar' in css or 'backdrop-filter' in css or 'filter:' in css:
            findings.append('panel/backdrop/filter')
        if 'font-size' in css:
            findings.append('font-size')
        if 'visibility' in css or 'display' in css:
            findings.append('visibility/display')
        if findings:
            print('  -> modifies:', ','.join(findings))
    if 'dconf' in d:
        print('  -> dconf keys:', list(d['dconf'].keys()))
    for k in d.keys(): key_files[k].append(f)
print('\nOVERLAPPING KEYS:')
for k,fs in sorted(key_files.items()):
    if len(fs)>1:
        print(f'  {k}: in {len(fs)} files -> {fs}')
print('ANALYSIS END')
