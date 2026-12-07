# Español Diario

**FR —** Application d’entraînement quotidien à l’espagnol (Espagne), gratuite et locale : jeux courts, mémoire des exercices passés et entraînement des quatre compétences (CE, CO, EE, EO). Backend FastAPI + SQLite, client web sans étape de build, modèles ML/DL exécutés sur un PC portable.

**EN —** A daily Spanish (Spain) learning application, **free and local: short exercises, memory of previous mistakes and practice across all four language skills (reading, listening, writing and speaking). FastAPI + SQLite backend, web client with no build step, and ML/DL models running locally on a laptop.

## Fonctionnalités / Features

| Compétence / Skill | Description (FR) | Description (EN) | Tech |
|---|---|---|---|
| Mémoire / Memory | Répétition espacée (SM-2-lite) ; une erreur revient dès la session suivante. | Spaced repetition (SM-2-lite); mistakes are reviewed again in the next session. | `app/srs.py` |
| Vocabulaire, grammaire, conjugaison / Vocabulary, grammar, conjugation | Vocabulaire par thèmes, ser/estar, por/para, indicatif/subjonctif, ordre des mots ; subjonctif présent généré par règles. | Thematic vocabulary, ser/estar, por/para, indicative/subjunctive, word order; present subjunctive forms generated using explicit rules. | `app/generators.py` |
| **CE : lecture / Reading** | Textes courts et questions à choix multiple. | Short texts and multiple-choice comprehension questions. | `static/ce.js`, `scripts/make_reading.py` |
| **CO : écoute / Listening** | Dictées lues par un TTS local, avec vitesse réglable. | Dictations read aloud by a local TTS engine, with adjustable speed. | Piper, `static/co.js` |
| **EE : écriture / Writing** | Correction par LLM local ; chaque erreur devient une carte de révision. | Writing corrections using a local LLM; every mistake becomes a revision card. | Ollama, `app/llm.py` |
| **EO : oral / Speaking** | Shadowing : tu répètes, Whisper transcrit et un score mot à mot est calculé. | Shadowing: repeat a sentence, Whisper transcribes it, and a word-by-word score is calculated. | faster-whisper, `static/eo.js` |
| Motivation | XP, niveaux, série quotidienne, courbe sur 14 jours, points faibles. | XP, levels, daily streaks, 14-day progress chart and identified weak points. | `/api/stats` |
| Confort / User experience | Aide disponible en anglais ou en français, barre d'accents et fiche d'expressions utiles. | Help available in English or French, accent character toolbar and useful expressions reference sheet. | `static/core.js` |



## Architecture

