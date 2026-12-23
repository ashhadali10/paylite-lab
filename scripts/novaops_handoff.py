"""Local, offline PR exercises. Verification treats fixtures as data only."""

import argparse
import hashlib
import json
from difflib import unified_diff
from inspect import getsource
from pathlib import Path

from scripts.novaops_cloud_guardrail import CLOUD_REVIEW, guardrail_checks, plan_decision


ROOT = Path(__file__).resolve().parents[1] / "lab" / "novaops" / "handoffs"

from scripts.novaops_kubernetes import KUBERNETES_REVIEW, matches_control, workload_checks

REVIEWS = {
    "NP-204": KUBERNETES_REVIEW,
    "NP-301": CLOUD_REVIEW,
    "NP-201": {
        "folder": "receipt",
        "title": "PayLite receipt export ka security review",
        "file": "receipt-fields.json",
        "branch": "feature/receipt-issued-at",
        "author": "Hina",
        "role": "Software Developer",
        "minutes": 30,
        "prepared": "Hina ne customer receipt export mein issue date add karne ki request li. Feature branch ab security review ke liye ready hai.",
        "why": "Receipt customer-facing boundary cross karti hai. Finance ko issue date chahiye aur Support ki internal routing information sirf staff ke liye hai.",
        "responsibility": "Diff aur data classification ko compare karein. Changed field ka reference, business impact aur focused regression expectation likhein. Phir developer ki revision verify karein.",
        "theory": "Allowlist woh explicitly approved fields hain jo export mein ja sakti hain. New business field add karte waqt data owner ka approval aur output contract alag confirm karein.",
        "flow": ["PayLite receipt record", "Allowlist mapper", "Customer JSON"],
        "context": [
            ("Product ka request", "Customer ko receipt ID, amount, currency aur issue date dikhani hai. Existing clients amount ko minor units mein expect karte hain."),
            ("Data classification", "Customer approved: receipt_id, total_minor, currency, issued_at. Staff-only: support_queue_ref. Baqi internal metadata default se export scope se bahar hai."),
            ("Code contract", "render_receipt approved configuration se explicit keys select karta hai. Missing optional field par output mein placeholder create nahi hota."),
        ],
        "hint": "Har added key ko customer approved fields se compare karein. Business feature ko preserve rakhne ka test bhi propose karein.",
        "revision_message": "Hina ne customer-facing contract se allowlist dobara align ki. Ab revised fields aur date/amount compatibility aap review karein.",
        "scope": "Local synthetic receipts aur read-only diffs. Check revised JSON data par local exporter chalata hai. Browser mein koi service request, remote PR ya real customer data use nahi hota.",
        "handoff": "Apne final note mein bata dein kya verify hua, production integration mein kya baqi hai aur code owner kaun hai.",
        "fields": [("reference", "Diff reference · file aur field"), ("impact", "Risk aur customer ya team par asar"),
                   ("test_plan", "Fix ka suggestion aur regression check")],
    },
    "NP-202": {
        "folder": "release",
        "title": "Receipt pipeline ka release gate review",
        "file": "release-policy.json",
        "branch": "platform/receipt-review-gate",
        "author": "Bilal",
        "role": "Platform Engineer",
        "minutes": 35,
        "prepared": "Bilal ne receipt feature ke pull requests par read-only dependency review job ka contract tayyar kiya. Pehli gate proposal security review mein hai.",
        "why": "Team ko confirmed reachable finding rokni hai. Har informational finding par developer flow block karne se reviews aur safe releases delay ho jate hain.",
        "responsibility": "Gate diff aur scanner cases dekhein. Batayein kaunsa result release roke, kaunsa advisory rahe aur scanner khud fail ho to kya ho. Phir revised policy ka replay check karein.",
        "theory": "Scanner signal potential risk zahir karta hai. Gate decision evidence, severity, reachability aur scanner reliability se aata hai. Advisory finding ke liye bhi owner aur follow-up chahiye.",
        "flow": ["Receipt PR", "Dependency job", "Finding review", "Release gate"],
        "context": [
            ("Product ka context", "Receipt feature release lane se guzarta hai. Hosted workflow mein security decision approval aur developer feedback dono record honge."),
            ("Scanner cases", "Clean report, low advisory, unreachable high, reachable high, scanner unavailable. JSON exercise in cases ko offline evaluate karti hai."),
            ("Manager ka constraint", "Confirmed reachable high ko block karein. Lower-risk signals ko visible advisory rakhein. Scanner unavailable ho to manual triage se pehle release hold ho."),
        ],
        "hint": "Finding ka status aur scanner ka run status do alag cheezen hain. Empty successful report aur failed scanner ko same treat na karein.",
        "revision_message": "Bilal ne noisy gate ko reachability aur scanner availability ke hisaab se revise kiya. Replay mein clean, advisory, blocking aur scanner-error cases compare karein.",
        "scope": "Local runner synthetic report cases ko revised JSON policy ke against replay karta hai. GitHub Actions, real scanner, dependency download aur remote runner use nahi hotay.",
        "handoff": "Release owner ke liye gate result, advisory follow-up aur hosted validation ki baqi zaroorat likhein.",
        "fields": [("reference", "Diff reference · gate rule ya scanner case"), ("impact", "Risk aur developer workflow ka asar"),
                   ("test_plan", "Proposed gate aur pass/hold matrix")],
    },
    "NP-303": {
        "folder": "evidence",
        "title": "Receipt release ka control evidence",
        "file": "evidence-policy.json",
        "branch": "governance/receipt-evidence",
        "author": "Sara",
        "role": "Compliance Partner",
        "minutes": 25,
        "prepared": "Sara ne fictional NovaPay control RELEASE-01 ka local evidence template review ke liye bheja. Bilal ke receipt pipeline results is template se link honge.",
        "why": "Release evidence tab traceable hota hai jab approver aur passing check usi revision se related hon jo deploy hui. Purane revision ka pass result current release ka proof nahi.",
        "responsibility": "Fictional control aur policy diff compare karein. Control gap, evidence owner aur failed case ka expected result likhein. Revised template ka local replay karein.",
        "theory": "Control organization ki requirement hai, policy uska rule hai, aur evidence kisi specific waqt aur change par observed result hai. Local sample poori compliance certify nahi karta.",
        "flow": ["Receipt revision", "Gate result", "Approver record", "Evidence register"],
        "context": [
            ("Fictional control RELEASE-01", "Receipt release record mein named approver, passing gate aur wahi revision reference chahiye jo deploy hogi. Fictional retention requirement kam az kam 90 din hai."),
            ("Ownership", "Release Engineering gate evidence banati hai. Release approver change accept karta hai. Sara traceability aur retention ka record review karti hain."),
            ("Audit sample", "Complete record, missing approver, stale revision aur failed gate compare karein. Retention setting ka configured value dekhein."),
        ],
        "hint": "Passing gate ki date dekhne se pehle verify karein ke gate result aur deploy candidate ki revision same hain.",
        "revision_message": "Sara ne gate report ko deployment revision se bind karne ki requirement include ki. Aap incomplete aur stale records ke expected outcomes review karein.",
        "scope": "Yeh fictional internal control hai. Local fixture evaluator record structure aur configured retention inspect karta hai. Production storage, record authenticity aur regulatory compliance verify nahi hoti.",
        "handoff": "Control area, checked evidence, owner aur actual production audit mein baqi observation likhein.",
        "fields": [("reference", "Control reference · rule aur diff line"), ("impact", "Evidence gap aur release par asar"),
                   ("test_plan", "Expected accept/reject cases aur evidence owner")],
    },
    "NP-304": {
        "folder": "sdlc",
        "title": "NovaPay SDLC security standard",
        "file": "sdlc-standard.json",
        "branch": "consulting/paylite-lifecycle-controls",
        "author": "Areeba",
        "role": "Engineering Manager",
        "minutes": 40,
        "prepared": "Areeba ne receipt release ke recent handoffs se PayLite ke liye company standard ka draft banwaya. Bilal ne existing build policy aur Sara ne approval evidence convention provide ki.",
        "why": "Build stage ka passing gate poore lifecycle ka substitute nahi. Client ko pata hona chahiye ke kis phase mein kaunsa control, evidence aur owner required hai.",
        "responsibility": "Draft ko SDLC architecture aur client constraints ke against review karein. Gap, owner, testing location aur exception policy explain karein. Revised standard ka local contract check chalayein.",
        "theory": "Policy ka rule observable hona chahiye. Mandatory gate deployment rok sakti hai; review control documented human decision mangta hai. Tool sirf signal deta hai, accountable owner baqi decision karta hai.",
        "flow": ["Plan / Code", "Build / Test", "Release / Deploy", "Operate / Monitor"],
        "context": [
            ("Client SDLC architecture", "Product plan ka risk owner hai. AppSec source aur test guidance own karta hai. Platform isolated build aur staged deploy own karta hai. Release owner revision approval rakhta hai. SRE operate aur customer SLO monitor karta hai."),
            ("Testing strategy", "SAST source aur SCA dependencies ka PR signal dete hain. DAST authorized staging app ko observe karta hai. IAST approved instrumented staging runtime ki test coverage par depend karta hai. Pentest report ka review authorized findings aur retest evidence tak limited hai."),
            ("Client exception rule", "Fictional waiver ka accountable owner aur expiry hoga. Default exception window 14 din se zyada nahi. Reapproval required hai; unlimited waiver allowed nahi."),
            ("Official reading", "NIST SSDF ko secure practices ko existing SDLC mein integrate karne ki reading ke liye use karein. Yeh NovaPay ka local standard hai, SSDF conformity audit nahi."),
        ],
        "hint": "Pipeline ka happy path parh kar ruk na jayein. Monitor phase, IAST environment aur waiver expiry ko separately compare karein.",
        "revision_message": "Areeba ne missing lifecycle ownership aur testing boundaries revise karwai hain. Ab eight phases, test trigger aur exception expiry verify karein.",
        "scope": "Saare records local aur synthetic hain. Verifier policy contract check karta hai. Koi actual scanner, test target, penetration test, CI deploy ya compliance certification nahi chalti.",
        "handoff": "Leadership ke liye top control gap, uska owner aur rollout ka pehla action likhein. Staging follow-up ko separate rakhein.",
        "fields": [("reference", "Phase ya testing rule ka diff reference"), ("impact", "Owner, exposure aur client workflow par asar"),
                   ("test_plan", "Expected controls aur exception validation plan")],
    },
}


