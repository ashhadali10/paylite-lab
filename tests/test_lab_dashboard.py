import importlib.util
from pathlib import Path


MODULE = Path(__file__).resolve().parents[1] / "scripts" / "lab_dashboard.py"
SPEC = importlib.util.spec_from_file_location("lab_dashboard", MODULE)
dashboard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dashboard)


def test_title_expression_is_only_flagged_inside_run():
    title = "${{ github.event.pull_request.title }}"
    unsafe = f"steps:\n  - run: |\n      echo '{title}'\n"
    safe = f"env:\n  PR_TITLE: {title}\nsteps:\n  - run: echo \"$PR_TITLE\"\n"
    assert dashboard.expression_in_run(unsafe)
    assert not dashboard.expression_in_run(safe)


def test_snapshot_reflects_a_workflow_edit(tmp_path, monkeypatch):
    monkeypatch.setattr(dashboard, "ROOT", tmp_path)
    monkeypatch.setattr(dashboard, "git_status", lambda: [])
    monkeypatch.setattr(dashboard, "localstack_status", lambda: False)
    workflow = tmp_path / ".github" / "workflows" / "pr-review.yml"
    workflow.parent.mkdir(parents=True)
    workflow.write_text("on: pull_request_target:\nsteps:\n  - run: echo '${{ github.event.pull_request.title }}'\n")
    state = dashboard.collect()
    assert state["checks"]["pr_trigger"] == "pull_request_target:"
    assert state["checks"]["pr_title_in_run"]
    old_hash = state["files"][".github/workflows/pr-review.yml"]
    workflow.write_text("on: pull_request:\nsteps:\n  - run: echo \"$PR_TITLE\"\n")
    state = dashboard.collect()
    assert state["checks"]["pr_trigger"] == "pull_request:"
    assert not state["checks"]["pr_title_in_run"]
    assert state["files"][".github/workflows/pr-review.yml"] != old_hash
    assert len(state["files"]) == len(dashboard.TRACKED)


def test_offline_export_contains_previous_and_current_state(tmp_path, monkeypatch):
    monkeypatch.setattr(dashboard, "ROOT", tmp_path)
    monkeypatch.setattr(dashboard, "git_status", lambda: [])
    monkeypatch.setattr(dashboard, "localstack_status", lambda: False)
    app = tmp_path / "app" / "app.py"
    app.parent.mkdir()
    app.write_text("hashlib.md5(pan.encode())")
    dashboard.export_dashboard()
    app.write_text("secrets.token_urlsafe(24)")
    output = dashboard.export_dashboard().read_text()
    assert '"app_predictable_token": true' in output
    assert '"app_predictable_token": false' in output
    assert 'href="../scripts/lab_operations.html"' in output
