"""Presentation shared by the reading and manual interpretation screens."""
from html import escape
from hashlib import sha256
from base64 import b64encode
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from card_art import CARD_FILES, thoth_artwork_url
from golden_dawn import CORRESPONDENCES
from ai_reading import deck_display_name

COPY_HANDLER = """
function selectForManualCopy(box) {
    const status = box.querySelector('[role=status]');
    const fallback = box.querySelector('details');
    const field = box.querySelector('textarea');
    fallback.classList.add('is-visible');
    fallback.open = true;
    field.focus();
    field.select();
    field.setSelectionRange(0, field.value.length);
    status.textContent = 'Use your device’s Copy command on the selected text.';
}

async function writeClipboard(field) {
    if (navigator.clipboard?.writeText) {
        try {
            await navigator.clipboard.writeText(field.value);
            return true;
        } catch (_) {}
    }
    const box = field.closest('.copy-control');
    const fallback = box.querySelector('details');
    fallback.classList.add('is-visible');
    fallback.open = true;
    field.focus();
    field.select();
    field.setSelectionRange(0, field.value.length);
    try {
        if (document.execCommand('copy')) {
            fallback.open = false;
            fallback.classList.remove('is-visible');
            return true;
        }
    } catch (_) {}
    selectForManualCopy(box);
    return false;
}

async function copyFrom(box) {
    if (await writeClipboard(box.querySelector('textarea')))
        box.querySelector('[role=status]').textContent = 'Copied.';
}
"""

COPY_SCRIPT = """
<script>
(() => {
if (window.tarotCopyReady) return;
window.tarotCopyReady = true;
""" + COPY_HANDLER + """
document.addEventListener('click', (event) => {
    const button = event.target.closest('.copy-control:not(.copy-primary) button');
    if (button) copyFrom(button.closest('.copy-control'));
});
document.addEventListener('scroll', (event) => {
    if (!event.target.matches?.('.stMain')) return;
    const main = event.target;
    const toolbar = main.querySelector('.st-key-reading_controls');
    const counter = toolbar?.querySelector('.toolbar-position');
    if (!counter) return;
    const cutoff = toolbar.getBoundingClientRect().bottom + 1;
    const groups = Array.from(main.querySelectorAll('.mounted-group'));
    const current = groups.find(group => group.getBoundingClientRect().bottom > cutoff)
        ?? groups.at(-1);
    if (current) counter.textContent = current.dataset.counter;
}, true);
})();
</script>
"""

COPY_MARKUP = (
    '<div class="copy-control{style}"><button type="button">{label}'
    '<span aria-hidden="true" class="copy-icon">⧉</span></button>'
    '<span role="status" aria-live="polite"></span>'
    '<details class="copy-fallback"><summary>Copy manually</summary>'
    '<textarea readonly aria-label="{label} text">\n{value}</textarea>'
    '</details></div>'
)

CHATGPT_COPY = st.components.v2.component(
    'tarot_prompt_copy',
    html=COPY_MARKUP.format(style=' copy-primary', label='Copy &amp; Open ChatGPT', value='')
         + '<a class="chatgpt-fallback-link" href="https://chatgpt.com/" '
           'target="_blank" rel="noopener noreferrer" hidden>Open ChatGPT</a>',
    js=COPY_HANDLER + """
    export default function({data, parentElement, setTriggerValue}) {
        const box = parentElement.querySelector('.copy-primary');
        const field = box.querySelector('textarea');
        const status = box.querySelector('[role=status]');
        const link = parentElement.querySelector('.chatgpt-fallback-link');
        box.querySelector('button').firstChild.textContent = data.label || 'Copy & Open ChatGPT';
        if (field.value !== data.prompt) {
            field.value = data.prompt;
            status.textContent = '';
            const fallback = box.querySelector('details');
            fallback.classList.remove('is-visible');
            fallback.open = false;
            link.hidden = true;
        }

        box.querySelector('button').onclick = async () => {
            let chat;
            try {
                // Both operations must start in the original click for Safari.
                const copying = writeClipboard(field);
                if (data.open_chatgpt) chat = window.open('about:blank', '_blank');
                if (chat) chat.opener = null;
                const copied = await copying;
                if (!copied) throw new Error('Clipboard unavailable');
            } catch {
                if (chat && !chat.closed) chat.location.replace(link.href);
                selectForManualCopy(box);
                if (data.open_chatgpt) link.hidden = false;
                setTriggerValue('prepared', data);
                return;
            }

            status.textContent = data.open_chatgpt ? 'Copied. Paste the prompt in ChatGPT.' : 'Copied.';
            setTriggerValue('prepared', data);
            if (chat && !chat.closed) chat.location.replace(link.href);
            else if (data.open_chatgpt) link.hidden = false;
        };
    }
    """,
    isolate_styles=False,
)


