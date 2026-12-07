# Vita Vault local app setup

Vita Vault's browser UI and source API use Python 3.12 on Windows.
For live search, they also need a populated `vita_docs` collection and a local
cache of the matching BGE embedding model. Supply an existing compatible index
and model cache separately for the setup check below.

## Run the setup check

From the repository root in PowerShell:

```powershell
docker start qdrant
& ./.venv/Scripts/python.exe -B tools/check_setup.py
```

Start Docker Desktop first if the Docker engine is unavailable. The existing `qdrant` container mounts this repository's `qdrant_storage` and exposes ports 6333/6334. It was observed running Qdrant 1.19.0. Do not create a second container over the same storage.

The check loads the configured embedding model from the local cache on CPU with network downloads disabled, encodes one short input, reads Qdrant collection metadata, and compares one stored vector against a fresh embedding of its payload text. It does not create a collection, upload points or generate an answer. It exits nonzero if the readiness checks fail. A successful sample comparison does not establish retrieval quality across the archive.

To save the JSON result, pass `--report PATH` pointing to a writable location. The script uses the repository root above its `tools` directory by default; `--repo PATH` can override that.

## Recreate the Python environment

From the root of a new checkout, run:

```powershell
py -3.12 -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirements-api.txt
& ./.venv/Scripts/python.exe -m pip check
```

`requirements-api.txt` includes the Windows retrieval dependency snapshot and the
API server packages. Package installation requires network access for wheels
that are absent from the local cache. The existing index was verified with
`BAAI/bge-large-en-v1.5`, revision `d4aa6901d3a41ba39fb536a557fa166f842b0e09`.
The setup check reports missing model files without attempting a download.

After the setup check passes, start the app:

```powershell
& ./.venv/Scripts/python.exe -B -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open the [Vita Vault search page](http://127.0.0.1:8000/). Source search uses the
local model and index. Optional AI evidence review uses a configured OpenRouter
key. See the [API guide](api/README.md) for configuration and fallback states.

## Working directories

Use `yars-preview/reddit_ingestor` as the authoritative existing ingestion package. The root `reddit_ingestor` copy lacks required processor/storage modules.

Verify the ingestion CLI without scraping:

```powershell
Push-Location yars-preview
& ../.venv/Scripts/python.exe -B -m reddit_ingestor.main --help
Pop-Location
```

Run downstream cleaning/chunking/indexing scripts from the repository root because they use relative data paths. Running the index builder writes to Qdrant; it is not part of the readiness check.

## Configuration and next work

The root `config.py` loads local `.env` values. Keep secrets out of committed files. Current defaults name the `vita_docs` collection, cosine similarity, 1,024 vector dimensions and `BAAI/bge-large-en-v1.5`. Query and document embedding settings must remain compatible.

The [retrieval command](retrieval/README.md) and the [source-returning HTTP API](api/README.md) both return source candidates with full passages and URLs. The app exposes evidence assessment as a separate, optional step.

API references: [SentenceTransformer model loading and encoding](https://www.sbert.net/docs/package_reference/sentence_transformer/model.html), [official Qdrant Python client](https://github.com/qdrant/qdrant-client).
