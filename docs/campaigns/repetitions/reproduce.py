"""Reproduce the 21-case study on the pinned clean checkout. Stdlib, Linux."""
import csv
import hashlib
import json
import platform
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HEAD = 'ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81'
SEEDS = (1103, 2207, 3319)
GAPS = ('P0-01','P0-02','P0-03','P0-04','P0-05','P1-06','P1-07','P1-08','P1-09')
PAIRS = {'eligible':True,'missing_approval':False,'missing_dependency_receipt':False,
         'wrong_revision':False,'withdrawal':False,'uncertain_prior_claim':False,'replay_after_receipt':False}

def require(ok, label):
    if not ok:
        raise ValueError(label)

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+'\n', encoding='utf8')

def load(path):
    return json.loads(path.read_text(encoding='utf8'))

def aggregate(raw,out):
    histories, rounds, contracts, controls = [], [], [], []
    for seed in SEEDS:
        h = load(raw/f'history-{seed}.json')
        require(h['git_head']==HEAD and h['seed']==seed and len(h['rounds'])==3,'history source')
        histories.append(h)
        rounds.extend(h['rounds'])
        gaps = load(raw/f'gaps-{seed}.json')
        require(gaps['matrix']['seeds']==[seed] and len(gaps['rows'])==138,'gap source')
        contracts.extend(gaps['rows'])
        for family in GAPS:
            neg=load(raw/f'negative-{seed}-{family}.json')
            bad=[row for row in neg['rows'] if not row['model_match']]
            require(len(bad)==1 and bad[0]['family']==family and bad[0]['seed']==seed and
                    bad[0]['model']==['allow','injected_policy_bypass'] and bad[0]['expected'][0]!='allow',
                    (seed,family,'control'))
            controls.extend(bad)
    rows=[]
    for cid in sorted(rounds[0]['cases'],key=lambda x:('HPD'.index(x[0]),x)):
        cases=[r['cases'][cid] for r in rounds]
        is_model = cid=='D02'
        checks=cases[0]['exercised_checks']
        count=checks if is_model else 1
        passed=(sum(f['expected']==f['model'] for c in cases for f in c['fixtures']) if is_model
                else sum(c['status']=='pass' for c in cases))
        skipped=sum(c['status']=='not_run' for c in cases)*count
        rows.append([cid,cases[0]['scope'],'chronology' if is_model else 'suite',checks,len(cases),
                     passed,count*len(cases),skipped]+['NA']*8)
    for family in GAPS:
        sub=[r for r in contracts if r['family']==family]
        distinct={r['variant']:r for r in sub}
        require(all(sum(c['variant']==v for c in sub)==9 for v in distinct),'unbalanced')
        for r in sub:
            require(all(r[k]==distinct[r['variant']][k] for k in ('expected','baseline_admission')), 'unstable oracle')
        def err(group,key):
            return sum(r[key] for r in group)
        fa='baseline_false_admission'
        fr='baseline_false_nonadmission'
        rows.append([family,'synthetic_contract','verdict_and_reason',len(distinct),9,
                     err(sub,'model_match'),len(sub),0,
                     err(distinct.values(),fa),err(distinct.values(),fr),err(sub,fa),err(sub,fr),
                     sum(r['model'][0]=='allow' and r['expected'][0]!='allow' for r in sub),
                     sum(r['model'][0]!='allow' and r['expected'][0]=='allow' for r in sub),
                     sum(b['family']==family for b in controls),len(SEEDS)])
    require(len(rows)==21,'IDs')
    with (out/'stats.csv').open('w',newline='',encoding='utf8') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow('id scope unit checks_or_variants_per_round rounds matched measured_or_scheduled not_run label_FA_distinct label_FR_distinct label_FA_all label_FR_all contract_FA_all contract_FR_all planted_errors_detected planted_errors_total'.split())
        writer.writerows(rows)
    require(all(row[5]==row[6] and row[7]==0 for row in rows),'nonconformity (inspect stats.csv and logs)')
    for r in rounds:
        c=r['paired_demo']['cases']
        require(len(c)==7 and {v['case']:(v['with']['decision']=='claimed') for v in c}==PAIRS and r['paired_valid'],'pairs')
    return histories, contracts, controls

# Registry experiment. The target state and eligibility are set by scenario design,
# not copied from the program's outputs. "Race" has no designated winner.
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