def copy_control(label, value):
    CHATGPT_COPY(key='copy_' + sha256((label + '\\n' + value).encode('utf-8')).hexdigest()[:20], data=dict(label=label, prompt=value, open_chatgpt=False), on_prepared_change=lambda: None)


def copy_chatgpt_prompt(session_id, prompt, language):
    submitted = CHATGPT_COPY(
        key='chatgpt_prompt_copy_' + sha256((session_id + '\n' + prompt).encode('utf-8')).hexdigest()[:20],
        data=dict(session_id=session_id, prompt=prompt, language=language, open_chatgpt=True),
        on_prepared_change=lambda: None,
    ).prepared
    if (isinstance(submitted, dict) and submitted.get('session_id') == session_id
            and submitted.get('prompt') == prompt
            and submitted.get('language') == language):
        st.session_state.prepared_prompt = {
            'session_id': session_id, 'prompt': submitted['prompt'], 'language': submitted['language'],
        }


def display_name(card, tradition):
    return deck_display_name(card['card'], tradition)


VIEWER_SCRIPT = """
<script>
(() => {
 if(window.tarotViewerReady) return;
 window.tarotViewerReady=true;
 document.addEventListener('click', e => {
   const trigger=e.target.closest('.tarot-image-link');
   if(!trigger || e.defaultPrevented) return;
   const card=trigger.closest('.table-card');
   if(card && Number(card.dataset.suppress||0)>Date.now()) return;
   if(!HTMLDialogElement.prototype.showModal) return;
   e.preventDefault();
   const dialog=document.createElement('dialog');
   dialog.setAttribute('aria-label',trigger.querySelector('img').alt);
   dialog.style.cssText='position:fixed;inset:0;margin:auto;max-width:96vw;max-height:96dvh;padding:8px;background:#171410;color:#e4c28a;border:1px solid #c8a56a;border-radius:8px;overflow:auto;text-align:center';
   const close=document.createElement('button');
   close.textContent='Close ×';close.style.cssText='display:block;margin:0 auto 8px;padding:8px 18px';
   const img=trigger.querySelector('img').cloneNode();
   img.style.cssText='display:block;width:auto;height:auto;max-width:90vw;max-height:82dvh;object-fit:contain;margin:auto';
   dialog.append(close,img);document.body.append(dialog);
   close.onclick=()=>dialog.close();
   dialog.addEventListener('click',event=>{if(event.target===dialog)dialog.close();});
   dialog.addEventListener('close',()=>{dialog.remove();if(trigger.isConnected)trigger.focus();},{once:true});
   dialog.showModal();close.focus();
 });
})();
</script>
"""

def image(card, eager=False, tradition='Rider–Waite–Smith'):
    title = escape(display_name(card, tradition))
    filename = Path(CARD_FILES[card['card']]).stem + '.webp'
    if tradition == 'Thoth':
        asset = Path(__file__).resolve().parent / 'static' / 'thoth' / filename
        if asset.is_file():
            source = 'data:image/webp;base64,' + b64encode(asset.read_bytes()).decode('ascii')
            fallback = f'download="{escape(filename)}"'
        else:
            source = thoth_artwork_url(card['card'])
            fallback = 'target="_blank" rel="noopener noreferrer"'
    else:
        source = ('https://raw.githubusercontent.com/matilderodriguez/tarot-o-mine/'
                  '374b0a1d047b2585a7259e98340ae7fcfc174310/static/cards/' + quote(filename, safe=''))
        fallback = 'target="_blank" rel="noopener noreferrer"'
    return (f'<a class="tarot-image-link" href="{source}" {fallback} '
            f'aria-label="Open full image: {title}"><img src="{source}" alt="{title}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"></a>')


