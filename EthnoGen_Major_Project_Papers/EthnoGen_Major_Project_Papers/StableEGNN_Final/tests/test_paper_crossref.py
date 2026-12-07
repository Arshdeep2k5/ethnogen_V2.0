from pathlib import Path

def test_stable_crossref():
    p=next(Path(__file__).resolve().parents[1].glob("paper/*.tex"))
    t=p.read_text(errors="ignore")
    assert "ethnogen2026" in t
    bib=(Path(__file__).resolve().parents[1]/"paper"/"references.bib").read_text(errors="ignore")
    assert "ethnogen2026" in bib and "Companion manuscript" in bib
    assert not "Author One" in t and not "Author Two" in t
