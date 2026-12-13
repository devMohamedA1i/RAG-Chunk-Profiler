import json

from rag_chunk_profiler import profile_chunks
from rag_chunk_profiler.cli import main


def test_profile():
    chunks = ["First sentence done.", "Second chunk starts here", "Third chunk follows on"]
    profile = profile_chunks(chunks)
    assert profile.count == 3
    assert profile.token_mean > 0
    assert profile.mid_sentence_boundaries == 1


def test_overlap_and_empty():
    profile = profile_chunks(["same words here", "same words here", ""])
    assert profile.empty_chunks == 1
    assert profile.mean_overlap_jaccard > 0


def test_cli(tmp_path, capsys):
    path = tmp_path / "chunks.jsonl"
    path.write_text(
        json.dumps({"text": "hello world"}) + "\n" + json.dumps({"text": "again here"}) + "\n"
    )
    assert main([str(path), "--format", "json"]) == 0
    assert '"count": 2' in capsys.readouterr().out
