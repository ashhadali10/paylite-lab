"""Local learner state and bounded static checks for NovaOps."""

import json
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.academy import connect, now, overview as academy_overview
from scripts.novaops_career import COMPETENCIES, RESOURCES, TRIAGE
from scripts.novaops_content import GLOSSARY, MISSIONS, PLACEMENT, ROADMAP

from scripts.novaops_levels import LEVELS, LEVEL_BY_TASK, completion_proof
from scripts.novaops_journey import DIAGNOSTIC, OUTSIDE, SKILLS, STAGES
from scripts.novaops_briefs import BRIEFS, FIRST_COMMANDS
from scripts.novaops_workbooks import WORKBOOKS
from scripts.novaops_lessons import LESSONS
from scripts.novaops_sim import CASES, advance, public_cases
from scripts.novaops_paths import ROLES, career_catalog
from scripts.novaops_handoff import REVIEWS, review_public, run_review_check, workspace

ROOT = Path(__file__).resolve().parents[1]
IDS = {mission["id"] for mission in MISSIONS}
CHECKS = {"NP-102": "review-permissions.json", "NP-103": "release-role.json"}
STATUSES = {"Not started", "In progress", "Submitted", "Manual review required", "Completed with limitations"}


def database():
    db = connect()
    db.execute("CREATE TABLE IF NOT EXISTS novaops (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    return db


LEVEL_RECORD = "level-achievements"


def learner_records(db):
    return {row["key"]: json.loads(row["value"]) for row in db.execute("SELECT * FROM novaops")}


def level_proof(task, records):
    return completion_proof(task, records, handoffs=REVIEWS, simulations=CASES, checks=CHECKS, triage_count=len(TRIAGE))


def initialize_levels(db, records):
    # Called under a write transaction when the record is missing. Existing
    # submissions keep their credit and newer work uses the completion button.
    if LEVEL_RECORD not in records:
        earned = {task: proof for task in LEVEL_BY_TASK if (proof := level_proof(task, records))}
        db.execute("INSERT INTO novaops VALUES (?, ?)", (LEVEL_RECORD, json.dumps(earned)))
        records[LEVEL_RECORD] = earned
    return records[LEVEL_RECORD]


def complete_level_task(task):
    if task not in LEVEL_BY_TASK:
        raise ValueError("Is level ki lab nahi mili")
    with closing(database()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        records = learner_records(db)
        earned = initialize_levels(db, records)
        previous = LEVELS[:LEVEL_BY_TASK[task]]
        if any(item not in earned for level in previous for item in level["tasks"]):
            raise ValueError("Pichlay level ki tamam labs mukammal karein")
        if task in earned:
            return earned
        proof = level_proof(task, records)
        if not proof:
            raise ValueError("Lab ka evidence jama karein aur zaroori check ya sign-off poora karein")
        earned[task] = proof
        db.execute("UPDATE novaops SET value=? WHERE key=?", (json.dumps(earned), LEVEL_RECORD))
        return earned


def overview():
    with closing(database()) as db, db:
        records = learner_records(db)
        if LEVEL_RECORD not in records:
            db.execute("BEGIN IMMEDIATE")
            records = learner_records(db)
            initialize_levels(db, records)
    career = career_catalog(IDS | set(CASES) | set(REVIEWS) | {"TRIAGE"})
    topics = {item["id"]: item["topic"] for item in ROADMAP}
    roadmap = [
        {"id": task["id"], "title": task["title"], "topic": topics.get(task["id"], task["task"]),
         "requires": ", ".join(task["requires"]) or "None", "status": "Implemented" if task["available"] else "Planned"}
        for task in career["tasks"]
    ]
    return {
        "missions": [{**mission, "lesson": LESSONS[mission["id"]]} for mission in MISSIONS], "roadmap": roadmap, "glossary": GLOSSARY,
        "placement": [question[:3] for question in PLACEMENT], "records": records,
        "briefs": BRIEFS, "first_commands": FIRST_COMMANDS, "workbooks": WORKBOOKS, "checks": CHECKS, "statuses": sorted(STATUSES),
        "competencies": COMPETENCIES, "resources": RESOURCES,
        "triage": [{key: row[key] for key in ("id", "title", "source", "signal")} for row in TRIAGE],
        "academy": academy_overview(), "simulations": public_cases(),
        "career": career, "training_levels": LEVELS,
        "journey": {"stages": STAGES, "outside": OUTSIDE, "skills": SKILLS,
                    "diagnostic": [{"prompt": row[2], "choices": row[3]} for row in DIAGNOSTIC]},
        "handoffs": review_public(),
    }


def field(payload, key, limit=10000):
    value = payload.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError(f"Field check karein: {key}")
    return value


def verify(mission):
    if mission not in CHECKS:
        raise ValueError("Is mission ke liye manual review chahiye")
    fixture = ROOT / "lab" / "novaops" / CHECKS[mission]
    criterion = {
        "NP-102": "Contents read allowed hai aur har additional listed permission none hai.",
        "NP-103": "2012-10-17 policy format mein ek Allow statement synthetic releases prefix par s3:GetObject allow karti hai.",
    }[mission]
    try:
        if not fixture.is_file() or fixture.resolve() != fixture:
            raise ValueError("Expected a regular fixture at the documented path")
        with fixture.open(encoding="utf-8") as source:
            raw = source.read(16001)
        if len(raw) > 16000:
            raise ValueError("Fixture exceeds 16000 characters")
        doc = json.loads(raw, object_pairs_hook=unique_object)
        if mission == "NP-102":
            passed = (
                isinstance(doc, dict) and doc.get("contents") == "read"
                and all(value == "none" for key, value in doc.items() if key != "contents")
            )
        else:
            passed = doc == {
                "Version": "2012-10-17",
                "Statement": [{
                    "Effect": "Allow", "Action": "s3:GetObject",
                    "Resource": "arn:aws:s3:::novapay-training/releases/*",
                }],
            }
        result = "Check pass hua" if passed else "Fixture criterion se match nahi hui"
    except (ValueError, OSError) as exc:
        passed, result = False, f"JSON syntax error, line {exc.lineno}, column {exc.colno}" if isinstance(exc, json.JSONDecodeError) else "Fixture path, size aur duplicate keys check karein"
    return {"passed": passed, "result": result, "criterion": criterion, "file": CHECKS[mission], "at": now()}


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return result


def save_simulation(case, body):
    if case not in CASES:
        raise ValueError("Lab nahi mila")
    key = "sim:" + case
    with closing(database()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT value FROM novaops WHERE key=?", (key,)).fetchone()
        value = advance(case, json.loads(row["value"]) if row else None, body)
        db.execute("INSERT INTO novaops VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                   (key, json.dumps(value)))
    return value


def review_workspace(review_id):
    if review_id not in REVIEWS:
        raise KeyError(review_id)
    with closing(database()) as db:
        row = db.execute("SELECT value FROM novaops WHERE key=?", ("handoff:" + review_id,)).fetchone()
    return workspace(review_id, json.loads(row["value"]) if row else {})


def save_review(review_id, body):
    if review_id not in REVIEWS:
        raise ValueError("Review ticket nahi mila")
    action = field(body, "step", 20)
    key = "handoff:" + review_id
    with closing(database()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT value FROM novaops WHERE key=?", (key,)).fetchone()
        state = json.loads(row["value"]) if row else {}
        if action == "finding":
            if state.get("finding"):
                raise ValueError("Finding pehle se save hai. Revised diff kholein.")
            finding = {key: field(body, key, 1600).strip() for key, _ in REVIEWS[review_id]["fields"]}
            if any(len(value) < 12 for value in finding.values()):
                raise ValueError("Har field mein kam az kam 12 haroof ka relevant evidence ya rationale likhein")
            state.update(finding=finding, finding_at=now())
        elif action in {"check", "signoff"}:
            if not state.get("finding"):
                raise ValueError("Revision dekhne aur check chalane se pehle apni finding jama karein")
            current = run_review_check(review_id)
            if action == "check":
                if state.get("check", {}).get("revision_id") != current.get("revision_id") or not current["passed"]:
                    state.pop("signoff", None)
                state["check"] = {**current, "at": now()}
            else:
                saved = state.get("check")
                if not saved or saved.get("revision_id") != current.get("revision_id"):
                    raise ValueError("Revision change ho sakti hai. Local check dobara chalayein")
                outcome = field(body, "outcome", 20)
                note = field(body, "note", 2500).strip()
                if outcome not in {"accept", "request_changes"} or len(note) < 20:
                    raise ValueError("Review ka faisla aur kam az kam 20 haroof ka handoff note dein")
                if outcome == "accept" and not (saved["passed"] and current["passed"]):
                    raise ValueError("Local checks fail hon to changes request karein ya dobara check chalayein")
                state["signoff"] = {"outcome": outcome, "note": note, "at": now()}
        else:
            raise ValueError("Review ka marhala nahi mila")
        db.execute("INSERT INTO novaops VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                   (key, json.dumps(state)))
    return state


def save(action, body):
    if action == "level-complete":
        return complete_level_task(field(body, "mission", 20))
    if action == "handoff":
        return save_review(field(body, "case", 20), body)
    if action == "simulation":
        return save_simulation(field(body, "case", 20), body)
    mission = field(body, "mission", 20)
    if action in {"mission", "check", "recall"} and mission not in IDS and not (action == "mission" and mission in WORKBOOKS):
        raise ValueError("Mission nahi mila")
    key = f"{action}:{mission}" if action in {"mission", "check", "recall"} else action
    if action == "role":
        role = field(body, "role", 30)
        if role not in {row[0] for row in ROLES}:
            raise ValueError("List se job role select karein")
        value = {"id": role}
    elif action == "mission":
        status = field(body, "status", 40)
        if status not in STATUSES:
            raise ValueError("Invalid learner status")
        value = {"status": status, "note": field(body, "note"), "evidence": field(body, "evidence")}
        if status in {"Submitted", "Manual review required", "Completed with limitations"} and not value["evidence"].strip():
            raise ValueError("Submit ya review se pehle evidence likhein")
    elif action == "check":
        value = verify(mission)
    elif action == "triage":
        answers = body.get("answers")
        if not isinstance(answers, list) or len(answers) != len(TRIAGE):
            raise ValueError("Har alert ka decision aur reason dein")
        results = []
        for answer, scenario in zip(answers, TRIAGE):
            if not isinstance(answer, dict):
                raise ValueError("Har alert ka decision aur reason dein")
            decision = field(answer, "decision", 20)
            reason = field(answer, "reason", 1000).strip()
            if decision not in {"block", "close", "investigate"} or not reason:
                raise ValueError("Har alert ka decision aur reason dein")
            correct = decision == scenario["decision"]
            results.append({"id": scenario["id"], "decision": decision, "reason": reason,
                            "matched": correct, "feedback": scenario["feedback"]})
        value = {"results": results, "score": sum(row["matched"] for row in results)}
    elif action == "preferences":
        minutes, days = body.get("minutes"), body.get("days")
        mode = field(body, "mode", 10)
        if type(minutes) is not int or not 5 <= minutes <= 180 or type(days) is not int or not 1 <= days <= 7 or mode not in {"short", "deep"}:
            raise ValueError("5–180 minute, 1–7 din aur parhne ka mode select karein")
        value = {"minutes": minutes, "days": days, "mode": mode, "goal": field(body, "goal", 1000)}
    elif action == "career-priorities":
        tasks = body.get("tasks")
        optional = {task for stage in STAGES[2:] for task in stage["tasks"]} | set(OUTSIDE)
        if (not isinstance(tasks, list) or any(not isinstance(task, str) or task not in optional for task in tasks)
                or len(tasks) != len(set(tasks))):
            raise ValueError("Optional list se alag alag qadam select karein")
        value = {"tasks": tasks}
    elif action == "career-diagnostic":
        answers = body.get("answers")
        if (not isinstance(answers, list) or len(answers) != len(DIAGNOSTIC)
                or any(type(answer) is not int or not 0 <= answer < len(row[3])
                       for row, answer in zip(DIAGNOSTIC, answers))):
            raise ValueError("Har scenario ka jawab dein")
        results = [{"before": row[0], "review": row[1], "passed": answer == row[4], "feedback": row[5]}
                   for row, answer in zip(DIAGNOSTIC, answers)]
        value = {"answers": answers, "results": results}
    elif action == "placement":
        answers = body.get("answers")
        if not isinstance(answers, list) or len(answers) != len(PLACEMENT) or any(type(n) is not int or not 0 <= n < 3 for n in answers):
            raise ValueError("Har sawal ka jawab dein")
        weak = [row[0] for row, answer in zip(PLACEMENT, answers) if row[3] != answer]
        value = {"score": len(PLACEMENT) - len(weak), "weak": weak}
    elif action == "recall":
        rating = field(body, "rating", 10)
        if rating not in {"again", "recalled"}:
            raise ValueError("Recall result select karein")
        interval = 1 if rating == "again" else 3
        value = {"rating": rating, "due": (datetime.now(timezone.utc) + timedelta(days=interval)).date().isoformat()}
    elif action == "reflection":
        week = datetime.now(timezone.utc).strftime("%G-W%V")
        key = f"reflection:{week}"
        value = {"text": field(body, "text")}
    else:
        raise ValueError("Yeh action available nahi")
    value["updated"] = now()
    with closing(database()) as db, db:
        db.execute("INSERT INTO novaops VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(value)))
    return value
