"""Hermathena’s manual interpretation workflow."""
from html import escape

import streamlit as st

from ai_reading import as_prompt, comparison_prompt, project_reading
from reading_ui import card_group, copy_chatgpt_prompt, copy_control
from user_guide import show_user_guide


FACSIMILE = ('https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/'
             'IAPSOP-equinox_v1_n8_1912_Sep.pdf')

CARD_FIELDS = (
    ('Book T printed key', 'Printed key'),
    ('Book T title table variant', 'Title-table variant'),
    ('Attribution', 'Printed attribution'),
    ('Hebrew letter', 'Hebrew letter'),
    ('Book T court role', 'Book T court role'),
    ('Elemental attribution', 'Court element'),
    ('Book T celestial region', 'Celestial region'),
    ('Decan', 'Decan'),
    ('Book T printed letter of the Name', 'Printed letter of the Name'),
)
CONVENTIONAL_FIELDS = (
    ('Tree of Life path', 'Tree of Life path'),
    ('Qabalistic attribution', 'Sephirah and world'),
    ('Traditional sign ruler', 'Traditional sign ruler'),
    ('Modality', 'Modality'),
    ('Traditional sign dignities', 'Sign dignities'),
)


def foundation_fields(data, labels):
    fields = []
    for key, label in labels:
        value = data.get(key)
        if isinstance(value, list):
            value = ', '.join(value)
        if value:
            fields.append(f'<dt>{escape(label)}</dt><dd>{escape(value)}</dd>')
    return fields


def render_foundations(payload):
    options = {}
    for spread in payload['spreads']:
        for main in spread['cards']:
            prefix = f'Spread {spread["number"]} · {main["position"]:02}'
            options[f'{prefix} Main · {main["card"]}'] = main
            for clarifier in main['clarifiers']:
                label = f'Clarifier {clarifier["clarifier_number"]} · {clarifier["card"]}'
                options[f'{prefix} {label}'] = clarifier
    selection = st.selectbox('Revealed card', tuple(options), key='foundation_card')
    card = options[selection]
    data = card['golden_dawn']

    printed = foundation_fields(data, CARD_FIELDS)
    if 'Decan' in data:
        printed += foundation_fields(data, (('Direct planet', 'Decan planet'),))
    span = data.get('Book T zodiac span')
    if span:
        limits = ' to '.join(f'{span[edge]["degree"]}° {span[edge]["sign"]}' for edge in ('start', 'end'))
        printed.append(f'<dt>Court span</dt><dd>{escape(limits)}</dd>')
    conventional = foundation_fields(data, CONVENTIONAL_FIELDS)
    st.html(f'<article class="foundation-card"><h3>{escape(card["card"])}</h3>'
            f'<p class="foundation-title">{escape(data["Golden Dawn"])}</p>'
            f'<dl>{"".join(printed)}</dl></article>')
    if conventional:
        st.html(f'<div class="foundation-card"><h4>Traditional correspondences</h4>'
                f'<dl>{"".join(conventional)}</dl></div>')
    if note := data.get('Source note'):
        st.caption(note)
    if 'Book T printed key' in data:
        printed_page, pdf_page = '150–152', 196
    elif 'Decan' in data:
        printed_page, pdf_page = '148–149', 194
    else:
        printed_page, pdf_page = '147–148', 193
    sources = [f'[Title table, pp. {printed_page}]({FACSIMILE}#page={pdf_page})']
    if 'Book T court role' in data:
        sources.append(f'[Court chapters]({FACSIMILE}#page=205)')
    if card['card'] == '10 of Wands':
        sources.append(f'[Printed variant, p. 188]({FACSIMILE}#page=234)')
    if 'Traditional sign ruler' in data:
        sources.append('[Tetrabiblos](https://www.gutenberg.org/files/70850/70850-h/70850-h.htm#CHAPTER_I_XX)')
    st.markdown(' · '.join(sources))
    st.caption(f'Data version {payload["symbolic_data_version"]}')


