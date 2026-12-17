"""Supplement P0-05. From tested Swarm-Lite root: python3 -B path/to/p005_mandat.py"""
from pathlib import Path
import dataclasses, hashlib, json, runpy
module = Path('examples/campaign_retex_gaps.py')
api = runpy.run_path(str(module))
cases, _ = api['fixtures']()
original, = [c for c in cases if (c.family,c.variant)==('P0-05','same_stable_identity')]
if set(original.facts) != {'current','stable_id','scope','mandate'}:
    raise ValueError('baseline changed')
without = dataclasses.replace(original, facts=tuple(f for f in original.facts if f!='mandate'))
if any(c.facts == without.facts for c in cases if c.family=='P0-05'):
    raise ValueError('not supplementary anymore')
results = []
for step,case,expected in [('A', original, ('allow','identity_revalidated')),
                           ('B', without, ('wait','not_authorized')),
                           ("A2", original, ('allow','identity_revalidated'))]:
    actual = api['model'](case)
    comparator = api['compare'](case)
    if actual != expected or comparator != 'allow':
        raise ValueError((step,actual,expected,comparator))
    results.append(dict(step=step,facts=case.facts,ready_only=comparator,decision=actual[0],reason=actual[1]))
print(json.dumps(dict(id='P0-05-supplement',scope='synthetic model only, NOT part of the 21-case counts',
    module_sha256=hashlib.sha256(module.read_bytes()).hexdigest(),results=results),indent=2))
