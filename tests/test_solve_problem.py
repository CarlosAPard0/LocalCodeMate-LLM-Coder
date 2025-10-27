from pathlib import Path
import json

from scripts.solve_problem import get_history_file, load_session_history, save_session_history


def test_history_save_and_load(tmp_path: Path):
    history_dir = tmp_path / "history"
    problem_id = "TestProblem"
    history = [
        {"role": "user", "content": "Initial prompt"},
        {"role": "assistant", "content": "Generated code"},
    ]

    # save
    save_session_history(history_dir, problem_id, history)

    # load
    loaded = load_session_history(history_dir, problem_id)
    assert isinstance(loaded, list)
    assert len(loaded) == 2
    assert loaded[0]["role"] == "user"
    assert loaded[1]["role"] == "assistant"