def render_ai(session, on_back, on_reset):
    st.html('<div class="hermathena-brand"><h1>Hermathena</h1>'
            '<span>Symbolic<br>Intelligence</span></div>')
    revealed_spreads = [spread for spread in session['questions'] if spread['cards']]
    if not revealed_spreads:
        return
    revealed_count = sum(1 + len(card['clarifiers'])
                         for spread in revealed_spreads for card in spread['cards'])
    card_label = 'card' if revealed_count == 1 else 'cards'
    st.html('<p class="hermathena-spread-count">'
            f'Current reading · {revealed_count} revealed {card_label}</p>')
    st.session_state.setdefault('tarot_ai_language',
                                st.session_state.get('interpretation_language', 'English'))
    language = st.radio('Interpretation language', ['English', 'Spanish'],
                        horizontal=True, key='tarot_ai_language',
                        label_visibility='collapsed')
    st.session_state.interpretation_language = language
    engine = st.radio('Intelligence engine', ['v2', 'v3'], format_func=lambda v: 'Visual Atlas v2' if v == 'v2' else 'Structural Intelligence v3', horizontal=True, key='hermathena_engine_widget', index=0 if st.session_state.get('hermathena_engine', 'v3') == 'v2' else 1)
    st.session_state.hermathena_engine = engine
    payload = project_reading(session, language, engine)
    prompt = as_prompt(payload)
    st.caption(payload['visual_protocol'] + ' · ' + payload['artwork_tradition'])
    copy_chatgpt_prompt(session['id'], prompt, language)
    with st.expander('Inspect export · ' + engine):
        st.code(prompt, language=None)
        st.download_button('Download visual reading prompt', prompt, file_name=f'hermathena-{engine}.txt', mime='text/plain')
    with st.container(key='hermathena_navigation', horizontal=True, vertical_alignment='center'):
        st.button('Back to reading', on_click=on_back)
        if st.button('User Guide', key='hermathena_guide'):
            show_user_guide()
        st.button('TAROT O’ MINE', key='brand', on_click=on_reset)
    if st.toggle('View Full Spread', key='hermathena_full_spread'):
        from reading_ui import full_spread

        full_spread(session)
    if engine == 'v3':
        with st.expander('Structural analysis'):
            if st.toggle('Show structural analysis', key='show_structural_analysis'):
                from hermathena.integrated import render_structural
                render_structural(payload)
    with st.expander('Symbolic foundations · Book T'):
        render_foundations(payload)
    with st.expander('Compare with additional context'):
        snapshot = st.session_state.get('context_snapshot')
        if not snapshot or snapshot['session_id'] != session['id']:
            prepared = st.session_state.get('prepared_prompt')
            if not prepared or prepared['session_id'] != session['id']:
                prepared = dict(session_id=session['id'], prompt=prompt, language=language)
            st.caption('Save the original ChatGPT response for this visit before adding context.')
            if prepared['prompt'] != prompt:
                st.caption('The comparison uses your last prepared prompt, which differs from the current spread or language.')
            with st.form('save_original'):
                original = st.text_area('Original ChatGPT response')
                if st.form_submit_button('Save original'):
                    if original.strip():
                        st.session_state.context_snapshot = dict(prepared, original=original)
                        st.rerun()
                    st.error('Paste the original response first.')
        else:
            st.caption('The original response and its prompt are saved for this active reading.')
            st.text(snapshot['original'])
            context = st.text_area('Additional context')
            if context.strip():
                copy_control('Copy comparison prompt', comparison_prompt(snapshot, context))

    with st.container(key='hermathena_spread'):
        for spread in revealed_spreads:
            if len(revealed_spreads) > 1:
                st.caption(f'Spread {spread["id"]}')
            if spread['question']:
                st.html(f'<p class="question-line">{escape(spread["question"])}</p>')
            for position, card in enumerate(spread['cards'], 1):
                card_group(card, position, spread['count'], tradition=session.get('artwork_tradition', 'Rider–Waite–Smith'))
