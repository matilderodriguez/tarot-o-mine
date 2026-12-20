"""Hermathena’s manual interpretation workflow."""
from html import escape

import streamlit as st

from ai_reading import as_prompt, comparison_prompt, project_reading
from reading_ui import copy_control, image


def render_ai(session):
    st.html('<div class="hermathena-brand"><h1>Hermathena</h1>'
            '<span>Symbolic<br>Inteliggenx</span></div>')
    first = next((spread['cards'][0] for spread in session['questions'] if spread['cards']), None)
    if first is None:
        return
    pair = [first, *first['clarifiers'][:1]]
    names = '<br>/ <br>'.join(escape(card['card']) for card in pair)
    st.html('<div class="hermathena-pair">' + ''.join(image(card, eager=True) for card in pair)
            + f'<p>{names}</p></div>')
    st.html('<div class="hermathena-intro"><h2>Read the revealed spread</h2>'
            '<p>Copy the prompt, then open ChatGPT and paste it into a new conversation.</p></div>')
    language = st.radio('Interpretation language', ['English', 'Spanish'],
                        horizontal=True, key='tarot_ai_language',
                        label_visibility='collapsed')
    payload = project_reading(session, language)
    with st.expander('Symbolic foundations · Book T'):
        for spread in payload['spreads']:
            for main in spread['cards']:
                for card in [main, *main['clarifiers']]:
                    st.text(f'{card["card"]} · Book T\n{card["golden_dawn"]["Golden Dawn"]}')
        st.caption(f'Data version {payload["symbolic_data_version"]}')
        st.markdown('[Book T transcription](https://tarot.recursive.eco/pages/book-t.html) · '
                    '[The Equinox, September 1912](https://archive.org/details/IAPSOP-equinox_v1_n8_1912_Sep)')
    prompt = as_prompt(payload)
    copy_control('Copy for ChatGPT', prompt, primary=True)
    st.link_button('Open ChatGPT', 'https://chatgpt.com/', width='stretch')
    with st.expander('Compare with additional context'):
        snapshot = st.session_state.get('context_snapshot')
        if not snapshot or snapshot['session_id'] != session['id']:
            st.caption('Save the original ChatGPT response for this visit before adding context.')
            with st.form('save_original'):
                original = st.text_area('Original ChatGPT response')
                if st.form_submit_button('Save original'):
                    if original.strip():
                        st.session_state.context_snapshot = dict(
                            session_id=session['id'], original=original,
                            prompt=prompt, language=language)
                        st.rerun()
                    st.error('Paste the original response first.')
        else:
            st.caption('The original response and its prompt are saved for this active reading.')
            st.text(snapshot['original'])
            context = st.text_area('Additional context')
            if context.strip():
                copy_control('Copy comparison prompt', comparison_prompt(snapshot, context))