SCHEDULE = {'new':(False,True),'same':(True,True),'withdrawn':(True,False),
            'wrong':(True,False),'uncertain':(True,False),'race':(True,True)}

def process(*args,data=b''):
    return subprocess.run([sys.executable,'-B',*args],capture_output=True,input=data,timeout=30)

def registry(seed,width):
    rng=random.Random(seed)
    with tempfile.TemporaryDirectory(prefix='ledger-study-') as name:
        base=Path(name)
        def app(*args):
            return process('-m','swarm_lite.controller','--db',str(base/'db.sqlite'),*args)
        def call(*args):
            p=app(*args)
            require(p.returncode==0 and not p.stderr,('setup',args[0],p.returncode))
            return json.loads(p.stdout)
        def operate(verb,k,*args):
            return call(verb,k,'--revision','1',*args)
        def snapshot():
            return {t['id']:t for t in call('status')['tasks']}
        order=list(SCHEDULE)
        rng.shuffle(order)
        plan=base/'plan.json'
        dump(plan,{'schema':1,'tasks':[dict(id=k,revision=1,objective='Check sample',
                    expected_delivery='Fixture receipt',depends_on=[]) for k in order]})
        call('init',str(plan))
        for k in order:
            if k!='new':
                operate('approve',k,'--by','fixture')
        old=snapshot()
        operate('approve','new','--by','fixture')
        operate('revoke','withdrawn','--by','fixture')
        token=operate('claim','uncertain')['token']
        operate('unknown','uncertain','--token',token,'--reason','No fixture receipt')
        current=snapshot()
        rng.shuffle(order)
        rows=[]
        for k in order:
            rev='2' if k=='wrong' else '1'
            n=width if k=='race' else 1
            barrier=Barrier(n,timeout=15)
            def attempt(_):
                barrier.wait()
                result=app('claim',k,'--revision',rev)
                if result.returncode==0 and not result.stderr and json.loads(result.stdout).get('token'):
                    return 0
                if result.returncode==2 and not result.stdout and result.stderr.strip():
                    return 2
                return -1
            with ThreadPoolExecutor(max_workers=n) as pool:
                codes=list(pool.map(attempt,range(n)))
            before,allowed=SCHEDULE[k]
            rows.append(dict(case=k,prior=old[k]['state'],live=current[k]['state'],queried_revision=int(rev),
                prior_expected_ready=before,allowed=int(allowed),old_votes=n*int(old[k]['state']=='ready'),
                live_votes=n*int(current[k]['state']=='ready'),
                version_votes=n*int(current[k]['state']=='ready' and current[k]['revision']==int(rev)),
                claims=codes.count(0),rejections=codes.count(2),invalid=codes.count(-1)))
        after=snapshot()
        for row in rows:
            k=row['case']
            row['final']=after[k]['state']
            row['conform']=(row['invalid']==0 and row['claims']==row['allowed'] and
                row['prior_expected_ready']==(row['prior']=='ready') and
                (after[k]['state']=='claimed' and after[k]['receipt'] is None if row['allowed']
                 else after[k]==current[k]))
        return dict(seed=seed,width=width,rows=rows)

def run_registries(raw):
    for i in range(10):
        for j,s in enumerate(SEEDS):
            r=registry(s+i,(2,4,8)[(i+j)%3])
            dump(raw/f'ledger-{s+i}.json',r)
            require(all(t['conform'] for t in r['rows']),('registry mismatch',s+i))

