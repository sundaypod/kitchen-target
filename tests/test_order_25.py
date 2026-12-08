import os
import subprocess

def test_population_chart_script():
    project_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../projects/scratchpad"))
    script_path = os.path.join(project_dir, "population_chart.py")
    output_image = os.path.join(project_dir, "population_chart.png")
    
    if os.path.exists(output_image):
        os.remove(output_image)
        
    assert os.path.exists(script_path), f"{script_path} does not exist"
    
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"
    result = subprocess.run(["python", "population_chart.py"], cwd=project_dir, capture_output=True, text=True, env=env)
    assert result.returncode == 0, f"Script failed with error:\n{result.stderr}\nOutput:\n{result.stdout}"
    
    assert os.path.exists(output_image), "population_chart.png was not created by the script"
