# rag-chunk-profiler

Analyzes token length distributions, overlap bloat, and boundary splits across chunkers.
Written in Python for RAG pipelines and local search, it runs locally and its test suite is fully testable offline.

## Problem

Chunking choices silently change retrieval quality. This profiler surfaces length outliers, empty chunks, excessive overlap, and mid-sentence boundaries.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Profile chunks:

```bash
rag-chunk-profiler chunks.jsonl --max-tokens 512 --format json
```

3. Python API:

```python
from rag_chunk_profiler import profile_chunks

print(profile_chunks(["First sentence.", "Second."]).to_dict())
```

## Architecture

Token estimates use word/punctuation splitting. Adjacent overlap is token-set Jaccard; boundaries ending without sentence punctuation count as mid-sentence splits. Percentiles use linear interpolation.

## Usage

CLI flags: positional `input`, `--max-tokens`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
