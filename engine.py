"""Tarot o' Mine: independent Python card engine."""
import secrets
import json
from datetime import datetime, timezone
from uuid import uuid4
from copy import deepcopy

MAJORS = 'The Fool|The Magician|The High Priestess|The Empress|The Emperor|The Hierophant|The Lovers|The Chariot|Strength|The Hermit|Wheel of Fortune|Justice|The Hanged Man|Death|Temperance|The Devil|The Tower|The Star|The Moon|The Sun|Judgement|The World'.split('|')
MINORS = [f'{r} of {s}' for s in ('Wands','Cups','Swords','Pentacles') for r in ['Ace',*map(str,range(2,11)),'Page','Knight','Queen','King']]
DECKS = {'Full Deck':MAJORS+MINORS,'Major Arcana':MAJORS,'Minor Arcana':MINORS}

def new_session(question, kind, count, reversals=False, random_pile=True):
    cards = DECKS[kind].copy()
    for i in range(len(cards)-1,0,-1):
        j=secrets.randbelow(i+1)
        cards[i],cards[j]=cards[j],cards[i]
    n=len(cards); m=max(6,count)
    if count<1 or 3*m>n: raise ValueError('Too many main cards for this deck.')
    a,b=secrets.choice([(a,b) for a in range(m,n-2*m+1) for b in range(a+m,n-m+1)])
    piles=[cards[:a],cards[a:b],cards[b:]]
    s=dict(id=str(uuid4()),created_utc=datetime.now(timezone.utc).isoformat(),deck=kind,reversals=reversals,piles=piles,pile_sizes=list(map(len,piles)),selected_pile=None,used_piles=[],remaining=[],questions=[],log=[],closed=False)
    add_question(s,question,count,initial=True)
    if random_pile: select_pile(s,secrets.randbelow(3))
    return s

def select_pile(s,i):
    if s['closed'] or s['selected_pile'] is not None or not 0<=i<3: raise ValueError('Cannot select this pile.')
    s['selected_pile']=i+1; s['used_piles']=[i+1]; s['remaining']=s['piles'][i].copy()
    s['log'].append(dict(action='select_pile',pile=i+1))

def pending(s): return sum(q['count']-len(q['cards']) for q in s['questions'])

def add_other_piles(s):
    if s['closed'] or s['selected_pile'] is None: raise ValueError('No active session.')
    unused=[i for i in range(1,4) if i not in s['used_piles']]
    for i in unused: s['remaining'].extend(s['piles'][i-1])
    s['used_piles'].extend(unused); s['log'].append(dict(action='add_piles',piles=unused))

def add_question(s,question,count,parent=None,initial=False):
    if s['closed'] or count<1: raise ValueError('Enter a valid card count.')
    if not initial and (s['selected_pile'] is None or pending(s) or count>len(s['remaining'])): raise ValueError('Finish pending cards and check the available cards.')
    s['questions'].append(dict(id=len(s['questions'])+1,question=question.strip(),count=count,parent=parent,cards=[]))

def draw(s):
    if s['closed'] or s['selected_pile'] is None or not s['remaining']: raise ValueError('No cards available.')
    return dict(card=s['remaining'].pop(0),orientation='Reversed' if s['reversals'] and secrets.randbelow(2) else 'Upright')

def draw_main(s,qid):
    q=s['questions'][qid-1]
    if len(q['cards'])>=q['count']: raise ValueError('All main cards have been revealed.')
    c=draw(s); c['clarifiers']=[]; q['cards'].append(c)
    s['log'].append(dict(action='main',question_id=qid,position=len(q['cards']),card=c['card'],orientation=c['orientation']))
    return c

def clarify(s,qid,pos,question=''):
    q=s['questions'][qid-1]
    if not 1<=pos<=len(q['cards']): raise ValueError('Select a revealed card.')
    if len(s['remaining'])<=pending(s): raise ValueError('Reserve the pending main cards.')
    c=draw(s)
    if question.strip(): c['question']=question.strip()
    q['cards'][pos-1]['clarifiers'].append(c)
    s['log'].append(dict(action='clarifier',question_id=qid,position=pos,**c))
    return c

def secure_shuffle(cards):
    cards = cards[:]
    for i in range(len(cards)-1, 0, -1):
        j = secrets.randbelow(i+1)
        cards[i], cards[j] = cards[j], cards[i]
    return cards


def quick_reading(kind, count, clarifiers, question=''):
    """The supplied script's sequential cut and second shuffle, with a variable spread."""
    if count < 1 or clarifiers < 0:
        raise ValueError('Invalid spread size.')
    cards = secure_shuffle(DECKS[kind])
    n = len(cards)
    m = max(6, count * (1 + clarifiers))
    if n < 3*m:
        raise ValueError('Not enough cards for three eligible piles.')
    cut1 = secrets.randbelow(n - 3*m + 1) + m
    cut2 = secrets.randbelow(n - cut1 - 2*m + 1) + m
    piles = [cards[:cut1], cards[cut1:cut1+cut2], cards[cut1+cut2:]]
    s = dict(id=str(uuid4()), created_utc=datetime.now(timezone.utc).isoformat(),
             deck=kind, reversals=False, piles=piles, pile_sizes=list(map(len,piles)),
             selected_pile=None, used_piles=[], remaining=[], questions=[], log=[],
             closed=False, mode='quick', clarifiers_per_card=clarifiers)
    add_question(s, question, count, initial=True)
    select_pile(s, secrets.randbelow(3))
    # The original script reshuffles the selected pile and pops from its end.
    # The existing draw() pops from the front, so reverse to match that order.
    s['remaining'] = secure_shuffle(s['remaining'])[::-1]
    s['log'].append(dict(action='reshuffle_selected_pile', pile=s['selected_pile']))
    for pos in range(1, count+1):
        draw_main(s, 1)
        for _ in range(clarifiers):
            clarify(s, 1, pos)
    return s


def question_title(q):
    return q['question'].strip()


def export_session(s):
    result=deepcopy({k:v for k,v in s.items() if k not in ('piles','remaining')})
    result['cards_remaining']=len(s['remaining'])
    result.setdefault('artwork_tradition', 'Rider–Waite–Smith')
    result['engine']='Python secrets + Fisher-Yates; draws without replacement'
    if s.get('mode') == 'quick':
        result['engine'] += '; sequential three-pile cut; selected pile reshuffled'
    result['reading_instructions']='Interpret only the drawn cards. Read main cards and their clarifiers together, integrate related questions, consider imagery of the selected artwork tradition, Golden Dawn correspondences, symbolism and tensions. Use rendered spread and relationship diagrams where supported, with concise prose. Do not invent cards or claim to know private thoughts or predict actual outcomes.'
    return result
