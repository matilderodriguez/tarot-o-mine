"""Tarot o’ Mine Streamlit console."""
import base64
import json
from html import escape
from pathlib import Path

import streamlit as st

from ai_ui import render_ai
from ai_reading import as_prompt, project_reading
from engine import (DECKS, add_other_piles, add_question, clarify, draw_main,
                    export_session, new_session, pending, quick_reading, select_pile)
# Streamlit reruns the entrypoint but may retain imported modules after deployment.
import importlib
import card_art
if not hasattr(card_art, 'thoth_artwork_url'):
    importlib.reload(card_art)
import reading_ui
if not hasattr(reading_ui, 'thoth_artwork_url'):
    importlib.reload(reading_ui)
from reading_ui import COPY_SCRIPT, card_group, copy_control, terminal_lines
from user_guide import show_user_guide

st.set_page_config(page_title='Tarot o’ Mine', page_icon='✦', layout='centered')
visuals = Path(__file__).parent / 'visuals'
theme = (visuals / 'theme.css').read_text(encoding='utf-8')
fonts = []
for family, filename in [('Anton', 'anton-Anton-Regular.ttf'),
                         ('Barlow Condensed', 'barlowcondensed-BarlowCondensed-SemiBold.ttf')]:
    data = base64.b64encode((visuals / 'fonts' / filename).read_bytes()).decode('ascii')
    fonts.append(f'@font-face{{font-family:"{family}";src:url(data:font/ttf;base64,{data});font-display:swap}}')
st.html(f'<style>{"".join(fonts)}{theme}</style>')
with st.container(key='clipboard_script'):
    st.html(COPY_SCRIPT, unsafe_allow_javascript=True)

state = st.session_state
state.setdefault('reading', None)
state.setdefault('history', [])
state.setdefault('screen', 'home')
state.setdefault('reading_view', 'Text')
state.setdefault('artwork_tradition', 'Rider–Waite–Smith')

def remember_deck():
    state.artwork_tradition = state.deck_selector


def go(screen):
    state.screen = screen


def start_interactive_setup():
    state.setup_question = state.get('question', '')
    go('setup')


def archive():
    previous = state.reading
    if previous and not previous['closed'] and any(q['cards'] for q in previous['questions']):
        previous['closed'] = True
        state.history.append(export_session(previous))


def reset():
    archive()
    state.reading = None
    state.screen = 'home'
    for key in ('question', 'setup_question', 'view', 'reading_view', 'quick_error', 'context_snapshot', 'prepared_prompt'):
        state.pop(key, None)


def set_view():
    state.reading_view = state.view or 'Text'


def start_quick(kind, count, clarifiers):
    try:
        fresh = quick_reading(kind, count, clarifiers, state.get('question', ''))
    except ValueError as exc:
        state.quick_error = str(exc)
        return
    archive()
    fresh['artwork_tradition'] = state.artwork_tradition
    state.reading = fresh
    state.reading_view = 'Text'
    state.pop('view', None)
    go('reading')


def action(fn, *args):
    try:
        fn(*args)
    except ValueError as exc:
        st.error(str(exc))
    else:
        st.rerun()



def reading_masthead():
    with st.container(key='masthead'):
        brand, views = st.columns([1.13, 1], vertical_alignment='center')
        with brand:
            st.button('TAROT O’ MINE', key='brand', on_click=reset)
        with views:
            st.segmented_control('Reading view', ['Text', 'Cards'], key='view',
                                 default=state.reading_view,
                                 selection_mode='single', label_visibility='collapsed',
                                 on_change=set_view, required=True)


s = state.reading
screen = state.screen
if s is not None and screen in ('home', 'setup'):
    screen = 'reading'
if screen in ('home', 'setup') or (screen == 'reading' and s['selected_pile'] is None):
    with st.container(key='masthead'):
        key = 'brand_home' if screen == 'home' else 'brand'
        st.button('TAROT O’ MINE', key=key, on_click=reset)

