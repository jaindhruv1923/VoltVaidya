import os
import sys
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODULE_DIR = os.path.join(BASE_DIR, "M0", "m0_coding_work", "agents")

if os.path.exists(MODULE_DIR) and MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)
if os.path.exists(BASE_DIR) and BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

try:
    from M0.m0_coding_work.agents import anomaly_agent
except ImportError:
    import anomaly_agent


class TestAnomalyAgent(unittest.TestCase):
    """Unit tests for anomaly_agent stub function."""

    def test_run_returns_expected_structure(self):
        payload = {"sensor_id": "temp_01", "value": 42.0}
        result = anomaly_agent.run(payload)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("agent"), "anomaly")
        self.assertEqual(result.get("status"), "stub")
        self.assertIn("note", result)

    def test_run_with_empty_payload(self):
        result = anomaly_agent.run({})
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("agent"), "anomaly")
        self.assertEqual(result.get("status"), "stub")

    def test_run_with_none_payload(self):
        result = anomaly_agent.run(None)
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("agent"), "anomaly")
        self.assertEqual(result.get("status"), "stub")


if __name__ == "__main__":
    unittest.main()
