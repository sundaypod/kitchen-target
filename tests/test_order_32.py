import sys
import os
import inspect
import unittest.mock as mock
import asyncio

def test_stats_command():
    # Add paths
    engine_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../projects/kitchen-engine/engine'))
    if engine_path not in sys.path:
        sys.path.insert(0, engine_path)
    project_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../projects/kitchen-engine'))
    if project_path not in sys.path:
        sys.path.insert(0, project_path)

    try:
        from chat_harness import GChatSimulator
    except ImportError as e:
        raise AssertionError(f"Failed to import GChatSimulator: {e}")

    try:
        sim = GChatSimulator()
    except TypeError:
        sig = inspect.signature(GChatSimulator.__init__)
        kwargs = {}
        for name, param in sig.parameters.items():
            if name != 'self':
                kwargs[name] = mock.MagicMock()
        sim = GChatSimulator(**kwargs)
    
    # Send /stats command
    if hasattr(sim, 'send_message'):
        response = sim.send_message("/stats")
    elif hasattr(sim, 'handle_message'):
        response = sim.handle_message("/stats")
    else:
        # Dictate send_message if neither exists
        response = sim.send_message("/stats")
        
    if asyncio.iscoroutine(response):
        response = asyncio.run(response)
        
    assert response is not None, "Response should not be None"
    
    if isinstance(response, dict):
        response_text = response.get("text", "")
    else:
        response_text = str(response)
        
    response_lower = response_text.lower()
    
    assert "total" in response_lower, f"Expected 'total' in response, got: {response_text}"
    assert "pass" in response_lower, f"Expected 'pass' in response, got: {response_text}"
    assert "model" in response_lower, f"Expected 'model' in response, got: {response_text}"