def card_group(card, position, total, show_position=True, tradition='Rider–Waite–Smith'):
    entries = [(card, 'Main'), *[(cl, 'Clarifier' if len(card['clarifiers']) == 1
                                 else f'Clarifier {i}')
                                for i, cl in enumerate(card['clarifiers'], 1)]]
    rows = []
    for start in range(0, len(entries), 2):
        pair = entries[start:start + 2]
        faces = ''.join(f'<div class="aperture">{image(c, eager=position == 1 and start == 0, tradition=tradition)}</div>'
                        for c, _ in pair)
        captions = ''
        for c, role in pair:
            title = escape(display_name(c, tradition))
            book_t = escape(CORRESPONDENCES[c['card']]['Golden Dawn'])
            note = f'<div class="clarifier-question">{escape(c["question"])}</div>' if c.get('question') else ''
            captions += (f'<div class="card-caption"><span>{role}</span><b>{title}</b>'
                         f'<small><abbr title="Golden Dawn Book T">Book T</abbr> · {book_t}</small>{note}</div>')
        rows.append(f'<div class="mount-row"><div class="apertures">{faces}</div>'
                    f'<div class="caption-rail">{captions}</div></div>')
    screws = ''.join('<i aria-hidden="true"></i>' for _ in range(4))
    counter = f'{position:02} / {total:02}'
    label = f'<div class="position">{counter}</div>' if show_position else ''
    st.html(f'<section class="mounted-group" data-counter="{counter}" aria-label="Main card {position} of {total}">'
            f'{label}<div class="carrier">{screws}{"".join(rows)}</div></section>' + VIEWER_SCRIPT, unsafe_allow_javascript=True)


def terminal_lines(session, spread):
    tradition = session.get('artwork_tradition', 'Rider–Waite–Smith')
    lines = [f'> Selected pile: {session["selected_pile"]}']
    if spread['question']:
        lines.append(f'> {spread["question"]}')
    if spread['parent']:
        lines.append(f'> Follow-up to spread {spread["parent"]}')
    lines.append('')
    for pos, card in enumerate(spread['cards'], 1):
        clarifiers = ' / '.join(display_name(cl, tradition) + (f' ({cl["question"]})' if cl.get('question') else '')
                                for cl in card['clarifiers'])
        lines.append(f'{pos:02}  {display_name(card, tradition)}' + (f'  /  {clarifiers}' if clarifiers else ''))
    left = spread['count'] - len(spread['cards'])
    if left:
        lines.append(f'\n> {left} main {"card" if left == 1 else "cards"} pending')
    return '\n'.join(lines)