if screen == 'home':
    st.radio('Choose deck', ['Rider–Waite–Smith', 'Thoth'], key='deck_selector', index=0 if state.artwork_tradition == 'Rider–Waite–Smith' else 1, horizontal=True, on_change=remember_deck)
    if state.artwork_tradition == 'Thoth':
        st.caption('Thoth artwork · Local images or external collection.')
    st.text_input('Question (optional)', placeholder='Question (optional)', key='question',
                  label_visibility='collapsed')
    with st.container(key='quick_choices'):
        for label, key, kind, count, clarifiers in (
            ('Major Arcana · 3+3', 'quick_major', 'Major Arcana', 3, 1),
            ('Full Deck · 3+3', 'quick_full', 'Full Deck', 3, 1),
            ('Full Deck · 5+10', 'quick_five', 'Full Deck', 5, 2),
        ):
            st.button(label, key=key, width='stretch', on_click=start_quick,
                      args=(kind, count, clarifiers))
    if error := state.pop('quick_error', None):
        st.error(error)
    with st.container(key='interactive_entry'):
        st.button('Interactive Reading', on_click=start_interactive_setup)
    if st.button('User Guide', key='home_guide'):
        show_user_guide()
elif screen == 'setup':
    st.subheader('Interactive Reading', anchor=False)
    kind = st.radio('Deck', list(DECKS), horizontal=True)
    with st.form('interactive_setup', border=False):
        question = st.text_area('Question (optional)', key='setup_question')
        count = st.slider('Main cards', 1, min(10, len(DECKS[kind]) // 3), 3)
        mode = st.radio('Pile selection', ['Random', 'Manual'], horizontal=True)
        submitted = st.form_submit_button('Shuffle & Cut', type='primary', width='stretch')
    if submitted:
        try:
            state.reading = new_session(question, kind, count, False, mode == 'Random')
            state.reading['artwork_tradition'] = state.artwork_tradition
        except ValueError as exc:
            st.error(str(exc))
        else:
            state.reading_view = 'Text'
            state.pop('view', None)
            go('reading')
            st.rerun()
elif s['selected_pile'] is None:
    st.subheader('Choose a pile', anchor=False)
    for i, size in enumerate(s['pile_sizes']):
        if st.button(f'Pile {i+1} · {size} cards', key=f'pile{i}', width='stretch'):
            action(select_pile, s, i)
elif screen == 'hermathena':
    render_ai(s, on_back=lambda: go('reading'), on_reset=reset)
else:
    quick = s.get('mode') == 'quick'
    illustrated = state.reading_view == 'Cards'
    first_revealed = next((q for q in s['questions'] if q['cards']), None)
    revealed = first_revealed is not None
    outputs = [terminal_lines(s, q) for q in s['questions']]
    inline_position = illustrated and first_revealed is not None
    with st.container(key='reading_controls'):
        reading_masthead()
        if revealed:
            with st.container(key='reading_tools', horizontal=True, vertical_alignment='center'):
                copy_control('Copy cards', '\n\n'.join(outputs))
                if inline_position:
                    st.html(f'<span class="toolbar-position">01 / {first_revealed["count"]:02}</span>')
            st.button('Open Hermathena', on_click=go, args=('hermathena',), key='open_hermathena_primary', type='primary', width='stretch')
    if revealed:
        engine = st.radio('Intelligence engine', ['v2', 'v3'], format_func=lambda v: 'Visual Atlas v2' if v == 'v2' else 'Structural Intelligence v3', horizontal=True, key='reading_engine_widget', index=0 if state.get('hermathena_engine', 'v2') == 'v2' else 1)
        state.hermathena_engine = engine
        st.caption(('VISUAL ATLAS v2' if engine == 'v2' else 'STRUCTURAL INTELLIGENCE v3') + ' · ' + s.get('artwork_tradition', 'Rider–Waite–Smith'))
        language = state.get('interpretation_language', 'English')
        with st.container(key='reading_prompt_copy'):
            copy_control('Copy analysis prompt', as_prompt(project_reading(s, language, engine)))
        st.html('''<style>.st-key-reading_tools button,.st-key-reading_prompt_copy button{font-size:14px!important;font-family:inherit!important;letter-spacing:0!important;min-height:36px!important;padding:6px 12px!important;clip-path:none!important;width:auto!important;line-height:1.3!important}.st-key-open_hermathena_primary button{min-height:44px!important;font-size:18px!important;letter-spacing:1px!important}</style>''')
        if st.toggle('View Full Spread', key='show_full_spread'):
            from reading_ui import full_spread

            full_spread(s)
    if not quick:
        st.caption(f'Pile {s["selected_pile"]} · {len(s["remaining"]) - pending(s)} unreserved cards')
    for q, output in zip(s['questions'], outputs):
        qid = q['id']
        left = q['count'] - len(q['cards'])
        if illustrated:
            if q['question']:
                st.html(f'<p class="question-line">{escape(q["question"])}</p>')
            if q['parent']:
                st.caption(f'Follow-up to spread {q["parent"]}')
        else:
            st.html(f'<pre class="terminal">{escape(output)}</pre>')
        if left and not s['closed']:
            a, b = st.columns(2)
            if a.button(f'Reveal card {len(q["cards"])+1}', key=f'main{qid}', type='primary',
                        disabled=not s['remaining'], width='stretch'):
                action(draw_main, s, qid)
            if b.button(f'Reveal all {left}', key=f'all{qid}', disabled=len(s['remaining']) < left,
                        width='stretch'):
                for _ in range(left):
                    draw_main(s, qid)
                st.rerun()
        for pos, card in enumerate(q['cards'], 1):
            if illustrated:
                show_position = not (inline_position and q is first_revealed and pos == 1)
                card_group(card, pos, q['count'], show_position=show_position, tradition=s.get('artwork_tradition', 'Rider–Waite–Smith'))
            if not quick and not s['closed']:
                with st.expander(f'Clarify {pos:02} · {card["card"]}'):
                    with st.form(f'clarifier-{qid}-{pos}', clear_on_submit=True, border=False):
                        note = st.text_input('Clarifier question (optional)')
                        submitted = st.form_submit_button(
                            'Add clarifier', width='stretch',
                            disabled=len(s['remaining']) <= pending(s),
                        )
                    if submitted:
                        action(clarify, s, qid, pos, note)
    if not quick and not s['closed']:
        if len(s['used_piles']) < 3:
            with st.expander('Need more cards?'):
                if st.button('Add remaining piles'):
                    action(add_other_piles, s)
        if s['remaining'] and not pending(s):
            with st.expander('Ask a follow-up question'):
                with st.form('followup', clear_on_submit=True):
                    parent = st.selectbox('Related to', [q['id'] for q in s['questions']],
                                          format_func=lambda i: s['questions'][i-1]['question'] or f'Spread {i}')
                    question = st.text_area('Follow-up question (optional)')
                    count = st.number_input('Main cards', 1, min(10, len(s['remaining'])),
                                            min(3, len(s['remaining'])), step=1)
                    if st.form_submit_button('Add question'):
                        action(add_question, s, question, count, parent)
    if revealed:
        with st.expander('Session export'):
            st.download_button('Download session JSON', json.dumps(export_session(s), ensure_ascii=False, indent=2),
                               file_name=f'tarot_{s["id"][:8]}.json', mime='application/json')
            if s.get('artwork_tradition') == 'Thoth':
                st.caption('Thoth Tarot · Aleister Crowley and Frieda Harris. External images: https://www.crowleythoth.org/')
            else:
                st.caption('Card artwork by Pamela Colman Smith, Rider–Waite–Smith (1909–1910). '
                           '[Historical scans on Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC)).')

if state.history and screen != 'hermathena':
    with st.expander('History for this visit'):
        for h in reversed(state.history):
            title = h['questions'][0]['question']
            label = ' · '.join(filter(None, (title, h['created_utc'][:16].replace('T', ' '))))
            st.download_button(label, json.dumps(h, indent=2, ensure_ascii=False),
                               file_name=f'tarot_{h["id"][:8]}.json', mime='application/json',
                               key=f'hist{h["id"]}')
