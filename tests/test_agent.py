import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.agent import calculator, mock_plan, run, text_stats


def test_calculator_basic():
    assert calculator("2+3*4") == "14"


def test_calculator_percent():
    assert float(calculator("15%*240")) == 36.0


def test_calculator_rejects_code():
    assert calculator("__import__('os')").startswith("Error")


def test_text_stats():
    assert '"words": 3' in text_stats("hello brave world")


def test_mock_plan_percent_task():
    plan = mock_plan("What is 15% of 240?")
    assert plan[0]["tool"] == "calculator"


def test_run_offline():
    os.environ.pop("OPENAI_API_KEY", None)
    assert "36" in run("What is 15% of 240?")