def full_spread(session):
    """Compact overview of all revealed cards, retaining their relationships."""
    tradition = session.get('artwork_tradition', 'Rider–Waite–Smith')
    for spread in session['questions']:
        if not spread['cards']:
            continue
        groups = []
        for pos, main in enumerate(spread['cards'], 1):
            faces = []
            for index, card in enumerate([main, *main['clarifiers']]):
                role = 'Main' if index == 0 else f'Clarifier {index}'
                faces.append(f'<div class="panel-face"><small>{role}</small>{image(card, tradition=tradition)}'
                             f'<small>{escape(display_name(card, tradition))}</small></div>')
            grip = '<div class="panel-grip" aria-label="Drag column"><span aria-hidden="true">⠿</span></div>'
            groups.append(f'<section class="table-card table-panel" data-card="{pos}"><b>{pos:02}</b>{faces[0]}{grip}{"".join(faces[1:])}</section>')
        heading = spread["question"] or "Spread " + str(spread["id"])
        grid_style = "grid-template-columns:repeat(5,minmax(0,1fr))!important" if spread["count"] == 5 else ""
        markup = (f'<p>{escape(heading)}</p><p style="font-size:11px">TABLE v5 · HAPTIC EXP · Drag ⠿ to stack panels · tap artwork to enlarge</p><button type="button" class="table-reset">Reset layout</button>'
                '<style>.spread-overview{display:grid;grid-template-columns:repeat(auto-fit,minmax(85px,1fr));gap:8px}'
                '.spread-overview section{min-width:0;border:1px solid currentColor;padding:5px;text-align:center}'
                '.spread-overview img{width:100%;height:auto;display:block;margin:4px auto}'
                '.spread-overview small{display:block;font-size:10px;overflow-wrap:anywhere}'
                '.five-card-layout{grid-template-columns:repeat(5,minmax(0,1fr));align-items:start}.five-card-layout .panel-face small:last-child{min-height:3em;line-height:1.2}.five-card-layout .panel-grip{min-height:24px}.five-card-layout .panel-face img{aspect-ratio:0.58;object-fit:contain}@media(max-width:600px){.five-card-layout{grid-template-columns:repeat(5,minmax(0,1fr));gap:4px}.five-card-layout section{padding:2px}.five-card-layout small{font-size:9px}}'
                '.three-card-layout{grid-template-columns:repeat(3,minmax(0,1fr));align-items:start}'
                '.three-card-layout section{display:flex;flex-direction:column;align-items:stretch}'
                '.three-card-layout .panel-face:first-of-type{margin-bottom:4px}'
                '.three-card-layout section:nth-child(1) .panel-face:last-of-type{margin-top:8px}'
                '.three-card-layout section:nth-child(2) .panel-face:last-of-type{margin-top:30px}'
                '.three-card-layout section:nth-child(3) .panel-face:last-of-type{margin-top:16px}'
                '.panel-grip{touch-action:none;cursor:grab;min-height:44px;display:flex;align-items:center;justify-content:center;gap:5px;margin:0;border:0;border-radius:4px;font-size:10px;letter-spacing:1px;background:transparent}.panel-grip span{font-size:16px;opacity:.65}.table-panel.dragging .panel-grip{background:rgba(128,180,128,.35)}.table-panel{background:var(--background-color,#171410);border-radius:7px;box-shadow:0 3px 8px #0005;align-self:start}.table-panel.dragging{box-shadow:0 12px 24px #0008;will-change:transform}.spread-overview{position:relative;isolation:isolate;overflow:visible}.table-card{position:relative;touch-action:auto;user-select:none;cursor:grab;transition:filter .12s ease; -webkit-touch-callout:none}.table-card img{-webkit-user-drag:none;user-select:none;touch-action:none}.table-card a{touch-action:none;-webkit-touch-callout:none}.table-card.dragging{cursor:grabbing;filter:drop-shadow(0 12px 10px #000a) brightness(1.08);outline:1px solid #c8a56a;outline-offset:2px}'
                f'</style><div style="{grid_style}" class="spread-overview{" three-card-layout" if len(spread["cards"]) == 3 else " five-card-layout" if spread["count"] == 5 else ""}" data-board="{escape(session["id"])}-{spread["id"]}">' + ''.join(groups) + '</div>')
        SPREAD_TABLE(data={'markup': markup}, key=f'spread_table_{session["id"]}_{spread["id"]}')

