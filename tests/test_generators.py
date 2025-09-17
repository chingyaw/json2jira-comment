import json
import subprocess
import sys
from pathlib import Path

import pytest
from json2jcm.generators import to_jira_details_html

EXAMPLE = {
    "user": {
        "name": "Alice",
        "id": 12,
        "roles": ["admin", "editor"],
        "contact": {"email": "alice@example.com"}
    },
    "metrics": [0.98, 0.76, 1.00],
    "items": [
        {"id": 101, "name": "Widget A"},
        {"id": 102, "name": "Gadget B"},
    ],
}


def test_contains_details_and_symbols():
    s = to_jira_details_html(EXAMPLE, sort_keys=True)
    # check required structural markers
    assert "<details>" in s
    assert "<summary>" in s
    assert "▶" in s
    assert "├─" in s or "└─" in s
    assert "\u3000" in s  # fullwidth space

def test_object_and_array_headers_present():
    s = to_jira_details_html(EXAMPLE, sort_keys=True)
    assert "[OBJ]" in s
    assert "[ARR]" in s

def test_empty_object_and_array():
    data = {"empty_obj": {}, "empty_arr": []}
    s = to_jira_details_html(data, sort_keys=True)
    assert "(empty object)" in s
    assert "(empty array)" in s

def test_nested_structure_depth():
    data = {"a": {"b": {"c": {"d": 1}}}}
    s = to_jira_details_html(data)
    # ensure deep nesting still produces details/summary
    assert s.count("<details>") >= 3
    assert "d: <code>1</code>" in s

def test_primitives_rendered():
    data = {"bool_true": True, "bool_false": False, "none": None, "num": 42}
    s = to_jira_details_html(data, sort_keys=True)
    assert "<code>true</code>" in s
    assert "<code>false</code>" in s
    assert "<code>null</code>" in s
    assert "<code>42</code>" in s


# --- CLI tests ---

@pytest.mark.parametrize("use_file", [True, False])
def test_cli_runs(tmp_path, use_file):
    """Run CLI using --file or --string and capture output."""
    data = {"x": 1, "y": [2, 3]}
    json_path = tmp_path / "data.json"
    json_path.write_text(json.dumps(data), encoding="utf-8")

    if use_file:
        cmd = [sys.executable, "-m", "json2jcm.cli", "--file", str(json_path)]
    else:
        cmd = [sys.executable, "-m", "json2jcm.cli", "--string", json.dumps(data)]

    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    out = proc.stdout
    assert "▶" in out
    assert "<details>" in out
    assert "y[0]" in out or "y[1]" in out
