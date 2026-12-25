from itertools import combinations
from collections import defaultdict


def decan_invariants(nodes):
    """Compare adjacent decan pairs, retaining role and position differences."""
    pairs=defaultdict(list)
    for a,b in combinations(nodes,2):
        if (a['session'],a['question']) != (b['session'],b['question']):
            continue
        x,y=a['reference'],b['reference']
        if not x.get('Decan degrees') or not y.get('Decan degrees'):
            continue
        if x.get('Zodiac sign') != y.get('Zodiac sign'):
            continue
        if x['Decan degrees'][0] > y['Decan degrees'][0]:
            a,b=b,a
            x,y=y,x
        if x['Decan degrees'][1] != y['Decan degrees'][0]:
            continue
        if y.get('Pip number',0)-x.get('Pip number',0)!=1:
            continue
        key=(tuple(x['Decan degrees']),tuple(y['Decan degrees']),x.get('Element'))
        pairs[key].append((a,b))
    for key, candidates in sorted(pairs.items()):
        for (a,b),(c,d) in combinations(candidates,2):
            if a['reference']['Zodiac sign']==c['reference']['Zodiac sign']:
                continue
            def witness(x,y):
                return dict(cards=[x['id'],y['id']],paths=[x['path'],y['path']],
                            sign=x['reference']['Zodiac sign'],roles=[x['role'],y['role']],
                            positions=[x['position'],y['position']],
                            planets=[x['reference'].get('Direct planet'),y['reference'].get('Direct planet')])
            yield dict(kind='adjacent decan analogy',left=a['id'],right=c['id'],
                       evidence=[dict(attribute='Decan interval pattern',value=str(key),
                                      left=witness(a,b),right=witness(c,d),
                                      limitations='Shared interval and pip increment; roles and signs may differ. No temporal or astronomical inference.')])

def analyze(sessions):
    nodes={n['id']:n for s in sessions for n in s['nodes']}
    edges=[]; patterns=[]
    def edge(a,b,kind,evidence):
        edges.append(dict(source=a['id'],target=b['id'],kind=kind,evidence=evidence))
    for s in sessions:
        for g in s['groups']:
            for n in g[1:]: edge(g[0],n,'clarification',{'position':n['position'],'ordinal':n['ordinal']})
    for a,b in combinations(nodes.values(),2):
        shared=[]
        for k in sorted(a['fields'].keys() & b['fields'].keys()):
            x,y=a['fields'][k],b['fields'][k]
            if x['value']==y['value'] and x['version']==y['version']:
                shared.append(dict(attribute=k,left=x,right=y))
        if shared: edge(a,b,'recurrence',shared)
        planetary=[]
        roles=('major planet','decan planet','Traditional sign ruler')
        for ka in roles:
            for kb in roles:
                if ka==kb: continue
                va,vb=a['fields'].get(ka),b['fields'].get(kb)
                if va and vb and va['value']==vb['value'] and va['version']==vb['version']:
                    planetary.append(dict(attribute='Planet across attribution roles',value=va['value'],left_role=ka,right_role=kb,left=va,right=vb))
        if planetary:
            edge(a,b,'planetary cross-attribution',planetary)
        ea,eb=a['fields'].get('Element'),b['fields'].get('Element')
        if ea and eb and ea['version']==eb['version']:
            pair=frozenset((ea['value'],eb['value']))
            if pair in (frozenset(('Fire','Air')),frozenset(('Water','Earth'))):
                edge(a,b,'elemental complement',[dict(attribute='Element',left=ea,right=eb,rule='Fire–Air or Water–Earth; configured symbolic pairing, not semantic agreement')])
            elif pair in (frozenset(('Fire','Water')),frozenset(('Air','Earth'))):
                edge(a,b,'elemental opposition',[dict(attribute='Element',left=ea,right=eb,rule='Fire–Water or Air–Earth; configured symbolic pairing, not semantic contradiction')])
        if a['card']==b['card']: edge(a,b,'card identity',{'card':a['card']})
        if shared and a['role']!=b['role'] and (a['session'],a['question'],a['position'])!=(b['session'],b['question'],b['position']):
            edge(a,b,'cross-role recurrence',shared)
    groups=[g for s in sessions for g in s['groups']]
    for a,b in combinations(groups,2):
        if not a or not b: continue
        def signature(g):
            out=defaultdict(set)
            for n in g:
                for k,v in n['fields'].items(): out[(k,str(v['value']),v['version'])].add(n['role'])
            return out
        x,y=signature(a),signature(b)
        common=sorted(x.keys() & y.keys())
        swaps=[k for k in common if x[k]=={'main'} and y[k]=={'clarifier'} or x[k]=={'clarifier'} and y[k]=={'main'}]
        def witnesses(keys):
            return [dict(attribute=k[0],value=k[1],version=k[2],
                         left=[dict(id=n['id'],role=n['role'],path=n['path']) for n in a if k[0] in n['fields'] and str(n['fields'][k[0]]['value'])==k[1] and n['fields'][k[0]]['version']==k[2]],
                         right=[dict(id=n['id'],role=n['role'],path=n['path']) for n in b if k[0] in n['fields'] and str(n['fields'][k[0]]['value'])==k[1] and n['fields'][k[0]]['version']==k[2]]) for k in keys]
        forward=[k for k in swaps if x[k]=={'main'}]
        backward=[k for k in swaps if y[k]=={'main'}]
        if forward and backward:
            evidence=witnesses(forward+backward)
            patterns.append(dict(kind='reciprocal role exchange',left=a[0]['id'],right=b[0]['id'],evidence=evidence))
            edge(a[0],b[0],'reciprocal role exchange',evidence)
        # An analogy needs evidence in both structural roles, not just
        # shared attributes on isolated cards.
        aligned=[k for k in common if x[k]==y[k] and x[k] in ({'main'},{'clarifier'})]
        main_matches=[k for k in aligned if x[k]=={'main'}]
        clarifier_matches=[k for k in aligned if x[k]=={'clarifier'}]
        if main_matches and clarifier_matches:
            evidence=witnesses(main_matches+clarifier_matches)
            patterns.append(dict(kind='partial analogy',left=a[0]['id'],right=b[0]['id'],evidence=evidence))
            edge(a[0],b[0],'partial analogy',evidence)
        if swaps:
            patterns.append(dict(kind='role displacement',left=a[0]['id'],right=b[0]['id'],evidence=witnesses(swaps)))
            edge(a[0],b[0],'role displacement',witnesses(swaps))
    for pattern in decan_invariants(list(nodes.values())):
        patterns.append(pattern)
        edge(nodes[pattern['left']],nodes[pattern['right']],pattern['kind'],pattern['evidence'])
    return dict(nodes=list(nodes.values()),edges=edges,patterns=patterns)