def read_snapshot(case, name):
    path = ROOT / case["folder"] / (name + ".json")
    if not path.is_file() or path.resolve() != path:
        raise ValueError("Training fixture nahi mili.")
    with path.open(encoding="utf-8") as stream:
        text = stream.read(16001)
    if len(text) > 16000:
        raise ValueError("Training fixture size ki hadd se bari hai.")
    return text


def review_public():
    return {key: {field: review[field] for field in ("title", "author", "role", "minutes", "prepared", "why", "responsibility")}
            for key, review in REVIEWS.items()}


def difference(old, new, file, left, right):
    return "".join(unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                fromfile=f"{left}/{file}", tofile=f"{right}/{file}"))


def workspace(review_id, record):
    case = REVIEWS[review_id]
    proposal = read_snapshot(case, "proposal")
    base = read_snapshot(case, "base")
    content = {**case, "id": review_id, "repo": "PayLite · local training repo", "base_branch": "main",
               "path": f"lab/novaops/handoffs/{case['folder']}",
               "proposal_diff": difference(base, proposal, case["file"], "main", case["branch"]),
               "proposal": proposal, "progress": record}
    runner = REVIEW_RUNNERS[review_id][0]
    content["code"] = getsource(runner)
    if record.get("finding"):
        revised = read_snapshot(case, "revision")
        content["revised"] = revised
        content["revision_diff"] = difference(proposal, revised, case["file"], "proposal", "developer-revision")
    else:
        content.pop("revision_message")
    return content