\```text
app/        API FastAPI: main (routes), models (SQLModel), srs, grading, generators, llm, speech
content/    items/*.json (exercises), rules.json (EN/FR explanations), sheet.json (useful expressions)
static/     web client: core.js (sessions, home) + one module per skill (ce, co, ee, eo)
scripts/    seed (load content), make_reading (text-to-reading exercise), pregen_audio
tests/      core logic (SRS, generators, graders) + API tests
\```

**FR —** Les réponses ne quittent jamais le serveur : la correction se fait côté API (`/api/answer`).

**EN —** Answers never leave the local server: all grading is handled by the API (`/api/answer`).



## Démarrage / Getting Started (Windows, PowerShell)

**FR —** Python 3.10 ou plus récent.

**EN —** Python 3.10 or later is required.

\```powershell
git clone https://github.com/ArthurCoronFrench/spanish-training-project.git

cd espanol-diario

python -m venv .venv

.venv\Scripts\activate

pip install -r requirements.txt

copy .env.example .env

python -m scripts.seed

uvicorn app.main:app --reload
\```

**FR —** Ouvre http://127.0.0.1:8000, saisis ton prénom et lance la session du jour. Chaque prénom possède sa propre progression, ce qui permet de partager l'application avec quelques personnes.

**EN —** Open http://127.0.0.1:8000, enter your first name and start your daily session. Each name has its own progress history, allowing a few people to share the same application.



## Modèles gratuits (optionnels) / Free Models (Optional)

**FR —** Sans ces modèles, le vocabulaire, la grammaire, la conjugaison et la lecture fonctionnent déjà. Chaque modèle active une compétence supplémentaire.

**EN —** Vocabulary, grammar, conjugation and reading already work without these models. Each additional model enables another learning skill.

- **EE (écriture / writing):**
  - **FR —** Installer [Ollama](https://ollama.com), puis exécuter `ollama pull qwen2.5:3b` (un modèle plus gros si ton GPU le permet). Tout endpoint compatible avec l'API OpenAI convient via `LLM_BASE_URL`, `LLM_MODEL` et `LLM_API_KEY` (vérifie les quotas gratuits actuellement disponibles).
  - **EN —** Install [Ollama](https://ollama.com), then run `ollama pull qwen2.5:3b` (or a larger model if your GPU can handle it). Any OpenAI-compatible endpoint can also be used through `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` (check current free-tier quotas).

- **EO (oral / speaking):**
  - **FR —** Exécuter `pip install -r requirements-ml.txt`. Whisper `small` fonctionne par défaut sur CPU (int8). `WHISPER_MODEL` permet de changer de modèle et `WHISPER_DEVICE=cuda` active le GPU (bibliothèques CUDA 12 requises). Le modèle, d'environ 500 Mo, est téléchargé lors de la première utilisation.
  - **EN —** Run `pip install -r requirements-ml.txt`. Whisper `small` runs on CPU (int8) by default. Use `WHISPER_MODEL` to change the model and `WHISPER_DEVICE=cuda` to enable GPU acceleration (CUDA 12 libraries required). The model, approximately 500 MB, is downloaded on first use.

- **CO (écoute / listening):**
  - **FR —** Exécuter `python -m piper_tts.download_voices es_ES-davefx-medium --data-dir models` pour télécharger la voix. `PIPER_VOICE` doit pointer vers son fichier `.onnx` (par défaut `models/es_ES-davefx-medium.onnx`). `python -m scripts.pregen_audio` génère tous les fichiers audio à l'avance.
  - **EN —** Run `python -m piper_tts.download_voices es_ES-davefx-medium --data-dir models` to download the voice. `PIPER_VOICE` must point to its `.onnx` file (default: `models/es_ES-davefx-medium.onnx`). Run `python -m scripts.pregen_audio` to generate all audio files in advance.

## Ajouter du contenu / Adding Content

**FR —** Dépose un fichier JSON dans `content/items/` (liste d'éléments `{id, kind, tag, cefr, payload}`), puis relance `python -m scripts.seed`.

**EN —** Add a JSON file to `content/items/` (a list of items `{id, kind, tag, cefr, payload}`), then rerun `python -m scripts.seed`.

| kind | payload |
|---|---|
| `vocab` | `prompt{en,fr}`, `answer` |
| `cloze` | `sentence` (avec `___` / containing `___`), `options`, `answer` |
| `order` | `prompt{en,fr}`, `words`, `answer` |
| `text` | `title`, `text`, `questions[{q, options, answer}]` |
| `dictation`, `speak` | `text`, `answer` |
| `fix` | Créé automatiquement depuis l'écriture libre / Automatically generated from free writing |

**FR —** Les conjugaisons sont générées par `app/generators.py`. Pour ajouter un nouveau type d'exercice : créer un correcteur `@grader("kind")` dans `app/grading.py`, un rendu `KINDS.kind` dans `static/` et les éléments correspondants.

**EN —** Conjugations are generated by `app/generators.py`. To add a new exercise type: implement a grader using `@grader("kind")` in `app/grading.py`, add a `KINDS.kind` renderer in `static/`, and provide the corresponding exercise items.

**FR —** Sources de contenu libres à privilégier : Tatoeba (CC BY 2.0 FR), Wikinews (CC BY), Common Voice (CC0). Vérifie toujours la licence avant d'importer du contenu.

**EN —** Recommended open content sources: Tatoeba (CC BY 2.0 FR), Wikinews (CC BY) and Common Voice (CC0). Always check the licence before importing content.

## Tests

\```powershell
python -m pytest -q
\```

**FR —** La CI GitHub Actions lance les mêmes tests à chaque push. Les tests du cœur couvrent le planificateur, le générateur de conjugaison et tous les correcteurs. Les tests d'API (session, correction, statistiques, réinjection des erreurs d'écriture) sont ignorés si FastAPI n'est pas installé.

**EN —** GitHub Actions CI runs the same tests on every push. Core tests cover the scheduler, conjugation generator and all graders. API tests (sessions, grading, statistics and writing mistake reinjection) are skipped if FastAPI is not installed.

## Statut et limites / Status and Limitations

- **FR —** Le cœur pur est testé ; l'API et les modèles (Ollama, Whisper, Piper) n'ont pas été exécutés de bout en bout dans l'environnement de développement initial. Les premiers retours de CI ou d'utilisation permettront de corriger d'éventuels écarts.

  **EN —** The core logic has been tested; the API and models (Ollama, Whisper, Piper) have not yet been tested end-to-end in the initial development environment. Early CI results and user feedback will help identify and fix any issues.

- **FR —** Le score d'oral compare la transcription à la phrase cible : c'est un indicateur de compréhensibilité, pas une évaluation phonétique.

  **EN —** The speaking score compares the transcription with the target sentence. It is an indicator of intelligibility, not a phonetic pronunciation assessment.

- **FR —** Le contenu initial est volontairement réduit (une cinquantaine d'items, 2 textes), mais l'architecture est conçue pour en accueillir davantage.

  **EN —** The initial content library is intentionally small (around 50 items and 2 texts), but the architecture is designed to support additional content.

## Feuille de route / Roadmap

1. **FR —** Remplacer SM-2-lite par FSRS (même signature `review`), avec des paramètres ajustés sur l'historique.  
   **EN —** Replace SM-2-lite with FSRS (same `review` signature), with parameters tuned using review history.

2. **FR —** Ajouter un test de placement adaptatif (B1 vers C1).  
   **EN —** Add an adaptive placement test (B1 to C1).

3. **FR —** Ajouter un niveau CECR automatique aux textes ; connecter `grading.similarity` pour accepter des traductions libres correctes mais formulées différemment.  
   **EN —** Automatically assign CEFR levels to reading texts; integrate `grading.similarity` to accept valid free translations with different wording.

4. **FR —** Ajouter une évaluation phonémique de la prononciation (wav2vec2) et une PWA pour téléphone.  
   **EN —** Add phoneme-level pronunciation assessment (wav2vec2) and a mobile-friendly PWA.

## Licence / License
