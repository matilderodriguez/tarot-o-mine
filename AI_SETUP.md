# Optional AI interpretation

The card engine and all existing reading modes remain independent of AI. The
new interpretation panel sends only revealed cards, their orientations,
clarifier relationships, questions and Book T correspondences, after an explicit
request. The interpretation stays in the current Streamlit visit and can be
downloaded. Changing cards, a question or language makes the previous result
inapplicable and offers a new request.

## Preview without spending money

Run locally with the existing visual assets:
```sh
pip install -r requirements.txt
streamlit run app.py
```
Without secrets configured, card selection, display and JSON export still work.
In the AI interpretation panel, copy the enhanced prompt and open ChatGPT
manually. This option does not call the API.

## Enable integrated AI privately

In a **separate test deployment** of this branch, configure Streamlit secrets
through the deployment's private settings (or an untracked .streamlit/secrets.toml
for local development). Do not commit credentials to GitHub. Use a separate,
restricted OpenAI project key and choose a model available to that API project.

```toml
[tarot_ai]
api_key = "YOUR_OPENAI_PROJECT_KEY"
model = "YOUR_ENABLED_MODEL_ID"
access_code = "YOUR_RANDOM_PRIVATE_ACCESS_CODE"
```

Generate a high-entropy access code, for example locally with
`python -c "import secrets; print(secrets.token_urlsafe(32))"`.
The paid option stays disabled unless all three values are present and the code
is at least 24 characters. Do not share the access code publicly. Enter it in the
reading form only when requesting an interpretation. The browser never receives
the OpenAI API key; it remains a server-side secret.

The API is billed separately from ChatGPT Plus. Set project spending alerts
and monitor usage before enabling it. The app allows eight API attempts per
Streamlit visit, limits each response to 3,500 output tokens, and disables
automatic retries. These are safeguards, not a global spending cap. The
access-code check is a minimal owner-only preview guard, not a full public
authentication or rate-limiting system. For public access, implement proper
identity and server-side quotas before enabling the API.

No personal profile, unseen cards, pile order, session UUID or draw log is sent.
Questions may still contain sensitive information; users should decide whether
to send them. The request uses store=false; this does not guarantee zero
provider retention. Readings are symbolic interpretations, not factual
predictions.

## Offline checks

```sh
python -m unittest discover -s tests -v
```
Tests use a mocked API client. No real API key or billable request is needed.
