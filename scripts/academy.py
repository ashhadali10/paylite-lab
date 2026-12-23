"""Persistent local academy state and curated enterprise exercises."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB = Path(os.environ.get("PAYLITE_ACADEMY_DB", Path(__file__).resolve().parents[1] / "audit" / "academy.sqlite3"))

TICKETS = [
    {"id": "DEV-102", "role": "DevSecOps", "level": "Junior", "title": "Privileged pull request pipeline", "system": "GitHub Actions", "priority": "P1", "minutes": 100,
     "context": "External PR data publish workflow tak pohanch sakta hai. Review aur release trust boundary samjho.",
     "objective": "Untrusted input ko privileged publish job se separate karo; CI failure release roke.",
     "steps": ["Event trigger aur checkout SHA trace karo.", "Job permissions, secrets, aur dependencies map karo.", "Review permissions aur publish authority ka expected scope compare karo.", "Change request aur residual risk likho."],
     "evidence": ["Trust boundary diagram", "Workflow diff", "Failed gate log", "Successful safe release", "Review note"],
     "controls": ["NIST SSDF", "SLSA", "OWASP SAMM"], "file": ".github/workflows/verify.yml"},
    {"id": "ARCH-301", "role": "Security", "level": "Senior", "title": "Release gate architecture", "system": "Platform", "priority": "P2", "minutes": 180,
     "context": "Security gates release delay kar rahe hain. Product team expedited releases chahti hai.",
     "objective": "Risk-based gate lanes, exception expiry, telemetry aur rollback design karo.",
     "steps": ["Failure data aur business SLO collect karo.", "Do viable designs aur tradeoffs compare karo.", "Pilot criteria, guardrails, aur rollback define karo.", "Decision record ko engineering aur risk audience ke liye likho."],
     "evidence": ["ADR", "Threat model", "Pilot metrics", "Exception design", "Stakeholder memo"],
     "controls": ["ISO 27001", "NIST SSDF", "DORA ICT risk"], "file": "docs/engineering/review-brief.md"},
]

RESEARCH = [
    {"week": 1, "title": "The Protection of Information in Computer Systems", "authors": "Saltzer and Schroeder", "url": "https://web.mit.edu/Saltzer/www/publications/protection/", "focus": "Least privilege, complete mediation, aur economy of mechanism ko CI/IAM par apply karo.", "experiment": "NP-103 mein kaunsa artifact scope role ko chahiye? Allowed resource aur baqi scope compare karo."},
    {"week": 2, "title": "A Note on the Confinement Problem", "authors": "Butler Lampson", "url": "https://dl.acm.org/doi/10.1145/362375.362389", "focus": "Compromised CI runner ke data exfiltration paths map karo.", "experiment": "DEV-102 mein runner egress aur secret exposure ka model banao."},
    {"week": 3, "title": "BeyondCorp: A New Approach to Enterprise Security", "authors": "Google", "url": "https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/", "focus": "Network location aur workload identity ke trust assumptions compare karo.", "experiment": "K8S-201 mein service identity aur network policy ka gap dhoondo."},
    {"week": 4, "title": "Implementation of DevSecOps for a Microservices-based Application with Service Mesh", "authors": "NIST SP 800-204C", "url": "https://csrc.nist.gov/pubs/sp/800/204/c/final", "focus": "Application, infrastructure, policy, aur observability as code ka relation samjho.", "experiment": "IR-203 ke detection aur remediation ko pipeline change mein map karo."},
]


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("CREATE TABLE IF NOT EXISTS progress (ticket TEXT PRIMARY KEY, status TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', updated TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS evidence (id INTEGER PRIMARY KEY, ticket TEXT NOT NULL, label TEXT NOT NULL, body TEXT NOT NULL, created TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS research (week INTEGER PRIMARY KEY, response TEXT NOT NULL, updated TEXT NOT NULL)")
    return db


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def overview():
    with connect() as db:
        progress = {r["ticket"]: dict(r) for r in db.execute("SELECT * FROM progress")}
        counts = {r["ticket"]: r["n"] for r in db.execute("SELECT ticket, COUNT(*) n FROM evidence GROUP BY ticket")}
        research = {r["week"]: dict(r) for r in db.execute("SELECT * FROM research")}
    return {"tickets": [{**t, "status": progress.get(t["id"], {}).get("status", "queued"), "note": progress.get(t["id"], {}).get("note", ""), "evidence_count": counts.get(t["id"], 0)} for t in TICKETS], "research": [{**p, "response": research.get(p["week"], {}).get("response", "")} for p in RESEARCH]}


def update_ticket(ticket, payload):
    if ticket not in {t["id"] for t in TICKETS}:
        raise ValueError("Unknown ticket")
    status = payload.get("status")
    if status not in {"queued", "investigating", "change proposed", "verification", "review", "needs revision", "completed"}:
        raise ValueError("Invalid status")
    note = payload.get("note", "")
    if not isinstance(note, str) or len(note) > 10000:
        raise ValueError("Note must be text under 10000 characters")
    with connect() as db:
        db.execute("INSERT INTO progress(ticket,status,note,updated) VALUES(?,?,?,?) ON CONFLICT(ticket) DO UPDATE SET status=excluded.status,note=excluded.note,updated=excluded.updated", (ticket, status, note, now()))


def add_evidence(ticket, payload):
    if ticket not in {t["id"] for t in TICKETS}:
        raise ValueError("Unknown ticket")
    label, body = payload.get("label"), payload.get("body")
    if not isinstance(label, str) or not isinstance(body, str) or not label.strip() or not body.strip() or len(label) > 120 or len(body) > 10000:
        raise ValueError("Evidence needs a label and body within size limits")
    with connect() as db:
        db.execute("INSERT INTO evidence(ticket,label,body,created) VALUES(?,?,?,?)", (ticket, label.strip(), body.strip(), now()))


def evidence(ticket):
    if ticket not in {t["id"] for t in TICKETS}:
        raise ValueError("Unknown ticket")
    with connect() as db:
        return [dict(r) for r in db.execute("SELECT * FROM evidence WHERE ticket=? ORDER BY id DESC", (ticket,))]


def save_research(week, payload):
    if week not in {p["week"] for p in RESEARCH}:
        raise ValueError("Unknown research week")
    response = payload.get("response")
    if not isinstance(response, str) or len(response) > 20000:
        raise ValueError("Response must be text under 20000 characters")
    with connect() as db:
        db.execute("INSERT INTO research(week,response,updated) VALUES(?,?,?) ON CONFLICT(week) DO UPDATE SET response=excluded.response,updated=excluded.updated", (week, response, now()))
