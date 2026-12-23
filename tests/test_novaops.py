import json
import shutil
from contextlib import closing

import pytest
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

from scripts import academy, lab_dashboard, novaops, novaops_handoff


def test_learner_flow_over_http(tmp_path, monkeypatch):
    monkeypatch.setattr(academy, "DB", tmp_path / "learner.sqlite3")
    monkeypatch.setattr(novaops, "ROOT", tmp_path)
    fixtures = tmp_path / "lab" / "novaops"
    fixtures.mkdir(parents=True)
    handoff_path = fixtures / "handoffs"
    shutil.copytree(novaops_handoff.ROOT, handoff_path)
    monkeypatch.setattr(novaops_handoff, "ROOT", handoff_path)
    ci = fixtures / "review-permissions.json"
    ci.write_text('{"contents":"write"}')
    academy.update_ticket("DEV-102", {"status": "investigating", "note": "Existing academy note"})
    academy.add_evidence("DEV-102", {"label": "Old evidence", "body": "Previous observation"})
    server = lab_dashboard.ThreadingHTTPServer(("127.0.0.1", 0), lab_dashboard.Handler)
    worker = Thread(target=server.serve_forever)
    worker.start()

    def call(path, payload=None, extra=None):
        connection = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        try:
            if payload is None:
                connection.request("GET", path, headers=extra or {})
            else:
                connection.request("POST", "/api/novaops/" + path, json.dumps(payload),
                                   {"Content-Type": "application/json", **(extra or {})})
            response = connection.getresponse()
            body = response.read()
            if response.getheader("Content-Type") == "application/json":
                body = json.loads(body)
            return response.status, body
        finally:
            connection.close()

    try:
        status, page = call("/novaops")
        assert status == 200
        nav = page.split(b"<nav ", 1)[1].split(b"</nav>", 1)[0]
        assert nav.count(b"<a ") == 1 and b'href="#today"' in nav
        assert b'id="view-level"' in page and b'id="lab-completion"' in page
        for anchor in (b"today", b"tickets", b"roadmap", b"evidence"):
            assert b'id="' + anchor + b'"' in page
        assert call("/")[1] == page
        for route in ("/archive/northstar", "/academy", "/guide", "/novaops.js", "/novaops-console.js", "/novaops-handoff.js", "/novaops-career.js", "/novaops.css", "/novaops-operations.webp"):
            assert call(route)[0] == 200
        assert call("/api/academy/evidence/DEV-102")[1][0]["body"] == "Previous observation"
        assert call("/api/novaops", extra={"Host": "other.example"})[0] == 403
        assert call("check", {"mission": "NP-102"}, {"Origin": "http://other.example"})[0] == 403
        assert call("role", {"role": "unknown"})[0] == 400
        assert call("role", {"role": "cloud"})[1]["id"] == "cloud"
        assert call("mission", {"mission": "NP-101", "status": "Automatically verified"})[0] == 400
        assert call("mission", {"mission": "NP-101", "status": "Submitted"})[0] == 400
        assert call("check", {"mission": "NP-101"})[0] == 400
        assert call("placement", {"answers": [0, 0, 2]})[1]["weak"] == ["NP-102"]
        assert call("preferences", {"minutes": 30, "days": 4, "mode": "deep", "goal": "IAM"})[0] == 200
        assert call("mission", {"mission": "NP-101", "status": "Submitted", "evidence": "Route trace"})[0] == 200
        assert call("recall", {"mission": "NP-101", "rating": "recalled"})[1]["due"]
        assert not call("check", {"mission": "NP-102"})[1]["passed"]
        ci.write_text('{"contents":"read"}')
        assert call("check", {"mission": "NP-102"})[1]["passed"]
        ci.write_text('{"contents":"read","contents":"write"}')
        assert not call("check", {"mission": "NP-102"})[1]["passed"]
        assert call("triage", {"answers": []})[0] == 400
        answers = [
            {"decision": "block", "reason": "Confirmed exposure; Release Engineering owns the fix."},
            {"decision": "close", "reason": "Training fixture only."},
            {"decision": "block", "reason": "Need to revisit prioritization."},
        ]
        assert call("triage", {"answers": answers})[1]["score"] == 2
        answers[2] = {"decision": "investigate", "reason": "Code owner needs to confirm reachability."}
        assert call("triage", {"answers": answers})[1]["score"] == 3
        def decision(case, phase, choice, selected, run=1):
            return call("simulation", {"case": case, "run": run, "phase": phase,
                                       "choice": choice, "evidence": selected,
                                       "rationale": "Measured evidence and approved operational scope."})

        assert decision("IR-07", 1, "rollback", ["trace", "runbook"])[0] == 400
        assert decision("IR-07", 0, "continue", ["fake"])[0] == 400
        status, incident = decision("IR-07", 0, "continue", ["probe"])
        assert status == 200 and not incident["attempts"][0]["expected"]
        assert incident["attempts"][0]["missing"] == ["Checkout results", "Deploy timeline"]
        assert incident["attempts"][0]["outcome"]["rows"][-1] == ["Checkout 5xx", "82 / 1000 (8.2%)"]
        assert decision("IR-07", 0, "continue", ["probe"])[0] == 400
        status, incident = decision("IR-07", 1, "rollback", ["trace", "runbook"])
        assert status == 200 and incident["state"]["canary"] == 0
        assert incident["attempts"][-1]["outcome"]["rows"][-1] == ["Checkout 5xx", "10 / 1000 (1.0%)"]
        assert decision("IR-07", 2, "observe", ["criteria", "snapshot"])[1]["complete"]
        assert call("simulation", {"case": "IR-07", "run": 1, "restart": True})[1]["history"][0]["complete"]
        assert decision("IR-07", 0, "freeze", ["checkout", "rollout"], run=2)[1]["state"]["canary"] == 10

        held = decision("REL-12", 0, "match", ["manifest", "attestation"])[1]
        assert held["state"]["candidate"] == held["state"]["subject"]
        assert decision("REL-12", 1, "exception", ["finding", "exception"])[1]["state"]["reachable_high"]
        assert decision("REL-12", 2, "staging", ["approval", "rollout"])[1]["attempts"][-1]["outcome"]["rows"][-1] == ["Faisla", "Promotion hold"]
        assert call("simulation", {"case": "REL-12", "run": 1, "restart": True})[0] == 200
        decision("REL-12", 0, "match", ["manifest", "attestation"], run=2)
        decision("REL-12", 1, "patch", ["finding", "exception"], run=2)
        allowed = decision("REL-12", 2, "staging", ["approval", "rollout"], run=2)[1]
        assert allowed["attempts"][-1]["outcome"]["rows"][-1] == ["Faisla", "Staging allowed"]

        assert decision("AI-01", 0, "raw", ["fields", "data-policy"])[0] == 200
        assert decision("AI-01", 1, "ground", ["draft", "telemetry", "owner-note"])[0] == 200
        denied_ai = decision("AI-01", 2, "draft-only", ["tools", "signoff"])[1]
        assert denied_ai["attempts"][-1]["outcome"]["rows"][-1] == ["Faisla", "Rollout hold"]
        assert call("simulation", {"case": "AI-01", "run": 1, "restart": True})[0] == 200
        assert decision("AI-01", 0, "sanitize", ["fields", "data-policy"], run=2)[0] == 200
        assert decision("AI-01", 1, "ground", ["draft", "telemetry", "owner-note"], run=2)[0] == 200
        allowed_ai = decision("AI-01", 2, "draft-only", ["tools", "signoff"], run=2)[1]
        assert allowed_ai["attempts"][-1]["outcome"]["rows"][-1] == ["Faisla", "Staging draft allowed"]

        def review(case, step, **values):
            return call("handoff", {"case": case, "step": step, **values})

        proposed = call("/api/novaops/handoff/NP-201")[1]
        assert "support_queue_ref" in proposed["proposal_diff"]
        assert "render_receipt" in proposed["code"]
        assert "revised" not in proposed and "revision_message" not in proposed
        assert review("NP-201", "check")[0] == 400
        assert review("NP-201", "finding", reference="short")[0] == 400
        finding = {
            "reference": "Changed field in the receipt fixture.",
            "impact": "Keep routing information inside the staff workspace.",
            "test_plan": "Check fields and verify amount and issue date.",
        }
        assert review("NP-201", "finding", **finding)[0] == 200
        assert "revised" in call("/api/novaops/handoff/NP-201")[1]
        assert review("NP-201", "signoff", outcome="accept", note="Review recorded with integration limits.")[0] == 400
        receipt_revision = handoff_path / "receipt" / "revision.json"
        good = receipt_revision.read_text()
        receipt_revision.write_text('{"fields":["receipt_id","total_minor","currency","support_queue_ref"]}')
        bad = review("NP-201", "check")[1]["check"]
        assert not bad["passed"] and any(not row["passed"] for row in bad["checks"])
        assert review("NP-201", "signoff", outcome="accept", note="Review recorded with integration limits.")[0] == 400
        receipt_revision.write_text(good)
        assert review("NP-201", "check")[1]["check"]["passed"]
        receipt_revision.write_text(good + "\n")
        assert review("NP-201", "signoff", outcome="accept", note="Review recorded with integration limits.")[0] == 400
        assert review("NP-201", "check")[1]["check"]["passed"]
        assert review("NP-201", "signoff", outcome="accept", note="Verify hosted deployment separately.")[1]["signoff"]["outcome"] == "accept"

        assert review("NP-202", "finding", **finding)[0] == 200
        release_revision = handoff_path / "release" / "revision.json"
        original = release_revision.read_text()
        release_revision.write_text(original.replace("block_reachable_high", "block_all"))
        noisy = review("NP-202", "check")[1]["check"]
        assert not noisy["passed"] and any(row["title"] == "Low finding" and row["observed"] == "block" for row in noisy["checks"])
        assert review("NP-202", "signoff", outcome="request_changes", note="Advisory cases should keep the release moving.")[0] == 200
        release_revision.write_text(original)
        replay = review("NP-202", "check")[1]["check"]
        assert replay["passed"] and any(row["title"] == "Scanner waqai fail hua" and row["observed"] == "hold" for row in replay["checks"])

        assert review("NP-303", "finding", **finding)[0] == 200
        audit_revision = handoff_path / "evidence" / "revision.json"
        audit_success = audit_revision.read_text()
        audit_revision.write_text(audit_success.replace('"require_matching_revision": true', '"require_matching_revision": false'))
        stale_evidence = review("NP-303", "check")[1]["check"]
        assert not stale_evidence["passed"]
        assert any(row["title"] == "Doosri revision ki report" and row["observed"] == "accept" for row in stale_evidence["checks"])
        audit_revision.write_text(audit_success)
        assert review("NP-303", "check")[1]["check"]["passed"]
        assert review("NP-303", "signoff", outcome="accept", note="Check current revision and actual retention with release owner.")[0] == 200

        assert review("NP-304", "finding", **finding)[0] == 200
        sdlc_revision = handoff_path / "sdlc" / "revision.json"
        valid_sdlc = sdlc_revision.read_text()
        sdlc = json.loads(valid_sdlc)
        sdlc["stages"].pop("monitor")
        sdlc["testing"]["IAST"] = "production"
        sdlc["exception"]["max_days"] = 365
        sdlc_revision.write_text(json.dumps(sdlc))
        bad_sdlc = review("NP-304", "check")[1]["check"]
        assert {check["title"] for check in bad_sdlc["checks"] if not check["passed"]} == {
            "Monitor", "IAST scope", "Risk waiver"
        }
        assert review("NP-304", "signoff", outcome="accept", note="Lifecycle standard ready for review.")[0] == 400
        sdlc_revision.write_text(valid_sdlc)
        good_sdlc = review("NP-304", "check")[1]["check"]
        assert good_sdlc["passed"] and len(good_sdlc["checks"]) == 14
        assert review("NP-304", "signoff", outcome="accept", note="Platform and SRE own rollout follow-up.")[0] == 200

        first_rating = decision("NP-305", 0, "3", ["interview"])[1]["attempts"][0]
        assert not first_rating["expected"] and first_rating["missing"] == ["Team ownership rota", "Training record"]
        assert call("simulation", {"case": "NP-305", "run": 1, "restart": True})[0] == 200
        assert decision("NP-305", 0, "1", ["rota", "training"], run=2)[0] == 200
        assert decision("NP-305", 1, "2", ["standard", "sample", "metrics"], run=2)[0] == 200
        maturity = decision("NP-305", 2, "1", ["coverage", "gate"], run=2)[1]
        assert maturity["complete"] and maturity["state"] == {"people": 1, "process": 2, "technology": 1}
        assert all(item["expected"] and not item["missing"] for item in maturity["attempts"])

        assert decision("NP-502", 0, "volunteer", ["capacity", "charter"])[0] == 200
        assert decision("NP-502", 1, "coverage", ["baseline", "metrics"])[0] == 200
        hold = decision("NP-502", 2, "pilot", ["budget", "case"])[1]
        assert hold["attempts"][-1]["outcome"]["rows"][-1] == ["Leadership decision", "Recommendation hold"]
        assert call("simulation", {"case": "NP-502", "run": 1, "restart": True})[0] == 200
        assert decision("NP-502", 0, "charter", ["capacity", "charter"], run=2)[0] == 200
        assert decision("NP-502", 1, "coverage", ["baseline", "metrics"], run=2)[0] == 200
        pilot = decision("NP-502", 2, "pilot", ["budget", "case"], run=2)[1]
        assert pilot["attempts"][-1]["outcome"]["rows"][-1] == ["Leadership decision", "Pilot recommendation tayyar"]
        assert call("role", {"role": "consultant"})[1]["id"] == "consultant"

        assert review("NP-301", "finding", **finding)[0] == 200
        revision = handoff_path / "aws-guardrail" / "revision.json"
        original_plan = revision.read_text()
        original_data = json.loads(original_plan)
        original_data["resource_changes"][0]["change"]["after_unknown"]["block_public_policy"] = True
        revision.write_text(json.dumps(original_data))
        assert review("NP-301", "check")[1]["check"]["checks"][0]["observed"] == "hold"
        revision.write_text(original_plan)
        cloud = review("NP-301", "check")[1]["check"]
        assert cloud["passed"] and len(cloud["checks"]) == 6
        assert review("NP-301", "signoff", outcome="accept", note="Review staging coverage before enforcement.")[0] == 200

        assert review("NP-204", "finding", **finding)[0] == 200
        revision = handoff_path / "kubernetes" / "revision.json"
        good_pod = revision.read_text()
        unsafe_pod = json.loads(good_pod)
        unsafe_pod["pod"]["privileged"] = True
        unsafe_pod["identity"].pop("automount_token")
        revision.write_text(json.dumps(unsafe_pod))
        assert {r["title"] for r in review("NP-204", "check")[1]["check"]["checks"] if not r["passed"]} == {"pod.privileged", "identity.automount_token"}
        revision.write_text(good_pod)
        assert review("NP-204", "check")[1]["check"]["passed"]
        state = call("/api/novaops")[1]
        assert state["records"]["handoff:NP-201"]["signoff"]["outcome"] == "accept"
        career = state["career"]
        assert state["records"]["role"]["id"] == "consultant"
        assert [level["id"] for level in career["levels"]] == ["junior", "engineer", "senior", "professional"]
        assert len(career["areas"]) == 10
        assert len(career["roles"]) == 11
        assert career["consulting"]["role"] == "consultant"
        assert career["systems"]["role"] == "systems"
        assert len(career["systems"]["capabilities"]) == 8
        assert len(career["consulting"]["capabilities"]) == 8
        assert {task["id"] for task in career["tasks"] if task["available"]} == {
            "NP-101", "NP-102", "NP-103", "NP-201", "NP-202", "NP-204", "NP-301", "NP-303", "NP-304", "NP-305", "NP-502", "IR-07", "REL-12", "AI-01", "TRIAGE"
        }
        assert set(state["workbooks"]) == {task["id"] for task in career["tasks"] if not task["available"]}
        for _, _, steps in state["workbooks"].values():
            assert len(steps) >= 2
            assert all(len(step) in {2, 4} and all(step) for step in steps)
        assert any(len(step) == 4 and "np-207_review.py" in step[2]
                   for step in state["workbooks"]["NP-207"][2])
        assert call("mission", {"mission": "SYS-101", "status": "Manual review required"})[0] == 400
        assert call("mission", {"mission": "SYS-101", "status": "In progress", "evidence": "File owner review"})[0] == 200
        assert call("/api/novaops")[1]["records"]["mission:SYS-101"]["evidence"] == "File owner review"
        state = call("/api/novaops")[1]
        task_ids = [task["id"] for task in career["tasks"]]
        assert len(task_ids) == len(set(task_ids))
        journey = state["journey"]
        assert journey["stages"][0]["tasks"][0] == "NP-201"
        assert [stage["id"] for stage in journey["stages"]] == ["P0", "P1", "P2", "P3"]
        assigned = [item for stage in journey["stages"] for item in stage["tasks"]] + journey["outside"]
        assert sorted(assigned) == sorted(task_ids)
        assert sorted(item for level in state["training_levels"] for item in level["tasks"]) == sorted(task_ids)
        earned = state["records"]["level-achievements"]
        assert earned["NP-201"] == "checked" and earned["NP-101"] == "manual"
        assert earned["REL-12"] == "checked"  # Successful historical run.
        assert "SYS-101" not in earned  # A draft stays a draft.
        assert all(set(question) == {"prompt", "choices"} for question in journey["diagnostic"])
        assert call("career-diagnostic", {"answers": [False, 2, 0]})[0] == 400
        result = call("career-diagnostic", {"answers": [0, 2, 0]})[1]
        assert [row["passed"] for row in result["results"]] == [False, True, True]
        assert result["results"][0]["review"] == "NP-101"
        assert call("career-priorities", {"tasks": ["NP-201"]})[0] == 400
        assert call("career-priorities", {"tasks": ["NP-308"]})[1]["tasks"] == ["NP-308"]
        state = call("/api/novaops")[1]
        assert set(state["briefs"]) == set(task_ids)
        assert all(len(brief) == 7 and all(brief) for brief in state["briefs"].values())
        assert state["first_commands"]["SYS-101"][0] == "ls -l app/app.py"
        skills = {entry[0] for entry in career["consulting"]["capabilities"]}
        for index, task in enumerate(career["tasks"]):
            assert task["task"] and task["evidence"]
            note = task["consulting"]
            assert note["task"] and note["artifact"] and note["review"] and set(note["skills"]) <= skills
            assert all(required in task_ids[:index] for required in task["requires"])
        assert {case["id"] for case in state["simulations"]} == {"IR-07", "REL-12", "AI-01", "NP-305", "NP-502"}
        for case in state["simulations"]:
            for stage in case["stages"]:
                assert "expected" not in stage and "required" not in stage
                assert all("feedback" not in choice for choice in stage["options"])
        assert state["records"]["sim:REL-12"]["complete"]
        assert len(state["competencies"]) == 10
        assert all("decision" not in alert and "feedback" not in alert for alert in state["triage"])
        assert state["records"]["triage"]["results"][2]["reason"] == answers[2]["reason"]
        assert next(t for t in state["academy"]["tickets"] if t["id"] == "DEV-102")["note"] == "Existing academy note"
        assert len(state["missions"]) == 3
        for mission in state["missions"]:
            assert len(mission["lesson"]) >= 4
            assert any(step["command"] and step["flags"] for step in mission["lesson"])
            assert all(step["expect"] and step["troubleshoot"] and step["evidence"] for step in mission["lesson"])
        assert {row["status"] for row in state["roadmap"]} == {"Implemented", "Planned"}
        assert {row["id"] for row in state["roadmap"] if row["status"] == "Implemented"} == {
            task["id"] for task in career["tasks"] if task["available"]
        }
        assert state["records"]["mission:NP-101"]["evidence"] == "Route trace"
        assert call("/api/novaops/export")[1]["records"] == state["records"]
    finally:
        server.shutdown()
        worker.join()
        server.server_close()
    assert novaops.overview()["records"]["preferences"]["goal"] == "IAM"


