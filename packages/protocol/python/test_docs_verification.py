import os

def test_docs_sources_and_related_platforms_exist():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    sources_path = os.path.join(root, "docs", "SOURCES.md")
    related_path = os.path.join(root, "docs", "RELATED_PLATFORMS.md")
    
    assert os.path.exists(sources_path), "docs/SOURCES.md must exist"
    assert os.path.exists(related_path), "docs/RELATED_PLATFORMS.md must exist"
    
    with open(sources_path, "r", encoding="utf-8") as f:
        sources_txt = f.read()
        assert "ncct.ac.in" in sources_txt
        assert "Retrieved" in sources_txt

    with open(related_path, "r", encoding="utf-8") as f:
        related_txt = f.read()
        assert "DIKSHA" in related_txt
        assert "iGOT Karmayogi" in related_txt
        assert "Skill India Digital" in related_txt
        assert "offline content" in related_txt
        assert "not found in public documentation" in related_txt