def render_receipt(fields, receipt):
    return {name: receipt[name] for name in fields if name in receipt}


def receipt_checks(policy):
    fields = policy.get("fields")
    if (not isinstance(fields, list) or any(not isinstance(field, str) for field in fields)
            or len(set(fields)) != len(fields)):
        raise ValueError("Fields mein unique field names ki list honi chahiye.")
    record = dict(receipt_id="demo-018", total_minor=1250, currency="PKR", issued_at="2026-12-23",
                  support_queue_ref="DEMO-QUEUE", _internal_marker="DEMO")
    output = render_receipt(fields, record)
    public = {"receipt_id", "total_minor", "currency", "issued_at"}
    original = {key: record[key] for key in ("receipt_id", "total_minor", "currency")}
    without_date = {key: value for key, value in record.items() if key != "issued_at"}
    return [
        ("Customer contract", set(fields) == public, ", ".join(fields) or "(koi field nahi)", ", ".join(sorted(public))),
        ("Amount aur currency preserve", all(output.get(key) == value for key, value in original.items()),
         json.dumps({key: output.get(key) for key in original}), json.dumps(original)),
        ("Issue date export", output.get("issued_at") == record["issued_at"], str(output.get("issued_at")), record["issued_at"]),
        ("Missing optional date", "issued_at" not in render_receipt(fields, without_date),
         "Field omit hua" if "issued_at" not in render_receipt(fields, without_date) else "Unexpected date field", "Field omit hua"),
        ("Internal fields bahar rahein", not (set(output) - public), ", ".join(sorted(set(output) - public)) or "Koi extra field nahi", "Koi extra field nahi"),
    ]


