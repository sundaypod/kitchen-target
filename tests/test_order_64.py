from pathlib import Path


def test_photo_resizer_seo_ideas_md_exists():
    target = Path(__file__).resolve().parent.parent / 'projects' / 'scratchpad' / 'photo_resizer_seo_ideas.md'
    assert target.exists(), f'Missing {target}'
    content = target.read_text(encoding='utf-8')
    assert '# Photo Resizer Tool — SEO Titles & Meta Descriptions' in content
    assert '## Programmatic Formula' in content
    assert '## Examples by Search Intent' in content
    assert '### 1. Homepage (Broad Tool)' in content
    assert '### 2. UK Passport (High-Volume Local/National)' in content
    assert '### 3. Schengen Visa (High-Intent Travel)' in content
    assert '### 4. Strict File-Size Portals (Exam / Government / Job Applications)' in content
    assert '### 5. US Visa / DV Lottery (Massive Global Volume)' in content
    assert '## Search Trends Driving Clicks' in content
    assert 'DV Lottery 2026' in content
