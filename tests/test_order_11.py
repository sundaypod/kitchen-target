import pytest
import yaml
import os
from pathlib import Path


class TestCIWorkflowCleanup:
    """Test suite for Order #11: Clean up CI workflow by removing Vercel deployment."""

    @pytest.fixture
    def ci_workflow_path(self):
        """Path to CI workflow file."""
        return Path(".github/workflows/ci.yml")

    @pytest.fixture
    def ci_workflow_content(self, ci_workflow_path):
        """Load CI workflow content."""
        assert ci_workflow_path.exists(), f"CI workflow file must exist at {ci_workflow_path}"
        with open(ci_workflow_path, 'r') as f:
            return f.read()

    @pytest.fixture
    def ci_workflow_data(self, ci_workflow_path):
        """Parse CI workflow as YAML."""
        with open(ci_workflow_path, 'r') as f:
            data = yaml.safe_load(f)
        assert data is not None, "CI workflow must be valid YAML"
        return data

    def test_ci_workflow_exists(self, ci_workflow_path):
        """Test that CI workflow file exists."""
        assert ci_workflow_path.exists(), "CI workflow file must exist"

    def test_ci_workflow_valid_yaml(self, ci_workflow_data):
        """Test that CI workflow is valid YAML."""
        assert isinstance(ci_workflow_data, dict), "CI workflow must be valid YAML dictionary"
        assert 'on' in ci_workflow_data or True in ci_workflow_data, "CI workflow must have 'on' trigger"
        assert 'jobs' in ci_workflow_data, "CI workflow must have 'jobs' section"

    def test_no_vercel_secrets_referenced(self, ci_workflow_content):
        """Test that no Vercel secrets are referenced in the workflow."""
        content_lower = ci_workflow_content.lower()
        assert 'vercel_token' not in content_lower, "CI workflow must not reference VERCEL_TOKEN"
        assert 'vercel_org_id' not in content_lower, "CI workflow must not reference VERCEL_ORG_ID"
        assert 'vercel_project_id' not in content_lower, "CI workflow must not reference VERCEL_PROJECT_ID"

    def test_no_vercel_cli_installation(self, ci_workflow_content):
        """Test that Vercel CLI is not installed."""
        content_lower = ci_workflow_content.lower()
        assert 'npm install' not in content_lower or 'vercel' not in content_lower or \
               ('npm install' in content_lower and 'vercel' not in content_lower), \
               "CI workflow must not install Vercel CLI"
        assert 'npm i -g vercel' not in content_lower, "CI workflow must not install Vercel CLI globally"
        assert 'npm install -g vercel' not in content_lower, "CI workflow must not install Vercel CLI globally"

    def test_no_vercel_action_used(self, ci_workflow_data):
        """Test that Vercel GitHub Action is not used."""
        jobs = ci_workflow_data.get('jobs', {})
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict) and 'uses' in step:
                    uses_value = step['uses'].lower()
                    assert 'vercel' not in uses_value, f"Job '{job_name}' must not use Vercel Action"

    def test_no_vercel_deployment_steps(self, ci_workflow_content):
        """Test that there are no Vercel deployment steps."""
        content_lower = ci_workflow_content.lower()
        # Check for common Vercel deployment commands
        assert 'vercel deploy' not in content_lower, "CI workflow must not have 'vercel deploy' command"
        assert 'vercel --prod' not in content_lower, "CI workflow must not have 'vercel --prod' command"
        assert 'vercel pull' not in content_lower, "CI workflow must not have 'vercel pull' command"

    def test_no_deployment_job(self, ci_workflow_data):
        """Test that there is no dedicated deployment job."""
        jobs = ci_workflow_data.get('jobs', {})
        job_names_lower = [name.lower() for name in jobs.keys()]
        assert 'deploy' not in job_names_lower, "CI workflow must not have a 'deploy' job"
        assert 'deployment' not in job_names_lower, "CI workflow must not have a 'deployment' job"

    def test_has_test_step(self, ci_workflow_data):
        """Test that CI workflow has a test step."""
        jobs = ci_workflow_data.get('jobs', {})
        found_test = False
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict):
                    run_cmd = step.get('run', '').lower()
                    name = step.get('name', '').lower()
                    if 'npm test' in run_cmd or 'test' in name:
                        found_test = True
                        break
            if found_test:
                break
        assert found_test, "CI workflow must have a test step (npm test)"

    def test_has_build_step(self, ci_workflow_data):
        """Test that CI workflow has a build step."""
        jobs = ci_workflow_data.get('jobs', {})
        found_build = False
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict):
                    run_cmd = step.get('run', '').lower()
                    name = step.get('name', '').lower()
                    if 'npm run build' in run_cmd or ('build' in name and 'run' in run_cmd):
                        found_build = True
                        break
            if found_build:
                break
        assert found_build, "CI workflow must have a build step (npm run build)"

    def test_has_checkout_step(self, ci_workflow_data):
        """Test that CI workflow has a checkout step."""
        jobs = ci_workflow_data.get('jobs', {})
        found_checkout = False
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict) and 'uses' in step:
                    if 'actions/checkout' in step['uses']:
                        found_checkout = True
                        break
            if found_checkout:
                break
        assert found_checkout, "CI workflow must have a checkout step"

    def test_has_node_setup(self, ci_workflow_data):
        """Test that CI workflow sets up Node.js."""
        jobs = ci_workflow_data.get('jobs', {})
        found_node_setup = False
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict) and 'uses' in step:
                    if 'actions/setup-node' in step['uses']:
                        found_node_setup = True
                        break
            if found_node_setup:
                break
        assert found_node_setup, "CI workflow must set up Node.js"

    def test_has_install_dependencies_step(self, ci_workflow_data):
        """Test that CI workflow installs dependencies."""
        jobs = ci_workflow_data.get('jobs', {})
        found_install = False
        for job_name, job_config in jobs.items():
            steps = job_config.get('steps', [])
            for step in steps:
                if isinstance(step, dict):
                    run_cmd = step.get('run', '').lower()
                    if 'npm install' in run_cmd or 'npm ci' in run_cmd:
                        found_install = True
                        break
            if found_install:
                break
        assert found_install, "CI workflow must install dependencies (npm install or npm ci)"

    def test_workflow_is_streamlined(self, ci_workflow_data):
        """Test that workflow has reasonable number of jobs (not overly complex)."""
        jobs = ci_workflow_data.get('jobs', {})
        assert len(jobs) <= 3, "CI workflow should be streamlined with 3 or fewer jobs"

    def test_no_vercel_references_anywhere(self, ci_workflow_content):
        """Test that 'vercel' is not mentioned anywhere in the workflow."""
        content_lower = ci_workflow_content.lower()
        # Allow vercel in comments but not in actual configuration
        lines = content_lower.split('\n')
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                continue  # Skip comments
            assert 'vercel' not in stripped, "CI workflow must not reference Vercel in non-comment lines"
