"""In-app instructions for the reading and interpretation workflows."""

import streamlit as st


GUIDES = {
    'English': """
**1. Draw a spread.** Write a question if you have one. In a quick spread,
**3+3** means three main cards and one clarifier for each. **5+10** means five
main cards and two clarifiers for each.

**2. Reveal your way.** In **Interactive Reading**, choose a deck and pile,
reveal the cards one by one, and use **Clarify** to add a card to a position.
Switch between **Text** and **Cards** to see the same draw.

**3. Explore with Hermathena.** It opens the same reading and displays every
revealed card. Each main card appears next to its clarifiers.

**4. Ask for an interpretation.** Choose English or Spanish and select
**Copy & Open ChatGPT**. Paste the prompt in ChatGPT and send it. The prompt includes
every revealed card in the current reading.

**5. Save or start over.** **Session export** downloads your revealed cards
and questions. Tap **Tarot o’ Mine** to start a new reading.
""",
    'Español': """
**1. Haz una tirada.** Escribe una pregunta si quieres. En las tiradas rápidas,
**3+3** son tres cartas principales y una aclaratoria para cada una. **5+10**
son cinco principales y dos aclaratorias para cada una.

**2. Revela a tu ritmo.** En **Interactive Reading**, elige una baraja y un
montón, revela las cartas una a una y usa **Clarify** para añadir una
aclaratoria. **Text** y **Cards** muestran la misma tirada.

**3. Explora con Hermathena.** Se abre la misma tirada con todas las cartas
reveladas. Cada carta principal aparece junto a sus aclaratorias.

**4. Pide una interpretación.** Elige inglés o español y pulsa **Copy & Open
ChatGPT**. Pega el prompt en ChatGPT y envíalo. Incluye todas las
cartas reveladas de la tirada que tienes abierta.

**5. Guarda o empieza otra tirada.** **Session export** descarga las cartas
reveladas y las preguntas. Toca **Tarot o’ Mine** para empezar una nueva tirada.
""",
}


@st.dialog('User Guide')
def show_user_guide():
    spanish = st.session_state.get('interpretation_language') == 'Spanish'
    language = st.radio('Guide language', tuple(GUIDES), index=int(spanish), horizontal=True)
    st.markdown(GUIDES[language])
    if st.button('Close guide' if language == 'English' else 'Cerrar guía'):
        st.rerun()