TABLE_SCRIPT = """
<script>
(() => {
 if(window.tarotTableReady) return;
 window.tarotTableReady=true;
 let active=null, z=1;
 const layouts=new Map();
 function pulse(ms){try{if(typeof navigator.vibrate==='function')navigator.vibrate(ms);}catch{}}
 function touchPointer(t){return {target:t.target,pointerId:t.identifier,clientX:t.clientX,clientY:t.clientY,pointerType:'touch',button:0,preventDefault:()=>{}};}
 function constrain(card){
   const board=card.closest('.spread-overview');
   if(!board)return;
   const b=board.getBoundingClientRect(),r=card.getBoundingClientRect();
   if(!b.width || !r.width)return;
   const x=Number(card.dataset.dx||0),y=Number(card.dataset.dy||0);
   const dx=Math.max(b.left-r.right+x+32,Math.min(b.right-r.left+x-32,x));
   const dy=Math.max(b.top-r.top+y-80,Math.min(b.bottom-r.bottom+y+80,y));
   card.dataset.dx=dx;card.dataset.dy=dy;
   card.style.transform='translate('+dx+'px,'+dy+'px)';
 }
 window.addEventListener('resize',()=>document.querySelectorAll('.table-card[data-dx]').forEach(constrain));
 function restore(){
   document.querySelectorAll('.spread-overview[data-board]').forEach(board=>{
     const layout=layouts.get(board.dataset.board);
     if(!layout)return;
     board.querySelectorAll('.table-card').forEach(card=>{
       const p=layout.get(card.dataset.card);
       if(p && card.dataset.dx===undefined){
         card.dataset.dx=p.x;card.dataset.dy=p.y;
         card.style.transform='translate('+p.x+'px,'+p.y+'px)';
         card.style.zIndex=p.z;
         constrain(card);
       }
     });
   });
 }
 new MutationObserver(restore).observe(document.body,{childList:true,subtree:true});
 restore();
 function begin(e){
   const card=e.target.closest('.panel-grip')?.closest('.table-panel');
   if(!card || (e.pointerType === 'mouse' && e.button!==0) || active) return;
   card.style.zIndex=++z;
   active={card,id:e.pointerId,x:e.clientX,y:e.clientY,dx:Number(card.dataset.dx||0),dy:Number(card.dataset.dy||0),moved:false};
 }
 function move(e){
   if(!active || active.id!==e.pointerId) return;
   if(!active.card.isConnected){active=null;return;}
   const a=active, x=e.clientX-a.x,y=e.clientY-a.y;
   if(!a.moved && Math.hypot(x,y)<3) return;
   if(!a.moved){a.moved=true;if(e.pointerType!=='touch'){try{a.card.setPointerCapture(e.pointerId);}catch{}}a.card.classList.add('dragging');a.card.style.zIndex=++z;pulse(12);}
   const board=a.card.closest('.spread-overview').getBoundingClientRect();
   const rect=a.card.getBoundingClientRect();
   const oldX=Number(a.card.dataset.dx||0),oldY=Number(a.card.dataset.dy||0);
   const baseX=rect.left-oldX,baseY=rect.top-oldY;
   const dx=Math.max(board.left-baseX-rect.width+32,Math.min(board.right-baseX-32,a.dx+x));
   const dy=Math.max(board.top-baseY-80,Math.min(board.bottom-baseY-rect.height+80,a.dy+y));
   a.card.dataset.dx=dx;a.card.dataset.dy=dy;
   a.card.style.transform='translate3d('+dx+'px,'+dy+'px,0)';
   e.preventDefault();
 }
 function finish(e){
   if(!active || active.id!==e.pointerId) return;
   const a=active;active=null;a.card.classList.remove('dragging');
   if(a.moved){
     const board=a.card.closest('.spread-overview');
     if(board?.dataset.board){
       if(!layouts.has(board.dataset.board))layouts.set(board.dataset.board,new Map());
       layouts.get(board.dataset.board).set(a.card.dataset.card,{x:a.card.dataset.dx,y:a.card.dataset.dy,z:a.card.style.zIndex});
     }
     a.card.dataset.suppress=String(Date.now()+450);pulse(8);}
 }
 document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch')begin(e);});
 document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')move(e);},{passive:false});
 document.addEventListener('touchstart',e=>{if(e.touches.length===1 && e.target.closest('.panel-grip')){begin(touchPointer(e.changedTouches[0]));if(e.cancelable)e.preventDefault();}},{passive:false});
 document.addEventListener('touchmove',e=>{if(!active)return;for(const t of e.changedTouches){if(t.identifier===active.id){move(touchPointer(t));if(active?.moved && e.cancelable)e.preventDefault();}}},{passive:false});
 for(const type of ['touchend','touchcancel'])document.addEventListener(type,e=>{for(const t of e.changedTouches)finish(touchPointer(t));},{passive:true});
 document.addEventListener('pointerup',e=>{if(e.pointerType!=='touch')finish(e);});
 document.addEventListener('pointercancel',e=>{if(e.pointerType!=='touch')finish(e);});
 document.addEventListener('lostpointercapture',e=>{if(e.pointerType!=='touch')finish(e);});
 window.addEventListener('blur',()=>{if(active){active.card.classList.remove('dragging');active=null;}});
 document.addEventListener('dragstart',e=>{if(e.target.closest('.table-card'))e.preventDefault();});
 document.addEventListener('click',e=>{
   const card=e.target.closest('.table-card');
   if(card && Number(card.dataset.suppress||0)>Date.now()){e.preventDefault();e.stopImmediatePropagation();return;}
   if(e.target.closest('.table-reset')){
     let root=e.target.nextElementSibling;
     while(root && !root.matches('.spread-overview')) root=root.nextElementSibling;
     if(!root) return;
     layouts.delete(root.dataset.board);
     root.querySelectorAll('.table-card').forEach(c=>{c.style.transform='';c.style.zIndex='';delete c.dataset.dx;delete c.dataset.dy;});
   }
 },true);
})();
</script>
"""


