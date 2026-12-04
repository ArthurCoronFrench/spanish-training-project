# Español Diario — version complète (backend local)

FastAPI + SQLite, gratuit et 100 % local. LLM via Ollama, ou tout endpoint compatible OpenAI (vérifie les quotas gratuits actuels).

## Démarrage (Windows / PowerShell)
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    python -m scripts.seed
    uvicorn app.main:app --reload     # docs interactives : http://127.0.0.1:8000/docs
    pytest                            # tests du cœur (SRS, générateurs, correction)

## Modèles optionnels (gratuits)
- LLM (correction EE) : installer Ollama puis `ollama pull qwen2.5:3b` (ou un modèle plus gros si ton GPU le permet).
- EO : `pip install -r requirements-ml.txt` (faster-whisper, modèle `small`, CPU int8 ou GPU).
- CO : voix Piper es_ES (.onnx + .onnx.json) dans `models/`, chemin dans `PIPER_VOICE`.

## Feuille de route
1. Cœur : items, cartes, révisions, planificateur, correction côté serveur, sessions (ce dépôt).
2. Brancher la web app V1 sur l’API (remplacer localStorage), comptes simples pour tes proches : mettre `index.html` dans `static/`.
3. CE : textes libres (Wikinews, Tatoeba), niveau CECR, questions générées puis validées.
4. CO : audio Piper pré-généré, dictées, vitesse réglable, accents variés.
5. EE : correction LLM, erreurs réinjectées comme cartes (tags de règles).
6. EO : Whisper + score + shadowing ; ensuite FSRS et test de placement.

Statut : seuls les modules purs (SRS, générateurs, correction) sont couverts par des tests ; l’API et les modèles sont à valider chez toi.
