"""Bilingual in-app guide for the actual reading workflows."""
import streamlit as st

GUIDES = {
'English': {
'Getting started & Quick Readings': """
Enter an optional question on the home screen. Leave it blank for an open reading.

| Preset | Deck | Cards |
|---|---|---|
| Major Arcana · 3+3 | 22 Major Arcana | 3 main + 3 clarifiers |
| Full Deck · 3+3 | All 78 cards | 3 main + 3 clarifiers |
| Full Deck · 5+10 | All 78 cards | 5 main + 10 clarifiers |

Quick readings automatically select a pile and reveal the complete spread. In 3+3 each main card has one clarifier; in 5+10 each has two. No fixed positional meanings are imposed.
""",
'Interactive Reading': """
1. Choose Full Deck (78), Major Arcana (22), or Minor Arcana (56).
2. Enter an optional question and select the number of main cards allowed by the deck.
3. Choose Random or Manual pile selection and press **Shuffle & Cut**. Manual selection lets you choose one of three piles.
4. Use **Reveal card** to reveal the next main card or **Reveal all** to reveal the remaining main cards.
5. Open **Clarify** beneath a revealed position to add a clarifier, optionally with its own question. Clarifiers belong to that main card, not to a new spread.

Cards are drawn upright without replacement. Available cards and reserved main cards limit further draws.
""",
'Follow-up readings': """
In Interactive Reading, **Ask a follow-up question** becomes available after all pending main cards are revealed, provided cards remain. Choose the related spread, enter a question and select the number of main cards. The original spread stays in the session.

**Need more cards? → Add remaining piles** makes unused piles available when you need more cards. It does not create a fresh deck.
""",
'Text, Cards & copying': """
**Text** displays the draw as a compact terminal transcript. **Cards** displays the same cards with historical Rider–Waite–Smith illustrations and Book T titles. Switching views does not intentionally draw new cards.

**View Full Spread** shows all revealed cards grouped by position. Tap any illustration to open its full artwork in a new browser tab.

**Copy reading** copies the textual record of the current session, including follow-up spreads. If automatic copying fails, use the manual copy option.
""",
'Hermathena & interpretation': """
Open **Hermathena** after revealing cards. Select English or Spanish, then **Copy & Open ChatGPT**. Paste the copied prompt into ChatGPT and send it.

Hermathena prepares an interpretation prompt with the revealed cards, their positions, clarifier relationships and symbolic metadata. The prompt requests concise visual analysis, diagrams where useful, and Book T foundations. It does not generate an interpretation itself or call a paid AI API.

**Symbolic foundations · Book T** lets you inspect individual revealed cards, historical titles, attributions, traditional correspondences and source links.

For a context-minimal reading, begin with a question without personal background. To compare later, open **Compare with additional context**, paste the original ChatGPT response and select **Save original**. Enter additional context, copy the comparison prompt and send it to ChatGPT. This preserves the original response for comparison during the active session.
""",
'Save, history & reset': """
**Session export** downloads the session as JSON, including questions and revealed cards. **Back to reading** returns from Hermathena without starting a new spread. Tap the **TAROT O’ MINE** logo to reset and start again. Previous revealed sessions can be downloaded from **History for this visit**. Export important sessions before leaving: visit history is not permanent cloud storage.
"""
},
'Español': {
'Inicio y tiradas rápidas': """
Escribe una pregunta opcional en la pantalla inicial. Déjala vacía para una lectura abierta.

| Modalidad | Baraja | Cartas |
|---|---|---|
| Major Arcana · 3+3 | 22 arcanos mayores | 3 principales + 3 aclaratorias |
| Full Deck · 3+3 | 78 cartas | 3 principales + 3 aclaratorias |
| Full Deck · 5+10 | 78 cartas | 5 principales + 10 aclaratorias |

Las tiradas rápidas seleccionan automáticamente un montón y revelan la tirada completa. En 3+3 hay una aclaratoria por principal; en 5+10 hay dos. No se asignan significados posicionales fijos.
""",
'Interactive Reading · Lectura interactiva': """
1. Elige Full Deck (78 cartas), Major Arcana (22 mayores) o Minor Arcana (56 menores).
2. Introduce una pregunta opcional y el número de cartas principales permitido por la baraja.
3. Elige Random (automático) o Manual y pulsa **Shuffle & Cut**. En modo manual puedes escoger uno de los tres montones.
4. Pulsa **Reveal card** para revelar la siguiente principal o **Reveal all** para revelar las pendientes.
5. Abre **Clarify** debajo de una posición revelada para añadir una aclaratoria, con una pregunta específica si lo deseas. La aclaratoria pertenece a esa carta principal.

Las cartas se extraen al derecho y sin reemplazo. Las cartas disponibles y las reservadas para posiciones pendientes limitan las extracciones adicionales.
""",
'Preguntas de seguimiento': """
En Interactive Reading, **Ask a follow-up question** aparece cuando no quedan principales pendientes y todavía hay cartas disponibles. Selecciona la tirada relacionada, escribe la nueva pregunta y elige el número de principales. La tirada original se conserva.

**Need more cards? → Add remaining piles** incorpora los montones que todavía no se han utilizado. No crea una baraja nueva.
""",
'Text, Cards y copia': """
**Text** muestra el registro de la tirada en formato terminal. **Cards** muestra las mismas cartas con ilustraciones históricas Rider–Waite–Smith y títulos de Book T. Cambiar de vista no debe generar una nueva extracción.

**View Full Spread** muestra todas las cartas reveladas agrupadas por posición. Pulsa cualquier ilustración para abrirla completa en otra pestaña.

**Copy reading** copia el registro textual de la sesión, incluidas las tiradas de seguimiento. Si falla la copia automática, utiliza la opción de copia manual.
""",
'Hermathena e interpretación': """
Abre **Hermathena** después de revelar cartas. Selecciona English o Spanish y pulsa **Copy & Open ChatGPT**. Pega el prompt copiado en ChatGPT y envíalo.

Hermathena prepara un prompt interpretativo con las cartas reveladas, sus posiciones, relaciones con las aclaratorias y datos simbólicos. El prompt solicita un análisis visual conciso, diagramas cuando aporten información y fundamentos de Book T. No genera la interpretación directamente ni realiza llamadas a una API de IA de pago.

**Symbolic foundations · Book T** permite consultar cada carta revelada, sus títulos históricos, atribuciones, correspondencias tradicionales y enlaces a fuentes.

Para una lectura con contexto mínimo, comienza con una pregunta sin antecedentes personales. Si después quieres comparar, abre **Compare with additional context**, pega la respuesta original de ChatGPT y pulsa **Save original**. Introduce el contexto adicional, copia el prompt de comparación y envíalo a ChatGPT. La respuesta inicial se conserva para comparar durante la sesión activa.
""",
'Exportación, historial y reinicio': """
**Session export** descarga la sesión en JSON, con preguntas y cartas reveladas. **Back to reading** regresa desde Hermathena sin iniciar otra tirada. Pulsa el logotipo **TAROT O’ MINE** para reiniciar. Puedes descargar sesiones anteriores desde **History for this visit**. Exporta las sesiones importantes antes de salir: el historial de la visita no es almacenamiento permanente en la nube.
"""
}
}

@st.dialog('User Guide')
def show_user_guide():
    spanish = st.session_state.get('interpretation_language') == 'Spanish'
    language = st.radio('Guide language', tuple(GUIDES), index=int(spanish), horizontal=True)
    for i, (heading, content) in enumerate(GUIDES[language].items()):
        with st.expander(heading, expanded=i == 0):
            st.markdown(content)
    if st.button('Close guide' if language == 'English' else 'Cerrar guía'):
        st.rerun()
