import pytest
import json
import yaml
import os
from pathlib import Path


class TestGitHubActionsSetup:
    """Test GitHub Actions workflow configuration"""

    def test_workflow_file_exists(self):
        """GitHub Actions workflow file must exist"""
        workflow_path = Path(".github/workflows/ci.yml")
        assert workflow_path.exists(), "GitHub Actions workflow file .github/workflows/ci.yml must exist"

    def test_workflow_is_valid_yaml(self):
        """Workflow file must be valid YAML"""
        workflow_path = Path(".github/workflows/ci.yml")
        with open(workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        assert data is not None, "Workflow YAML must be valid and non-empty"

    def test_workflow_has_triggers(self):
        """Workflow must trigger on push and pull_request"""
        workflow_path = Path(".github/workflows/ci.yml")
        with open(workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        # YAML 1.1 parses unquoted 'on:' as boolean True
        assert ('on' in data or True in data), "Workflow must have 'on' trigger configuration"
        triggers = data.get('on') or data.get(True)
        assert triggers is not None, "Workflow triggers must be defined"
        # Handle both list and dict formats
        if isinstance(triggers, list):
            assert 'push' in triggers, "Workflow must trigger on push"
            assert 'pull_request' in triggers, "Workflow must trigger on pull_request"
        elif isinstance(triggers, dict):
            assert 'push' in triggers, "Workflow must trigger on push"
            assert 'pull_request' in triggers, "Workflow must trigger on pull_request"

    def test_workflow_has_jobs(self):
        """Workflow must define at least one job"""
        workflow_path = Path(".github/workflows/ci.yml")
        with open(workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        assert 'jobs' in data, "Workflow must have jobs section"
        assert len(data['jobs']) > 0, "Workflow must define at least one job"

    def test_workflow_uses_ubuntu(self):
        """Workflow must run on ubuntu-latest"""
        workflow_path = Path(".github/workflows/ci.yml")
        with open(workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        jobs = data.get('jobs', {})
        # Check at least one job uses ubuntu
        ubuntu_found = False
        for job_name, job_config in jobs.items():
            runs_on = job_config.get('runs-on', '')
            if 'ubuntu' in str(runs_on).lower():
                ubuntu_found = True
                break
        assert ubuntu_found, "At least one job must run on ubuntu-latest"

    def test_workflow_has_build_steps(self):
        """Workflow must include install, test, and build steps"""
        workflow_path = Path(".github/workflows/ci.yml")
        with open(workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        jobs = data.get('jobs', {})
        # Get all steps from all jobs
        all_steps = []
        for job_config in jobs.values():
            steps = job_config.get('steps', [])
            all_steps.extend(steps)
        
        # Convert steps to string for easier searching
        steps_str = str(all_steps).lower()
        assert 'npm' in steps_str or 'install' in steps_str, "Workflow must install dependencies"
        assert 'test' in steps_str, "Workflow must run tests"
        assert 'build' in steps_str, "Workflow must build the app"


class TestReactAppStructure:
    """Test React application file structure"""

    def test_app_jsx_exists(self):
        """Main App component must exist"""
        app_path = Path("src/App.jsx")
        assert app_path.exists(), "src/App.jsx must exist"

    def test_index_jsx_exists(self):
        """React entry point must exist"""
        index_path = Path("src/index.jsx")
        assert index_path.exists(), "src/index.jsx must exist"

    def test_index_html_exists(self):
        """HTML template must exist"""
        html_path = Path("src/index.html")
        assert html_path.exists(), "src/index.html must exist"

    def test_app_jsx_is_component(self):
        """App.jsx must define a React component"""
        app_path = Path("src/App.jsx")
        with open(app_path, 'r') as f:
            content = f.read()
        assert 'function' in content or 'const' in content or '=>' in content, "App.jsx must define a component"
        assert 'export' in content, "App.jsx must export the component"

    def test_index_jsx_renders_app(self):
        """index.jsx must render App component"""
        index_path = Path("src/index.jsx")
        with open(index_path, 'r') as f:
            content = f.read()
        assert 'App' in content, "index.jsx must import App component"
        assert 'render' in content.lower() or 'createroot' in content.lower(), "index.jsx must render the app"

    def test_index_html_has_root(self):
        """index.html must have root element"""
        html_path = Path("src/index.html")
        with open(html_path, 'r') as f:
            content = f.read()
        assert 'id="root"' in content or "id='root'" in content, "index.html must have element with id='root'"
        assert '<html' in content.lower(), "index.html must be valid HTML"


class TestPackageConfiguration:
    """Test package.json and build configuration"""

    def test_package_json_exists(self):
        """package.json must exist"""
        pkg_path = Path("package.json")
        assert pkg_path.exists(), "package.json must exist"

    def test_package_json_is_valid(self):
        """package.json must be valid JSON"""
        pkg_path = Path("package.json")
        with open(pkg_path, 'r') as f:
            data = json.load(f)
        assert data is not None, "package.json must be valid JSON"

    def test_package_has_react_dependencies(self):
        """package.json must include React dependencies"""
        pkg_path = Path("package.json")
        with open(pkg_path, 'r') as f:
            data = json.load(f)
        deps = data.get('dependencies', {})
        assert 'react' in deps, "package.json must include react dependency"
        assert 'react-dom' in deps, "package.json must include react-dom dependency"

    def test_package_has_required_scripts(self):
        """package.json must define required scripts"""
        pkg_path = Path("package.json")
        with open(pkg_path, 'r') as f:
            data = json.load(f)
        scripts = data.get('scripts', {})
        assert 'build' in scripts, "package.json must have build script"
        assert 'test' in scripts, "package.json must have test script"

    def test_vite_config_exists(self):
        """Vite configuration must exist"""
        vite_path = Path("vite.config.js")
        assert vite_path.exists(), "vite.config.js must exist"

    def test_vite_config_has_react_plugin(self):
        """Vite config must configure React plugin"""
        vite_path = Path("vite.config.js")
        with open(vite_path, 'r') as f:
            content = f.read()
        assert 'react' in content.lower(), "vite.config.js must reference React plugin"
        assert 'plugin' in content.lower(), "vite.config.js must use plugins"


class TestVercelConfiguration:
    """Test Vercel deployment configuration"""

    def test_vercel_json_exists(self):
        """vercel.json must exist"""
        vercel_path = Path("vercel.json")
        assert vercel_path.exists(), "vercel.json must exist"

    def test_vercel_json_is_valid(self):
        """vercel.json must be valid JSON"""
        vercel_path = Path("vercel.json")
        with open(vercel_path, 'r') as f:
            data = json.load(f)
        assert data is not None, "vercel.json must be valid JSON"

    def test_vercel_has_build_config(self):
        """vercel.json must specify build configuration"""
        vercel_path = Path("vercel.json")
        with open(vercel_path, 'r') as f:
            data = json.load(f)
        # Check for buildCommand in various possible locations
        has_build = (
            'buildCommand' in data or
            ('builds' in data) or
            ('build' in data)
        )
        assert has_build, "vercel.json must specify build configuration"

    def test_vercel_has_output_directory(self):
        """vercel.json must specify output directory"""
        vercel_path = Path("vercel.json")
        with open(vercel_path, 'r') as f:
            content = f.read()
        assert 'dist' in content or 'output' in content, "vercel.json must specify output directory"
