"""Sequential training levels and the evidence required for each achievement."""

LEVELS = (
    {
        "id": "level-1", "title": "Security Foundations", "rank": "Junior Security Analyst",
        "difficulty": "Apprentice",
        "summary": "PayLite ka PR review karein, findings prioritize karein aur access ko zaroorat tak mehdood rakhein.",
        "tasks": ("NP-201", "NP-101", "SYS-101", "TRIAGE", "NP-206", "NP-102", "NP-103"),
    },
    {
        "id": "level-2", "title": "Application & Web Security", "rank": "Mid-Level AppSec & Web Security Specialist",
        "difficulty": "Practitioner",
        "summary": "Source aur API controls ka retest karein, release gate review karein aur evidence owner ko hand off karein.",
        "tasks": ("NP-207", "NP-208", "REL-12", "NP-202", "NP-203", "NP-304", "IR-07", "NP-303"),
    },
    {
        "id": "level-3", "title": "Cloud-Native DevSecOps", "rank": "Senior DevSecOps & Kubernetes Security Engineer",
        "difficulty": "Practitioner",
        "summary": "Build provenance, cloud guardrails aur Kubernetes workload controls ko staged rollout ke evidence se jorein.",
        "tasks": ("NP-309", "NP-204", "NP-301", "NP-302", "SYS-102", "SYS-103", "SYS-104", "NP-305", "NP-502", "NP-501"),
    },
    {
        "id": "level-4", "title": "Security Assurance & AI", "rank": "Principal Offensive & AI Security Expert",
        "difficulty": "Expert",
        "summary": "Security assessment ke evidence ka jaiza lein, AI guardrails evaluate karein aur portfolio defend karein.",
        "tasks": ("AI-01", "NP-401", "NP-307", "NP-308", "NP-306", "NP-402", "SYS-105", "NP-601"),
    },
)

LEVEL_BY_TASK = {task: index for index, level in enumerate(LEVELS) for task in level["tasks"]}


def completion_proof(task, records, *, handoffs, simulations, checks, triage_count):
    """Return the existing evidence type. A manual submission is not a verified result."""
    if task in handoffs:
        review = records.get(f"handoff:{task}", {})
        if (review.get("signoff") or {}).get("outcome") == "accept" and (review.get("check") or {}).get("passed"):
            return "checked"
    elif task == "TRIAGE":
        if records.get("triage", {}).get("score") == triage_count:
            return "checked"
    elif task in simulations:
        run = records.get(f"sim:{task}", {})
        if any(entry.get("complete") and entry.get("attempts") and all(
                attempt.get("expected") and not attempt.get("missing") for attempt in entry["attempts"]
        ) for entry in (run, *run.get("history", []))):
            return "checked"
    else:
        mission = records.get(f"mission:{task}", {})
        if (mission.get("status") in {"Submitted", "Manual review required", "Completed with limitations"}
                and mission.get("evidence", "").strip()):
            if task not in checks:
                return "manual"
            if records.get(f"check:{task}", {}).get("passed"):
                return "checked"
    return None