def test_cloud_check_scopes_exact_synthetic_resource(tmp_path, monkeypatch):
    monkeypatch.setattr(novaops, "ROOT", tmp_path)
    path = tmp_path / "lab" / "novaops" / "release-role.json"
    path.parent.mkdir(parents=True)
    baseline = Path(lab_dashboard.ROOT) / "lab" / "novaops" / path.name
    path.write_bytes(baseline.read_bytes())
    assert not novaops.verify("NP-103")["passed"]
    policy = json.loads(path.read_text())
    policy["Statement"][0]["Action"] = "s3:GetObject"
    path.write_text(json.dumps(policy))
    assert not novaops.verify("NP-103")["passed"]
    policy["Statement"][0]["Resource"] = "arn:aws:s3:::novapay-training/releases/*"
    path.write_text(json.dumps(policy))
    assert novaops.verify("NP-103")["passed"]
    policy["Statement"].append({"Effect": "Allow", "Action": "s3:*", "Resource": "*"})
    path.write_text(json.dumps(policy))
    assert not novaops.verify("NP-103")["passed"]


def test_open_levels_require_evidence_and_persist(tmp_path, monkeypatch):
    monkeypatch.setattr(academy, "DB", tmp_path / "learner.sqlite3")
    state = novaops.overview()
    levels = state["training_levels"]
    assert state["records"]["level-achievements"] == {}
    with pytest.raises(ValueError, match="evidence"):
        novaops.save("level-complete", {"mission": "SYS-101"})

    def submit(task):
        novaops.save("mission", {"mission": task, "status": "Manual review required",
                                 "evidence": "Local evidence for manual review."})

    def store_records(values):
        with closing(novaops.database()) as db, db:
            db.executemany("INSERT OR REPLACE INTO novaops VALUES (?, ?)",
                           [(key, json.dumps(value)) for key, value in values.items()])

    submit("NP-207")
    assert novaops.save("level-complete", {"mission": "NP-207"}) == {"NP-207": "manual"}

    submit("SYS-101")
    assert novaops.save("level-complete", {"mission": "SYS-101"}) == {"NP-207": "manual", "SYS-101": "manual"}
    assert novaops.save("level-complete", {"mission": "SYS-101"}) == {"NP-207": "manual", "SYS-101": "manual"}

    store_records({"level-achievements": {id: "checked" for id in levels[0]["tasks"] if id != "NP-103"}})
    submit("NP-103")
    with pytest.raises(ValueError, match="evidence"):
        novaops.save("level-complete", {"mission": "NP-103"})
    store_records({"check:NP-103": {"passed": True}})
    earned = novaops.save("level-complete", {"mission": "NP-103"})
    assert set(earned) == set(levels[0]["tasks"])
    assert novaops.save("level-complete", {"mission": "NP-207"})["NP-207"] == "manual"
    assert novaops.overview()["records"]["level-achievements"]["NP-207"] == "manual"
