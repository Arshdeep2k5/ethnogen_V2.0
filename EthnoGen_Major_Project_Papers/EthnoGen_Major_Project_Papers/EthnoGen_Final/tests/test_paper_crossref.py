from pathlib import Path

def test_ethno_crossref_and_anonymity():
    p=next(Path(__file__).resolve().parents[1].glob("paper/*.tex"))
    t=p.read_text(errors="ignore")
    assert "StableEGNN" in t
    assert "companion manuscript" in t
    assert "\\bibitem{stableegnn}" in t
    assert "Author Name" not in t
    assert "Department / University" not in t
