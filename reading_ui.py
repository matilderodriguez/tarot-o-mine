"""Presentation shared by the reading and manual interpretation screens."""
from html import escape
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from card_art import CARD_FILES
from golden_dawn import CORRESPONDENCES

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

async function copyFrom(box) {
    try {
        await navigator.clipboard.writeText(box.querySelector('textarea').value);
        box.querySelector('[role=status]').textContent = 'Copied.';
    } catch {
        selectForManualCopy(box);
    }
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
                const copying = navigator.clipboard.writeText(field.value);
                chat = window.open('about:blank', '_blank');
                if (chat) chat.opener = null;
                await copying;
            } catch {
                chat?.close();
                selectForManualCopy(box);
                link.hidden = false;
                setTriggerValue('prepared', data);
                return;
            }

            status.textContent = 'Copied. Paste the prompt in ChatGPT.';
            setTriggerValue('prepared', data);
            if (chat && !chat.closed) chat.location.replace(link.href);
            else link.hidden = false;
        };
    }
    """,
    isolate_styles=False,
)


def copy_control(label, value):
    st.html(COPY_MARKUP.format(style='', label=escape(label), value=escape(value)))


def copy_chatgpt_prompt(session_id, prompt, language):
    submitted = CHATGPT_COPY(
        key='chatgpt_prompt_copy',
        data=dict(session_id=session_id, prompt=prompt, language=language),
        on_prepared_change=lambda: None,
    ).prepared
    if (isinstance(submitted, dict) and submitted.get('session_id') == session_id
            and isinstance(submitted.get('prompt'), str)
            and submitted.get('language') in ('English', 'Spanish')):
        st.session_state.prepared_prompt = {
            'session_id': session_id, 'prompt': submitted['prompt'], 'language': submitted['language'],
        }


def display_name(card, tradition):
    name = card['card']
    if tradition != 'Thoth':
        return name
    majors = {'The Magician': 'The Magus', 'The High Priestess': 'The Priestess',
              'Strength': 'Lust', 'Justice': 'Adjustment', 'Temperance': 'Art',
              'Wheel of Fortune': 'Fortune', 'Judgement': 'The Aeon', 'The World': 'The Universe'}
    if ' of ' in name:
        rank, suit = name.split(' of ', 1)
        rank = {'Page': 'Princess', 'Knight': 'Prince', 'King': 'Knight'}.get(rank, rank)
        return f'{rank} of {"Disks" if suit == "Pentacles" else suit}'
    return majors.get(name, name)


def image(card, eager=False, tradition='Rider–Waite–Smith'):
    if tradition == 'Thoth':
        return f'<div style="padding:16px 4px;min-height:90px;border:1px solid currentColor;text-align:center">{escape(display_name(card, tradition))}<br><small>Thoth · symbolic reference</small></div>'
    title = escape(card['card'])
    filename = quote(Path(CARD_FILES[card['card']]).stem + '.webp', safe='')
    # Use the repository's bundled assets via a stable HTTPS URL, avoiding
    # Streamlit's static path routing and large rerun payloads.
    source = ('https://raw.githubusercontent.com/matilderodriguez/tarot-o-mine/'
              '374b0a1d047b2585a7259e98340ae7fcfc174310/static/cards/' + filename)
    return (f'<a href="{source}" target="_blank" rel="noopener noreferrer" '
            f'aria-label="Open full image: {title}"><img src="{source}" alt="{title}" '
            'loading="eager" decoding="async"></a>')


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
            f'{label}<div class="carrier">{screws}{"".join(rows)}</div></section>')


def terminal_lines(session, spread):
    lines = [f'> Selected pile: {session["selected_pile"]}']
    if spread['question']:
        lines.append(f'> {spread["question"]}')
    if spread['parent']:
        lines.append(f'> Follow-up to spread {spread["parent"]}')
    lines.append('')
    for pos, card in enumerate(spread['cards'], 1):
        clarifiers = ' / '.join(cl['card'] + (f' ({cl["question"]})' if cl.get('question') else '')
                                for cl in card['clarifiers'])
        lines.append(f'{pos:02}  {card["card"]}' + (f'  /  {clarifiers}' if clarifiers else ''))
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
                faces.append(f'<div><small>{role}</small>{image(card, tradition=tradition)}'
                             f'<small>{escape(display_name(card, tradition))}</small></div>')
            groups.append(f'<section><b>{pos:02}</b>{"".join(faces)}</section>')
        heading = spread["question"] or "Spread " + str(spread["id"])
        st.html(f'<p>{escape(heading)}</p>'
                '<style>.spread-overview{display:grid;grid-template-columns:repeat(auto-fit,minmax(85px,1fr));gap:8px}'
                '.spread-overview section{min-width:0;border:1px solid currentColor;padding:5px;text-align:center}'
                '.spread-overview img{width:100%;height:auto;display:block;margin:4px auto}'
                '.spread-overview small{display:block;font-size:10px;overflow-wrap:anywhere}'
                '</style><div class="spread-overview">' + ''.join(groups) + '</div>')