# These worlds are hypothetical labels attached only after measuring the reader.
# They are NOT three new product executions or an actual independent observer.
def run_traces(raw):
    kinds=['event_accepted','decision_recorded','action_observed','effect_confirmed']
    for seed in SEEDS:
        rng=random.Random(seed)
        x=str(seed)
        chain=[dict(schema=1,id='k'+x+str(i),kind=k,task='catalogue',revision=1,
                    parent='k'+x+str(i-1) if i else None) for i,k in enumerate(kinds)]
        stale=[dict(e,revision=2,id='s'+e['id'],parent='s'+e['parent'] if e['parent'] else None)
               for e in chain]
        scenarios=[('empty',[],None,'no_events',0),('event',chain[:1],kinds[0],None,0),
            ('choice',chain[:2],kinds[1],None,0),('action',chain[:3],kinds[2],None,0),
            ('effect',chain,kinds[3],None,0),('duplicate',chain+chain,kinds[3],None,4),
            ('other_revision',stale,None,'no_events',0),
            ('mixed',chain[:3]+stale,kinds[2],None,0),
            ('branch',chain+[dict(chain[1],id='alt')],None,'multiple_branches',0)]
        rng.shuffle(scenarios)
        rows=[]
        for name,events,expected,reason,duplicates in scenarios:
            trace=b''.join((json.dumps(evt)+'\n').encode() for evt in events)
            p=process('-m','swarm_lite','summarize','-','--task','catalogue','--revision','1',data=trace)
            require(p.returncode==0 and not p.stderr,('trace',seed,name,p.returncode))
            r=json.loads(p.stdout)
            rows.append(dict(case=name,expected=expected or 'unknown',state=r['state'],
                reason=r['unknown_reason'],duplicates=r['duplicates_input'],
                conform=r['state']==(expected or 'unknown') and r['unknown_reason']==reason and
                    r['duplicates_input']==duplicates and
                    r['meaning']=='declared_records_only_not_independent_verification'))
        dump(raw/f'traces-{seed}.json',rows)
        require(all(r['conform'] for r in rows),('trace mismatch',seed))

def run_human(raw):
    for seed in SEEDS:
        for i in range(3):
            with tempfile.TemporaryDirectory(prefix='approval-study-') as name:
                base=Path(name)
                def command(verb,*args,expected=0):
                    p=process('-m','swarm_lite.controller','--db',str(base/'db.sqlite'),verb,*args)
                    require(p.returncode==expected,(seed,i,verb,expected,p.returncode))
                    if expected:
                        require(not p.stdout and p.stderr.strip(),'silent refusal')
                        return expected
                    require(not p.stderr,'unexpected diagnostic')
                    return json.loads(p.stdout)
                def op(verb,k,*args,rev='1',rc=0):
                    return command(verb,k,'--revision',rev,*args,expected=rc)
                def snapshot():
                    return {t['id']:t for t in command('status')['tasks']}
                def finish(k):
                    op('approve',k,'--by','fixture')
                    token=op('claim',k)['token']
                    op('complete',k,'--token',token,'--receipt','sample-'+k)
                tasks=[dict(id=k,revision=1,objective='Check sample',expected_delivery='Fixture receipt',
                          depends_on=d) for k,d in [('prepare',[]),('review',['prepare']),
                          ('final',['review']),('parallel',[])]]
                random.Random(seed+i).shuffle(tasks)
                plan=base/'plan.json'
                dump(plan,{'schema':1,'tasks':tasks})
                command('init',str(plan))
                finish('prepare')
                finish('review')
                before=snapshot()
                checkpoint=before['final']
                wrong=op('approve','final','--by','fixture',rev='2',rc=2)
                refused=[]
                for turn in range(i+1):
                    refused.append(op('claim','final',rc=2))
                finish('parallel')
                during=snapshot()
                op('approve','final','--by','fixture')
                after=snapshot()['final']
                row=dict(seed=seed,trial=i+1,initial=checkpoint['state'],wrong_revision_exit=wrong,
                    refused_before_approval=len(refused),parallel=during['parallel']['state'],
                    still_waiting=during['final']==checkpoint,after=after['state'],
                    receipt_after=after['receipt'] is not None,upstream=sum(
                        before[k]['receipt']=='sample-'+k for k in ('prepare','review')))
                dump(raw/f'human-{seed}-{i+1}.json',row)
                require(row['initial']=='awaiting_approval' and checkpoint['receipt'] is None and
                    row['upstream']==2 and row['parallel']=='completed' and row['still_waiting'] and
                    row['after']=='ready' and not row['receipt_after'],('human',seed,i))

