import os
import subprocess

def test_population_chart_generation():
    script_path = "projects/scratchpad/population_chart.py"
    output_image = "projects/scratchpad/population_chart.png"
    
    assert os.path.exists(script_path), f"Expected script at {script_path}"
    
    if os.path.exists(output_image):
        os.remove(output_image)
        
    env = os.environ.copy()
    env["PYTHONPATH"] = "/workspace"
    
    res = subprocess.run(["python3", script_path], capture_output=True, text=True, env=env)
    assert res.returncode == 0, f"Script failed: {res.stderr}\n{res.stdout}"
    assert os.path.exists(output_image), "Script did not generate population_chart.png"