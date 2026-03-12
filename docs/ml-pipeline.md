# ML Pipeline

## Current Detection Stack

The current backend uses a modular, explainable pipeline instead of a trained production model.

### AI Detection

Implemented in `backend/app/ai_detector/service.py`.

Signals:

- `classifier`: provider-backed classifier score
- `perplexity_proxy`: entropy-based approximation
- `burstiness`: sentence-length variation
- `repetition`: repeated vocabulary patterns

The service returns:

- final AI score
- AI risk band
- signal breakdown for UI rendering

### AI Classifier Providers

Configured through environment variables:

- `AI_CLASSIFIER_PROVIDER=fallback`
- `AI_CLASSIFIER_PROVIDER=transformers`

Default behavior:

- uses a local lexical fallback classifier

Upgrade path:

- install `transformers` and `torch`
- switch `AI_CLASSIFIER_PROVIDER` to `transformers`
- point `AI_CLASSIFIER_MODEL_NAME` to a fine-tuned detector model

### Plagiarism Detection

Implemented in `backend/app/plagiarism/service.py`.

Current method:

- split input into sentences
- encode sentences through `backend/app/embeddings/service.py`
- compare each sentence against a seed corpus using cosine similarity
- combine vector similarity with sequence similarity and token overlap
- label matches as `exact`, `paraphrase`, or `related`

Corpus seed lives in `backend/app/plagiarism/corpus.py`.

### Embedding Providers

Configured through environment variables:

- `EMBEDDING_PROVIDER=fallback`
- `EMBEDDING_PROVIDER=sentence-transformers`

Default behavior:

- uses a local fallback embedding encoder with no heavy ML dependencies

Upgrade path:

- install `sentence-transformers` and `torch`
- switch `EMBEDDING_PROVIDER` to `sentence-transformers`
- keep the same API output contract

## Planned Real Model Upgrades

### AI Detector

Replace heuristic signals with:

- RoBERTa or DeBERTa classifier
- perplexity from a causal language model
- calibrated ensemble scoring

### Plagiarism Engine

Replace seed corpus matching with:

- sentence-transformers embeddings
- pgvector or FAISS nearest-neighbor search
- indexed web/document corpus
- chunk-level source retrieval

## Integration Path

Do not change route contracts when upgrading models.

Keep these outputs stable:

- `ai_score`
- `ai_band`
- `ai_signals`
- `matched_sources`
- `summary`