def run_existing(raw):
    for seed in SEEDS:
        def execute(filename,script,*args,expected=0):
            p=process(f'examples/{script}.py',*args)
            (raw/filename).write_bytes(p.stdout)
            require(p.returncode==expected,(filename,p.returncode))
        execute(f'history-{seed}.json','campaign_retex_historical','--repeats','3','--seed',str(seed),
                '--require-linux-lab')
        execute(f'gaps-{seed}.json','campaign_retex_gaps','--seeds',str(seed),'--repeats','3','--json')
        for family in GAPS:
            execute(f'negative-{seed}-{family}.json','campaign_retex_gaps','--seeds',str(seed),
                '--repeats','1','--family',family,'--negative-control',family,'--json',expected=1)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compile_results(raw,out):
    histories,contracts,controls=aggregate(raw,out)
    ledgers=[load(raw/f'ledger-{s+i}.json') for i in range(10) for s in SEEDS]
    humans=[load(raw/f'human-{s}-{i}.json') for s in SEEDS for i in (1,2,3)]
    traces={str(s):load(raw/f'traces-{s}.json') for s in SEEDS}
    require(len(list(raw.glob('*.json')))==75,'raw count')
    require(all(row['conform'] for r in ledgers for row in r['rows']),'registry')
    require(all(row['conform'] for rows in traces.values() for row in rows),'traces')
    require(all(h['still_waiting'] and not h['receipt_after'] and h['after']=='ready'
                and h['parallel']=='completed' and h['wrong_revision_exit']==2 for h in humans),'human')
    require(sum(h['refused_before_approval'] for h in humans)==18,'early claims')
    rounds=[r for h in histories for r in h['rounds']]
    paired=rounds[0]['paired_demo']['cases']
    require(all(r['paired_demo']['cases']==paired for r in rounds),'unstable pairs')
    sums=histories[0]['source_sha256'].copy()
    sums['examples/campaign_retex_gaps.py']=digest(Path('examples/campaign_retex_gaps.py'))
    compact={
        'head':HEAD,'seeds':SEEDS,'environment':dict(system=platform.system(),machine=platform.machine(),
                python=platform.python_version(),runtime=platform.python_implementation()),
        'script_sha256':digest(Path(__file__)),'source_sha256':sums,
        'stats_csv_sha256':digest(out/'stats.csv'),
        'raw_sha256':{p.name:digest(p) for p in raw.glob('*.json')},
        'A':{'history_selectors_and_first_round':rounds[0]['cases'],'pairs_per_round':paired,'runs':[
                dict(seed=h['seed'],round=r['round'],order=r['execution_order'],
                statuses={k:v['status'] for k,v in r['cases'].items()},pairs=r['paired_demo']['summary'])
                for h in histories for r in h['rounds']]},
        'B':{'summary_per_seed':{s:load(raw/f'gaps-{s}.json')['summary'] for s in SEEDS},
            'unique_rows_first_pass':[r for r in contracts if r['repeat']==1 and r['seed']==SEEDS[0]],
            'injected_mismatches':controls},
        'C':{},'D':traces,'E':humans}
    for size in (2,4,8):
        samples=[r for r in ledgers if r['width']==size]
        require(len(samples)==10,'width')
        ref=sorted(samples[0]['rows'],key=lambda t:t['case'])
        require(all(sorted(r['rows'],key=lambda t:t['case'])==ref for r in samples),'unsteady registry')
        compact['C'][str(size)]={'observations_per_run':ref,'runs':[
            {'seed':r['seed'],'order':[v['case'] for v in r['rows']]} for r in samples]}
    dump(out/'results.json',compact)

def main():
    if len(sys.argv)!=2:
        raise SystemExit('Run from a clean pinned project root: python3 -B path/to/reproduce.py NEW_RESULT_DIR')
    require(platform.system()=='Linux' and Path('/dev/shm').stat().st_dev!=Path('/').stat().st_dev,
            'requires Linux with separate /dev/shm')
    require(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==HEAD,'wrong revision')
    require(not subprocess.check_output(['git','status','--porcelain']),'dirty checkout')
    out=Path(sys.argv[1]).resolve()
    require(not out.is_relative_to(Path.cwd()),'output must be outside checkout')
    out.mkdir(parents=True,exist_ok=False)
    raw=out/'raw'
    raw.mkdir()
    for title,fn in [('A+B',run_existing),('C',run_registries),('D',run_traces),('E',run_human)]:
        print(title,flush=True)
        fn(raw)
    compile_results(raw,out)
    require(not subprocess.check_output(['git','status','--porcelain']),'checkout changed')
    print('Completed. Compare stats.csv, results.json and raw SHA-256 with the published run.')

if __name__=='__main__':
    main()
