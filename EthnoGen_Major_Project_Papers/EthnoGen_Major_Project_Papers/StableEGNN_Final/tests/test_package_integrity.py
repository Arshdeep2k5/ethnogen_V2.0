from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]

def test_paper_and_pdf_present():
    assert any((ROOT/"paper").glob("*.tex"))
    assert any((ROOT/"pdf").glob("*.pdf"))

def test_figures_and_tables_referenced_files_exist():
    tex=next((ROOT/"paper").glob("*.tex")).read_text(errors="ignore")
    refs=re.findall(r"(?:includegraphics(?:\[[^]]*\])?\{([^}]+)\}|input\{([^}]+)\})",tex)
    missing=[]
    for a,b in refs:
        ref=a or b
        p=ROOT/"paper"/ref
        candidates=[p,Path(str(p)+".tex"),Path(str(p)+".pdf"),Path(str(p)+".png")]
        if not any(x.exists() for x in candidates):
            missing.append(ref)
    assert not missing, missing
