import os

def test_readme_explains_scratchpad():
    readme_path = os.path.join('projects', 'scratchpad', 'README.md')
    assert os.path.exists(readme_path), 'README.md does not exist'
    
    with open(readme_path, 'r', encoding='utf-8') as f:
        content = f.read().lower()
        
    assert 'scratchpad' in content, "README.md must contain the word 'scratchpad'"
    assert any(phrase in content for phrase in ['this is', 'project', 'purpose', 'sandbox', 'experiment']), "README.md should have some explanatory text about being a scratchpad project"
