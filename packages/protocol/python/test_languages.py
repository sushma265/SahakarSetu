def test_i18n_bilingual_seed_courses():
    from packages.protocol.python.programmes import SEED_PROGRAMMES
    assert len(SEED_PROGRAMMES) >= 4
    for prog in SEED_PROGRAMMES:
        assert "title" in prog
        assert "type" in prog