def gate_decision(policy, scanner_ok, findings):
    if not scanner_ok:
        return policy["scanner_failure"]
    if not findings:
        return "allow"
    if policy["finding_gate"] == "block_all":
        return "block"
    if policy["finding_gate"] == "block_reachable_high" and any(
        severity in {"high", "critical"} and reachable for severity, reachable in findings
    ):
        return "block"
    return "advisory"


def release_checks(policy):
    if (policy.get("finding_gate") not in ("advisory", "block_all", "block_reachable_high")
            or policy.get("scanner_failure") not in ("advisory", "hold")):
        raise ValueError("Finding gate aur scanner failure mode check karein.")
    scenarios = [
        ("Clean scanner report", True, [], "allow"),
        ("Low finding", True, [("low", True)], "advisory"),
        ("Unreachable high finding", True, [("high", False)], "advisory"),
        ("Reachable high finding", True, [("low", True), ("high", True)], "block"),
        ("Critical reachable finding", True, [("critical", True)], "block"),
        ("Scanner waqai fail hua", False, [], "hold"),
    ]
    results = [("Review job authority", policy.get("on") == "pull_request" and policy.get("permissions") == "contents:read",
                f"{policy.get('on')} / {policy.get('permissions')}", "pull_request / contents:read")]
    for title, ok, findings, expected in scenarios:
        observed = gate_decision(policy, ok, findings)
        results.append((title, observed == expected, observed, expected))
    return results


def evidence_decision(policy, record):
    if policy["require_approver"] and not record["approver"]:
        return "reject"
    if policy["require_matching_revision"] and record["revision"] != record["checked_revision"]:
        return "reject"
    if policy["require_passed_gate"] and record["gate"] != "pass":
        return "reject"
    return "accept"


def audit_checks(policy):
    for key in ("require_approver", "require_matching_revision", "require_passed_gate"):
        if type(policy.get(key)) is not bool:
            raise ValueError("Control flags boolean honi chahiye.")
    retention = policy.get("retention_days")
    if type(retention) is not int or retention < 1:
        raise ValueError("Retention days positive integer honi chahiye.")
    valid = {"approver": "demo-release-owner", "revision": "demo-receipt-v2",
             "checked_revision": "demo-receipt-v2", "gate": "pass"}
    cases = [
        ("Complete release record", {}, "accept"),
        ("Approver missing", {"approver": ""}, "reject"),
        ("Doosri revision ki report", {"checked_revision": "demo-receipt-v1"}, "reject"),
        ("Gate failed", {"gate": "fail"}, "reject"),
    ]
    results = [("Configured retention", retention >= 90, str(retention), "kam az kam 90 din")]
    for title, change, expected in cases:
        observed = evidence_decision(policy, {**valid, **change})
        results.append((title, observed == expected, observed, expected))
    return results