SPREAD_TABLE = st.components.v2.component(
    'tarot_spread_table_v5_haptic',
    html='<div class="tarot-table-root"></div>',
    js="""export default function({data,parentElement}) {
      const root=parentElement.querySelector('.tarot-table-root');
      if(root.dataset.markup===data.markup)return;
      root.innerHTML=data.markup;root.dataset.markup=data.markup;
      let z=10;
      function pulse(){try{if(typeof navigator.vibrate==='function' && navigator.vibrate(12))return;const input=document.createElement('input');input.type='checkbox';input.setAttribute('switch','');input.tabIndex=-1;input.style.cssText='position:fixed;left:-100px;top:0;width:1px;height:1px;opacity:0;pointer-events:none';root.append(input);input.click();input.remove();}catch{}}
      for(const panel of root.querySelectorAll('.table-panel')){
        const grip=panel.querySelector('.panel-grip');
        let active=null,x=0,y=0;
        grip.style.touchAction='none';
        function start(cx,cy){active={cx,cy,x,y};panel.style.zIndex=++z;panel.classList.add('dragging');pulse();}
        function move(cx,cy){if(!active)return;x=active.x+cx-active.cx;y=active.y+cy-active.cy;panel.style.transform='translate3d('+x+'px,'+y+'px,0)';}
        function end(){if(active)pulse();active=null;panel.classList.remove('dragging');}
        grip.addEventListener('touchstart',e=>{e.preventDefault();e.stopPropagation();start(e.touches[0].clientX,e.touches[0].clientY);},{passive:false});
        grip.addEventListener('touchmove',e=>{e.preventDefault();e.stopPropagation();move(e.touches[0].clientX,e.touches[0].clientY);},{passive:false});
        grip.addEventListener('touchend',end);grip.addEventListener('touchcancel',end);
        grip.addEventListener('pointerdown',e=>{if(e.pointerType==='touch')return;e.preventDefault();grip.setPointerCapture(e.pointerId);start(e.clientX,e.clientY);});
        grip.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')move(e.clientX,e.clientY);});
        grip.addEventListener('pointerup',end);grip.addEventListener('pointercancel',end);
        root.querySelector('.table-reset').addEventListener('click',()=>{end();x=0;y=0;panel.style.transform='';panel.style.zIndex='';});
      }
      root.querySelectorAll('.tarot-image-link').forEach(link=>link.addEventListener('click',e=>{
        if(!HTMLDialogElement.prototype.showModal)return;
        e.preventDefault();e.stopPropagation();
        const d=document.createElement('dialog'),img=link.querySelector('img').cloneNode(),b=document.createElement('button');
        d.style.cssText='position:fixed;inset:0;margin:auto;max-width:96vw;max-height:96dvh;padding:8px;background:#171410;color:#e4c28a;border:1px solid #c8a56a;border-radius:8px;text-align:center';
        img.style.cssText='display:block;width:auto;height:auto;max-width:90vw;max-height:82dvh;object-fit:contain;margin:auto';
        b.textContent='Close ×';b.onclick=()=>d.close();d.append(b,img);document.body.append(d);d.addEventListener('close',()=>d.remove(),{once:true});d.addEventListener('click',ev=>{if(ev.target===d)d.close();});d.showModal();
      }));
    }""",
    isolate_styles=False,
)
