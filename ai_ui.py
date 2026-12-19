"""Streamlit UI for the independent, optional interpretation feature."""
import hmac
import streamlit as st
from ai_reading import project_reading, as_prompt, fingerprint, generate_reading

MAX_CALLS_PER_VISIT = 8


def configuration():
    try:
        cfg = st.secrets.get('tarot_ai', {})
        key = str(cfg.get('api_key', '')).strip()
        model = str(cfg.get('model', '')).strip()
        code = str(cfg.get('access_code', ''))
    except (FileNotFoundError, KeyError):
        return None
    if key and model and len(code) >= 24:
        return key, model, code
    return None


def render_ai(session):
    if not any(q['cards'] for q in session['questions']):
        return
    with st.container(border=True):
        st.subheader('AI interpretation', anchor=False)
        language = st.radio('Reading language', ['Spanish', 'English'],
                            horizontal=True, key='tarot_ai_language')
        if any(len(q['cards']) < q['count'] for q in session['questions']):
            st.caption('Only the revealed cards will be interpreted. Unrevealed cards are never sent.')
        payload = project_reading(session, language)
        prompt = as_prompt(payload)
        fp = fingerprint(payload)
        cache = st.session_state.setdefault('tarot_ai_results', {})
        st.caption('Interpretation is optional. Your cards never change.')
        cfg = configuration()
        if cfg is None:
            st.caption('Integrated AI is not configured. You can still use the ChatGPT option below.')
        else:
            api_key, model, code = cfg
            with st.form('tarot_ai_request', clear_on_submit=True):
                access_code = st.text_input('Private reading access code', type='password')
                st.caption('A request sends the revealed cards and question to OpenAI and may incur API charges.')
                submitted = st.form_submit_button('Interpret this spread', type='primary',
                                                   use_container_width=True)
            if submitted:
                if not hmac.compare_digest(access_code.encode(), code.encode()):
                    st.error('Access denied.')
                elif fp in cache:
                    st.info('The current reading is already available below.')
                elif st.session_state.get('tarot_ai_calls', 0) >= MAX_CALLS_PER_VISIT:
                    st.warning('Reading limit reached for this visit.')
                else:
                    # Count attempts before calling; never retry automatically.
                    st.session_state['tarot_ai_calls'] = st.session_state.get('tarot_ai_calls', 0) + 1
                    with st.spinner('Interpreting the revealed spread…'):
                        try:
                            cache[fp] = generate_reading(payload, api_key, model)
                        except Exception:
                            st.error('Interpretation unavailable. Check your API configuration or try again later. Your cards have not changed.')
        if fp in cache:
            st.markdown(cache[fp])
            st.download_button('Download interpretation', cache[fp],
                               file_name='tarot_interpretation.md', mime='text/markdown',
                               key=f'tarot_ai_download_{fp}')
        with st.expander('Read with ChatGPT instead'):
            st.caption('Copy the complete prompt, then open ChatGPT and paste it. No API key required for this option.')
            st.code(prompt, language=None)
            st.link_button('Open ChatGPT', 'https://chatgpt.com/', use_container_width=True)