LIFECYCLE = {
    "plan": ("Product", "security_acceptance", "risk_record", "review"),
    "code": ("AppSec", "peer_review", "review_record", "review"),
    "build": ("Platform", "isolated_build_identity", "build_provenance", "enforce"),
    "test": ("AppSec", "risk_based_testing", "test_matrix", "enforce"),
    "release": ("Release", "bound_approval", "revision_approval", "enforce"),
    "deploy": ("Platform", "staged_rollout", "rollback_plan", "enforce"),
    "operate": ("SRE", "recovery_ownership", "runbook", "review"),
    "monitor": ("SRE", "evaluate_customer_slo", "threshold_review", "review"),
}


def assess_stage(actual, expected):
    keys = ("owner", "control", "evidence", "mode")
    observed = tuple(actual.get(key) for key in keys) if isinstance(actual, dict) else ()
    return (
        observed == expected,
        " / ".join(str(item) for item in observed) if observed else "Stage contract missing",
        " / ".join(expected),
    )


def sdlc_checks(policy):
    stages, testing, waiver = (policy.get(key) for key in ("stages", "testing", "exception"))
    if any(not isinstance(item, dict) for item in (stages, testing, waiver)):
        raise ValueError("Lifecycle, testing aur exception ke JSON objects darkaar hain.")
    results = [(phase.title(), *assess_stage(stages.get(phase), expected)) for phase, expected in LIFECYCLE.items()]
    expected_tests = {"SAST": "pull_request", "SCA": "pull_request", "DAST": "authorized_staging",
                      "IAST": "instrumented_staging", "PENTEST_REPORT": "authorized_review"}
    for label, scope in expected_tests.items():
        actual_scope = testing.get(label)
        results.append((label + " scope", actual_scope == scope, str(actual_scope), scope))
    expiry = waiver.get("max_days")
    valid_waiver = waiver.get("require_owner") is True and type(expiry) is int and 1 <= expiry <= 14
    results.append(("Risk waiver", valid_waiver, f"owner={waiver.get('require_owner')} / days={expiry}",
                    "Named owner aur 1–14 din expiry"))
    return results


REVIEW_RUNNERS = {
    "NP-204": (matches_control, workload_checks),
    "NP-301": (plan_decision, guardrail_checks),
    "NP-201": (render_receipt, receipt_checks),
    "NP-202": (gate_decision, release_checks),
    "NP-303": (evidence_decision, audit_checks),
    "NP-304": (assess_stage, sdlc_checks),
}


def unique_keys(pairs):
    value = dict(pairs)
    if len(pairs) != len(value):
        raise ValueError("Duplicate JSON keys remove karein.")
    return value


def run_review_check(review_id):
    try:
        contents = read_snapshot(REVIEWS[review_id], "revision")
        policy = json.loads(contents, object_pairs_hook=unique_keys)
        if not isinstance(policy, dict):
            raise ValueError("Fixture mein JSON object darkaar hai.")
        checks = REVIEW_RUNNERS[review_id][1](policy)
        return {"revision_id": hashlib.sha256(contents.encode("utf-8")).hexdigest(),
                "passed": all(check[1] for check in checks),
                "checks": [dict(zip(("title", "passed", "observed", "expected"), check)) for check in checks]}
    except (OSError, ValueError) as error:
        explanation = (f"JSON syntax error · line {error.lineno}, column {error.colno}" if isinstance(error, json.JSONDecodeError)
                       else "Fixture parhi nahi ja saki." if isinstance(error, OSError) else str(error))
        return {"passed": False, "checks": [], "error": explanation}


def main():
    parser = argparse.ArgumentParser(description="NovaPay local PR verification")
    parser.add_argument("action", choices=["check"])
    parser.add_argument("review", choices=REVIEWS)
    args = parser.parse_args()
    result = run_review_check(args.review)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
