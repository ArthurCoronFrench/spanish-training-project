# Español Diario

Application d’entraînement quotidien à l’espagnol (Espagne), **gratuite et 100 % locale** : jeux courts, mémoire des exercices passés et les quatre compétences (CE, CO, EE, EO). Backend FastAPI + SQLite, client web sans étape de build, modèles ML/DL qui tournent sur un PC portable.

## Fonctionnalités

| Compétence | Ce que fait l’app | Techno |
|---|---|---|
| Mémoire | Répétition espacée (SM-2-lite) ; une erreur revient dès la session suivante | `app/srs.py` |
| Vocabulaire, grammaire, conjugaison | Vocabulaire par thèmes, ser/estar, por/para, indicatif/subjonctif, ordre des mots ; subjonctif présent **généré par règles** (aucune conjugaison inventée) | `app/generators.py` |
| **CE** : lecture | Textes courts + questions à choix multiple | `static/ce.js`, `scripts/make_reading.py` |
| **CO** : écoute | Dictées lues par un TTS local, vitesse réglable | Piper, `static/co.js` |
| **EE** : écriture | Correction par LLM local ; chaque erreur devient une carte de révision | Ollama, `app/llm.py` |
| **EO** : oral | Shadowing : tu répètes, Whisper transcrit, score mot à mot | faster-whisper, `static/eo.js` |
| Motivation | XP, niveaux, série quotidienne, courbe sur 14 jours, points faibles | `/api/stats` |
| Confort | Aide EN ou FR, barre d’accents, fiche d’expressions utiles | `static/core.js` |

## Architecture

```
app/        API FastAPI : main (routes), models (SQLModel), srs, grading, generators, llm, speech
content/    items/*.json (exercices), rules.json (explications EN/FR), sheet.json (expressions utiles)
static/     client web : core.js (sessions, accueil) + un module par compétence (ce, co, ee, eo)
scripts/    seed (charge le contenu), make_reading (texte vers exercice de lecture), pregen_audio
tests/      cœur pur (SRS, générateurs, correcteurs) + tests d’API
```

Les réponses ne quittent jamais le serveur : la correction se fait côté API (`/api/answer`).

## Démarrage (Windows, PowerShell)

Python 3.10 ou plus récent.

```powershell
git clone https://github.com/ArthurCoronFrench/espanol-diario.git
cd espanol-diario
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m scripts.seed
uvicorn app.main:app --reload
```

Ouvre http://127.0.0.1:8000, saisis ton prénom et lance la session du jour. Chaque prénom a sa propre progression, ce qui permet de partager l’app avec quelques personnes.

## Modèles gratuits (optionnels)

Sans eux, vocabulaire, grammaire, conjugaison et lecture fonctionnent déjà ; chaque modèle active une compétence.

- **EE (écriture)** : installer [Ollama](https://ollama.com), puis `ollama pull qwen2.5:3b` (un modèle plus gros si ton GPU le permet). Tout endpoint compatible OpenAI convient via `LLM_BASE_URL`, `LLM_MODEL` et `LLM_API_KEY` (vérifie leurs quotas gratuits actuels).
- **EO (oral)** : `pip install -r requirements-ml.txt` ; Whisper `small` tourne sur CPU (int8) par défaut (`WHISPER_MODEL` change de modèle, `WHISPER_DEVICE=cuda` active le GPU, bibliothèques CUDA 12 requises). Le modèle, environ 500 Mo, est téléchargé au premier usage.
- **CO (écoute)** : `python -m piper_tts.download_voices es_ES-davefx-medium --data-dir models` télécharge la voix ; `PIPER_VOICE` pointe sur son fichier `.onnx` (par défaut `models/es_ES-davefx-medium.onnx`). `python -m scripts.pregen_audio` génère tous les audios à l’avance.

## Ajouter du contenu

Dépose un fichier JSON dans `content/items/` (liste d’items `{id, kind, tag, cefr, payload}`), puis relance `python -m scripts.seed`.

| kind | payload |
|---|---|
| `vocab` | `prompt{en,fr}`, `answer` |
| `cloze` | `sentence` (avec `___`), `options`, `answer` |
| `order` | `prompt{en,fr}`, `words`, `answer` |
| `text` | `title`, `text`, `questions[{q, options, answer}]` |
| `dictation`, `speak` | `text`, `answer` |
| `fix` | créé automatiquement depuis l’écriture libre |

Les conjugaisons sont générées par `app/generators.py`. Pour un nouveau type d’exercice : un correcteur `@grader("kind")` dans `app/grading.py`, un rendu `KINDS.kind` dans `static/`, et des items.

Sources de contenu libres à privilégier : Tatoeba (CC BY 2.0 FR), Wikinews (CC BY), Common Voice (CC0). Vérifie toujours la licence avant d’importer.

## Tests

```powershell
python -m pytest -q
```

La CI GitHub Actions lance les mêmes tests à chaque push. Les tests du cœur couvrent le planificateur, le générateur de conjugaison et tous les correcteurs ; les tests d’API (session, correction, statistiques, réinjection des erreurs d’écriture) sont ignorés si FastAPI n’est pas installé.

## Statut et limites

- Le cœur pur est testé ; l’API et les modèles (Ollama, Whisper, Piper) n’ont pas été exécutés de bout en bout dans l’environnement de développement initial. Les premiers retours de CI ou d’usage serviront à corriger d’éventuels écarts.
- Le score d’oral compare la transcription à la phrase cible : c’est un indicateur de compréhensibilité, pas une évaluation phonétique.
- Le contenu de départ est volontairement réduit (une cinquantaine d’items, 2 textes) : l’architecture est prête pour en ajouter.

## Feuille de route

1. FSRS à la place de SM-2-lite (même signature `review`), avec paramètres ajustés sur l’historique.
2. Test de placement adaptatif (B1 vers C1).
3. Niveau CECR automatique des textes ; brancher `grading.similarity` pour accepter des traductions libres justes mais différentes.
4. Prononciation phonémique (wav2vec2) ; PWA pour le téléphone.

## Licence

MIT, voir [LICENSE](LICENSE).
