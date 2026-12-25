import json, hashlib
from golden_dawn import SYMBOLIC_VERSION

def load(text, reference):
    if 'Revealed spread data (JSON):' in text:
        text=text.split('Revealed spread data (JSON):',1)[1]
    raw=json.loads(text)
    projected='spreads' in raw
    key='spreads' if projected else 'questions'
    tradition=raw.get('artwork_tradition','Rider–Waite–Smith')
    if tradition not in ('Rider–Waite–Smith','Thoth'): raise ValueError('Unknown tradition')
    def identity(card):
        return [card['card'],card['orientation'],card.get('question') or '']
    canonical=[]
    for q in raw[key]:
        if not q['cards']: continue
        canonical.append([q['number' if projected else 'id'],q.get('question',''),q.get('related_to' if projected else 'parent'),[[c['position'] if projected else i+1,identity(c),[identity(cl) for cl in c['clarifiers']]] for i,c in enumerate(q['cards'])]])
    sid=hashlib.sha256(json.dumps([tradition,canonical],sort_keys=True).encode()).hexdigest()[:24]
    nodes=[]; groups=[]; seen=set(); warnings=[]
    for qi,q in enumerate(raw[key]):
        qid=q['number' if projected else 'id']
        if qid in seen: raise ValueError('Duplicate question ID')
        seen.add(qid); positions=set()
        for pi,c in enumerate(q['cards']):
            pos=c['position'] if projected else pi+1
            if pos in positions: raise ValueError('Duplicate position')
            positions.add(pos); group=[]
            for ci,card in enumerate([c,*c['clarifiers']]):
                name=card['card']; path=f'/{key}/{qi}/cards/{pi}'+(f'/clarifiers/{ci-1}' if ci else '')
                if card['orientation']!='Upright': raise ValueError('Input outside upright-only contract')
                if projected and ci and card['clarifier_number']!=ci: raise ValueError('Clarifier order mismatch')
                if name not in reference: raise ValueError('Unknown card: '+name)
                data=reference[name]; supplied=card.get('golden_dawn')
                if supplied is not None and supplied!=data: warnings.append(path+': supplied metadata differs from reference')
                fields={}
                for field in ('Direct planet','Traditional sign ruler','Zodiac sign','Element','Pip number','Modality','Sephirah','World','Court subelement','Hebrew letter'):
                    if field in data and data[field] is not None and data[field] != '':
                        kind=('decan planet' if 'Decan' in data else 'major planet') if field=='Direct planet' else field
                        fields[kind]={'value':data[field],'field':field,'source':'golden_dawn.py','version':SYMBOLIC_VERSION}
                overlay = {}
                if tradition == 'Thoth' and name in ('The Emperor','The Star'):
                    overlay = {'Hebrew letter': 'Tzaddi' if name == 'The Emperor' else 'Heh', 'source': 'Crowley, The Book of Thoth (1944)', 'status': 'separate tradition overlay'}
                node=dict(thoth_reference=overlay,id=f'{sid}:{qid}:{pos}:{ci}',session=sid,question=qid,question_text=q.get('question',''),related_to=q.get('related_to' if projected else 'parent'),clarifier_question=card.get('question') if ci else None,position=pos,role='clarifier' if ci else 'main',ordinal=ci,card=name,orientation=card['orientation'],path=path,fields=fields,tradition=tradition,reference=data)
                if overlay:
                    node['fields']['Thoth Hebrew letter']={'value':overlay['Hebrew letter'],'field':'Hebrew letter','source':overlay['source'],'version':'Thoth 1944 overlay'}
                nodes.append(node); group.append(node)
            groups.append(group)
    if tradition=='Thoth': warnings.append('Book T historical layer only; Thoth-specific artwork and court mappings not verified.')
    return dict(id=sid,raw=raw,nodes=nodes,groups=groups,warnings=warnings)
