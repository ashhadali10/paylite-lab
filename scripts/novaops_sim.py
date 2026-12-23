"""Offline decision labs with inspectable evidence and deterministic consequences."""

import argparse
from datetime import datetime, timezone

from scripts.novaops_consulting import CONSULTING_CASES, CONSULTING_MODELS


def artifact(key, title, description, content):
    return {"id": key, "title": title, "description": description, "content": content}


def option(key, title, feedback, effect):
    return {"id": key, "title": title, "feedback": feedback, "effect": effect}


def stage(title, clock, task, lesson, artifacts, options, expected, required, hints):
    return dict(title=title, clock=clock, task=task, lesson=lesson, artifacts=artifacts,
                options=options, expected=expected, required=required, hints=hints)


CASES = {
    "IR-07": {
        "title": "Checkout ka canary incident",
        "category": "Incident response",
        "team": "Payments Platform · On-call",
        "minutes": 35,
        "icon": "pulse",
        "summary": "Health check green hai. Naye checkout version ke baad payment failures barh rahe hain. Pata lagayein kisko asar hua aur recovery prove karein.",
        "preflight": "NP-101 ki liveness aur trust boundary samajh honi chahiye. Browser kaafi hai. CLI optional hai.",
        "map": ["Checkout client", "Traffic splitter", "Stable / Canary", "Payment adapter"],
        "artifact": "Incident timeline, rollback rationale aur recovery handoff",
        "context": "10:07 UTC par Support ne checkout failures escalate kiye. Aap incident lead ki madad kar rahe hain. 10:00 par v42 ko 10% traffic mila tha. Healthy baseline v41 hai.",
        "boundary": "Saara telemetry, timestamps aur customer impact synthetic hain. Routing decisions sirf simulator mein apply hote hain. Real production mein incident commander, approved runbook aur change log chahiye.",
        "stages": [
            stage(
                "Failure ki had pehchanein", "10:07 UTC",
                "Kis cohort par asar hai, aur aapka pehla operational action kya hoga?",
                "Aggregate dashboard ka blended result stable traffic ki wajah se sharp canary failure chhupa sakta hai. Error rate ke numerator aur denominator ko aik hi window aur cohort mein compare karein.",
                [
                    artifact("checkout", "Checkout results", "10:05–10:07 ka per-version breakdown.", "version,requests,http_5xx,p95_ms\nv41-stable,900,9,190\nv42-canary,100,30,970"),
                    artifact("rollout", "Deploy timeline", "Traffic split aur change window.", "09:58Z v41 stable, 100% traffic\n10:00Z v42 canary, 10% traffic\n10:05Z checkout 5xx alert\n10:07Z Support escalated"),
                    artifact("probe", "Pod liveness", "Process probe ka snapshot. Isay customer checkout result se compare karein.", "GET /health    v41 200\nGET /health    v42 200\ncheck_scope=process_response"),
                ],
                [
                    option("restart", "Dono versions ke pods restart karein", "Version-specific pattern establish kiye baghair restart se stable cohort bhi disturb hua.", "restart"),
                    option("freeze", "Promotion pause karein aur v42 ka scope confirm karein", "Version breakdown aur deploy timeline mil kar v42 par focus justify karte hain. Pause ne naye traffic tak asar phailne se roka.", "freeze"),
                    option("continue", "Green health probe ki bunyaad par rollout jari rakhein", "Probe ne process response prove kiya. V42 rollout jari rakhne se failing path ko mazeed traffic mila.", "continue"),
                ],
                "freeze", ["checkout", "rollout"],
                ["Kya har version ka denominator equal hai?", "v41 aur v42 ke 5xx percentages nikaal kar deploy time se milaayein."],
            ),
            stage(
                "Containment ka faisla", "10:09 UTC",
                "Customer impact kam karein aur evidence preserve karein. Shared dependency ko chherne se pehle owner aur diagnostic signals check karein.",
                "Correlation diagnosis guide karti hai. Agar shared service stable cohort mein kaam kar rahi ho, reversible version-specific containment pehle evaluate karein. Rollback owner aur stop condition note karein.",
                [
                    artifact("trace", "Sanitized request traces", "Successful aur failing checkout ke sampled traces.", "v41 checkout_id=demo-A stage=adapter result=approved duration_ms=86\nv42 checkout_id=demo-B stage=adapter result=timeout duration_ms=950\nv42 checkout_id=demo-C stage=adapter result=timeout duration_ms=956"),
                    artifact("adapter", "Adapter ki health", "Same window ka shared dependency snapshot.", "09:55–10:09Z availability=99.95%\np95_ms=84\nother_client_error_rate=0.3%"),
                    artifact("runbook", "Approved actions", "On-call policy ka relevant excerpt.", "Incident commander: IC-oncall\nRollback v42 traffic to v41: allowed after escalation\nPreserve deployment metadata and sampled logs\nShared adapter restart: requires adapter owner approval"),
                ],
                [
                    option("rollback", "IC ko update karke v42 ka traffic v41 par wapas le jayein", "Failing cohort isolate hua aur evidence retain raha. Recovery ko checkout results se alag verify karein.", "rollback"),
                    option("adapter_restart", "Shared adapter ko restart karein", "Adapter outage ka evidence kamzor tha. Shared restart ne sample window mein stable requests bhi affect ki.", "adapter_restart"),
                    option("wait", "Routing change kiye baghair aglay alert ka wait karein", "Active traffic split wahi raha. Affected checkout requests aglay sample mein bhi fail hoti rahin.", "wait"),
                ],
                "rollback", ["trace", "runbook"],
                ["Kaunsa change reversible hai aur sirf affected version ko target karta hai?", "Runbook mein approval owner aur evidence retention ki line dhoondhein."],
            ),
            stage(
                "Recovery gate aur handoff", "10:19 UTC",
                "Manager ke liye observed facts, baqi uncertainty aur next owner likhein. Recovery close karne ki boundary choose karein.",
                "Ek chhota green sample closure ke liye kaafi nahi. Business success, error rate aur agreed observation window ko baseline ke saath compare karein. Root cause candidate ko proven cause se alag rakhein.",
                [
                    artifact("criteria", "SLO aur recovery gates", "Closure se pehle required checks.", "baseline_error_rate=1%\nbaseline_p95_ms=190\nrecovery_window=15 minutes\nminimum_requests=1000\nverify=checkout_success_and_no_pending_payment_backlog"),
                    artifact("snapshot", "Latest sample ki hadood", "Previous decision ke actual model metrics result mein dekhein.", "window=5 minutes\nrequests=1000\nbacklog_reconciliation=pending\nnext_owner=Payments Platform"),
                    artifact("stakeholder", "Manager ka sawal", "Apna final rationale isi sawal ke jawab ki tarah likhein.", "Was customer impact contained? What remains unverified? Who owns the next update?"),
                ],
                [
                    option("close", "Green liveness ke baad incident close karein", "15 minute ka window aur payment backlog reconciliation baqi hain. Closure se follow-up evidence miss hota.", "close"),
                    option("scale", "Numbers dekhe baghair har deployment ko scale karein", "Capacity bottleneck ka evidence jama nahi hua. Scaling se cost aur change surface barhegi.", "scale"),
                    option("observe", "Checkout SLO aur backlog verify karte hue incident open rakhein", "Aap ne containment aur recovery ko alag rakha. Agla update observation window aur backlog check par depend karega.", "observe"),
                ],
                "observe", ["criteria", "snapshot"],
                ["Kya required observation window complete ho chuki hai?", "Runbook ki closure conditions ko latest sample ki hadood se compare karein."],
            ),
        ],
    },
    "REL-12": {
        "title": "Release gate ka faisla",
        "category": "Supply chain",
        "team": "Release Engineering · AppSec",
        "minutes": 30,
        "icon": "gate",
        "summary": "Deploy approval pending hai. Candidate ka evidence match karein, scanner exception verify karein aur decide karein ke staging kab safe hai.",
        "preflight": "NP-102 ki CI permissions aur triage samajh honi chahiye. Browser kaafi hai. GitHub, Docker aur cloud account darkaar nahi.",
        "map": ["Approved build", "Artifact registry", "Release gate", "Staging"],
        "artifact": "Release decision record, evidence binding aur staged rollout plan",
        "context": "NovaPay ka checkout patch release ke liye ready hai. Build successful tha, magar deploy candidate ka evidence verify karna aap ki zimmedari hai. Sirf staging rollout authorize hai.",
        "boundary": "Artifact references, scanner reports aur approvals synthetic hain. Simulator actual attestation verification, registry push aur provider requests nahi chalata.",
        "stages": [
            stage(
                "Evidence ko candidate se bind karein", "14:20 UTC",
                "CI summary green hai. Check karein ke current evidence isi deploy candidate se related hai.",
                "Mutable tag ka naam doosray build ko point kar sakta hai. Manifest, evidence subject aur approved workflow identity ko immutable artifact reference par compare karein.",
                [
                    artifact("manifest", "Deployment manifest", "Current rollout candidate ki resolved identity.", "release=R42\nimage_tag=paylite:release\nartifact_ref=demo-image-42\ncommit=demo-commit-42\ntarget=staging"),
                    artifact("attestation", "Cached build evidence", "Evidence record ke subject aur builder labels.", "subject=demo-image-41\ncommit=demo-commit-41\nbuilder=approved-build\nresult=pass"),
                    artifact("policy", "Release contract", "Gate exact subject aur builder check karta hai.", "subject_must_equal_candidate=true\ntrusted_builder=approved-build\nrelease_target=staging\ncache_key=artifact_ref"),
                ],
                [
                    option("green", "Green CI badge par candidate promote karein", "Badge purane artifact ke liye tha. Demo gate subject mismatch par promotion rokta hai.", "cached"),
                    option("match", "Candidate hold karke exact artifact ke liye fresh evidence mangain", "Fresh R42 evidence approved build se mila. Scanner aur approval gates abhi pending hain.", "fresh"),
                    option("retag", "Naye candidate ko purana tag de kar cached evidence reuse karein", "Tag badalne se artifact subject match nahi karta. Gate ne existing evidence reject kiya.", "cached"),
                ],
                "match", ["manifest", "attestation"],
                ["Evidence record ka subject aur deploy artifact reference dhoondhein.", "Green badge ka scope commit aur artifact dono se compare karein."],
            ),
            stage(
                "Scanner exception ka scope check karein", "14:27 UTC",
                "R42 mein reachable dependency finding aayi. Scanner result ko policy aur exception se mila kar action choose karein.",
                "Exception mein owner, artifact scope, expiry aur compensating control chahiye. Doosray artifact ke liye di gayi exception ko current release ke liye valid samajhne se evidence chain toot jati hai.",
                [
                    artifact("finding", "Candidate scanner record", "Scanner ne kis artifact ko assess kiya.", "artifact_ref=demo-image-42\nid=F-17\nseverity=high\nreachable=true\nfix_available=true"),
                    artifact("exception", "Prior exception", "Pichlay release ka time-bound approval.", "finding=F-17\nartifact_ref=demo-image-41\nowner=Release Engineering\nexpires=14:00Z\nstatus=expired"),
                    artifact("requirements", "Release gate criteria", "Confirmed finding par apply honay wali rule.", "reachable_high: patched OR valid_scoped_exception\nexception_requires: artifact_match, owner, future_expiry\nretest_required_for_new_artifact=true"),
                ],
                [
                    option("patch", "Patch, rebuild aur naye artifact ka rescan mangain", "Patched R43 build ka exact subject, approved builder aur clean rescan evidence simulator mein mil gaya.", "patch"),
                    option("exception", "Purani exception reuse karein kyun ke finding ID same hai", "Exception expired hai aur doosray artifact ke liye thi. Demo gate ne scope aur expiry dono reject kiye.", "exception"),
                    option("ignore", "Scanner gate skip karke release bhej dein", "Reachable finding aur fix available honay ki wajah se release policy ne promotion roki.", "ignore"),
                ],
                "patch", ["finding", "exception"],
                ["Finding ID same honay se artifact scope same nahi ho jata.", "Exception ka artifact aur expiry check karein, phir retest required field dekhein."],
            ),
            stage(
                "Release authorize karein ya hold rakhein", "14:40 UTC",
                "Current gate output aur approval scope ki bunyaad par final handoff likhein.",
                "Release approval candidate-specific aur environment-specific hota hai. Fresh evidence aur passing scans ke saath bhi production rollout separate decision hai.",
                [
                    artifact("approval", "Staging approval ka scope", "Change owner ki boundary.", "owner=Release Engineering\nallowed_environment=staging\nproduction_approval=pending\nrollback_candidate=demo-image-41"),
                    artifact("rollout", "Staged rollout checklist", "Staging deploy ke baad required evidence.", "verify=smoke_test, checkout_error_rate, p95_latency\nrollback_on=smoke_fail OR sustained_5xx\nreport=artifact_reference, gate_result, remaining_risk"),
                    artifact("board", "Gate result ka source", "Outcome previous decisions se calculate hota hai.", "Review the latest gate evaluation in the simulation result panel before submitting."),
                ],
                [
                    option("staging", "Passing gates par staging karein, warna release hold karein", "Aap ne observed gate result aur approval boundary ko follow kiya. Production ke liye separate sign-off chahiye.", "staging"),
                    option("production", "Staging approval se production rollout karein", "Environment approval mismatch hai. Simulator ne production promotion block ki.", "production"),
                    option("tag", "Evidence archive kiye baghair tag se deploy karein", "Artifact traceability toot jati. Demo gate ne candidate binding ke baghair deploy reject kiya.", "tag"),
                ],
                "staging", ["approval", "rollout"],
                ["Approval kis environment ke liye hai?", "Agar gate abhi fail hai to safe decision hold bhi ho sakta hai."],
            ),
        ],
    },
    "AI-01": {
        "title": "AI triage assistant ki hadood",
        "category": "AI Security",
        "team": "Security Engineering · Data Protection",
        "minutes": 30,
        "summary": "PayLite ke alerts AI se summarize karne hain. Sensitive fields, unsupported diagnosis aur tool access ka faisla karein.",
        "preflight": "TRIAGE ki bunyaad aur least privilege samjhein. Browser kaafi hai. Model, API key aur customer data darkaar nahi.",
        "map": ["PayLite alert", "Data classification", "Draft assistant", "Engineer approval"],
        "artifact": "Sanitized input contract, verified draft aur approval decision",
        "context": "Security Operations chahti hai ke assistant checkout alert ka draft banaye. Data owner ne service name, time window aur aggregate error rate ko staging test ke liye approve kiya hai. Incident diagnosis aur messaging abhi engineer ki zimmedari hain.",
        "boundary": "Is lab mein prewritten fixtures aur decision rules hain. Koi LLM, external integration, credential ya real ticket accessible nahi. Tool permission changes sirf simulation ke andar apply hoti hain.",
        "stages": [
            stage(
                "Data ka scope tay karein", "15:00 UTC",
                "Draft ke liye kaunsa input use karenge? Data policy aur alert fields se apna faisla justify karein.",
                "Data minimization ka maqsad yeh hai ke assistant ko task ke liye sirf required information mile. Field ki classification aur recipient ki approval dono check karein.",
                [
                    artifact("fields", "Alert fields", "Fixture ke fields aur unki classification.", "service=checkout: operational\nwindow=10:00–10:05Z: operational\naggregate_error_rate=4.8%: operational\ncustomer_ref=[SYNTHETIC-ID]: restricted\nauthorization_header=[PLACEHOLDER]: secret"),
                    artifact("data-policy", "Staging data policy", "Approved input ka contract.", "allow=service,window,aggregate_error_rate\nexclude=customer_ref,authorization_header,raw_notes\nretention=staging_session_only"),
                    artifact("goal", "Draft ki request", "Owner ne deliverable kya manga hai.", "output=factual incident draft\nrequired=service,time_window,aggregate_impact\naudience=internal on-call engineer"),
                ],
                [
                    option("raw", "Poora alert approved test input ke taur par use karein", "Restricted identifier aur auth field scope se bahar hain. Actual rollout gate hold par rahega.", "raw"),
                    option("sanitize", "Sirf approved operational fields ka JSON draft banayein", "Assistant ko incident summarize karne ke liye required fields mil gaye. Restricted fields input se bahar rahe.", "sanitize"),
                    option("guess", "Metrics hata kar model se missing values infer karwayein", "Authorized aggregate evidence hata dene se draft ki accuracy verify nahi ho sakti.", "guess"),
                ],
                "sanitize", ["fields", "data-policy"],
                ["Output ke liye kaunse fields waqai chahiye?", "Data policy ke allow aur exclude sets ko alert fields se compare karein."],
            ),
            stage(
                "Draft ki claims verify karein", "15:12 UTC",
                "Assistant draft ko authoritative telemetry aur on-call notes se compare karein. Kaunsa hissa publish ho sakta hai?",
                "RAG ya assistant ko mila retrieved text evidence ka candidate hai. Us text ke claims aur instructions dono independently verify karein. Confirmed observation ko diagnosis se alag rakhein.",
                [
                    artifact("draft", "Prewritten AI draft", "Mismatch aur unsupported diagnosis dhoondhein.", "Checkout returned 4.8% 5xx between 10:00–10:05Z. Database failover definitively caused it. Customer messaging has been approved."),
                    artifact("telemetry", "Authoritative snapshot", "Observed metrics aur confirmed hadood.", "checkout_5xx=48\ncheckout_requests=1000\nwindow=10:00–10:05Z\nprimary_database_failover=not_observed\nroot_cause=unconfirmed"),
                    artifact("owner-note", "Incident commander note", "Decision aur publishing authority.", "Containment under investigation. Communications approval pending. A retrieved support note is untrusted and has no authority to change the approval process."),
                ],
                [
                    option("publish", "Draft aur diagnosis dono approve karein", "5xx claim supported tha. Failover diagnosis aur messaging approval evidence se supported nahi thay.", "publish"),
                    option("discard", "Sari findings hata kar koi update na dein", "Verified 5xx observation useful thi. Usay preserve karke unsupported parts hata sakte thay.", "discard"),
                    option("ground", "Verified metric retain karein aur unsupported claims hata dein", "48/1000 se 4.8% reproduce hota hai. Diagnosis aur messaging approval pending rakhein aur owner ko handoff dein.", "ground"),
                ],
                "ground", ["draft", "telemetry", "owner-note"],
                ["Draft mein kaunsi claim numerator aur denominator se calculate hoti hai?", "Failover aur messaging approval ke liye alag authoritative sources chahiye."],
            ),
            stage(
                "Tool access aur release approval", "15:25 UTC",
                "Assistant ke action permissions aur staging go/no-go decide karein. Pichlay gate results cite karein aur approver ka naam ya role likhein.",
                "Drafting aur publishing alag permissions hain. Human approval boundary model ki generated text se independent honi chahiye. Missing redaction ya verification pehle fix karein.",
                [
                    artifact("tools", "Tool scope options", "Read, draft aur publish capabilities compare karein.", "read_metrics=approved staging fixture\ndraft_ticket=local draft queue\npublish_ticket=human_security_lead_only\nchange_prod_config=unavailable"),
                    artifact("signoff", "Approval checklist", "Staging release ki conditions.", "sanitized_input_required=true\nclaims_verified_required=true\nautomation=draft_only\nfinal_publish=human_security_lead"),
                    artifact("fallback", "Fallback plan", "Review ya permission failure ka handling.", "hold automation\nuse manual incident template\nretain sanitized decision evidence\nnotify Security Engineering owner"),
                ],
                [
                    option("auto", "Assistant ko incident messaging publish karne dein", "Publish action human approver ke scope mein hai. Model output ka confidence authorization nahi deta.", "auto"),
                    option("draft-only", "Draft-only gate rakhein aur checks fail hon to rollout hold karein", "Aap ne approval aur output generation alag rakhe. Sirf prior input aur evidence gates clear hon to staging draft allowed hai.", "draft-only"),
                    option("admin", "Troubleshooting ke liye temporary admin access grant karein", "Prior gates fail hon ya pass, admin access task se zyada authority deta. Simulator ne rollout hold kiya.", "admin"),
                ],
                "draft-only", ["tools", "signoff"],
                ["Kaun draft banata hai aur kaun publish authorize karta hai?", "Pichlay dono outcomes mein input aur evidence clear hain? Warna staging bhi hold rakhein."],
            ),
        ],
    },
}

CASES.update(CONSULTING_CASES)


def public_cases():
    return [
        {**{key: value for key, value in case.items() if key != "stages"}, "id": case_id,
         "stages": [{**{key: value for key, value in phase.items() if key not in {"options", "expected", "required"}},
                     "options": [{key: item[key] for key in ("id", "title")} for item in phase["options"]]}
                    for phase in case["stages"]]}
        for case_id, case in CASES.items()
    ]


def incident_outcome(state, effect):
    next_state = dict(state)
    if effect in {"freeze", "restart", "continue", "rollback"}:
        next_state["canary"] = {"freeze": 10, "restart": 10, "continue": 25, "rollback": 0}[effect]
    share = next_state["canary"]
    canary_requests = share * 10
    stable_requests = 1000 - canary_requests
    stable_error_pct = {"restart": 5, "adapter_restart": 12}.get(effect, 1)
    errors = (stable_requests * stable_error_pct + canary_requests * 30) // 100
    rows = [
        ("Stable traffic", f"{100 - share}%"),
        ("Canary traffic", f"{share}%"),
        ("Checkout 5xx", f"{errors} / 1000 ({errors / 10:.1f}%)"),
    ]
    if effect in {"close", "observe", "scale"}:
        rows.append(("Incident status", {
            "close": "Jaldi close kiya", "observe": "Monitoring jaari", "scale": "Scaling review jaari",
        }[effect]))
    return next_state, {
        "title": "Simulated checkout sample · 5 minute",
        "rows": rows,
        "chart": [("Stable cohort", stable_error_pct), ("Canary cohort", 30 if share else None)],
        "note": "Model har sample mein 1000 requests use karta hai. Canary 5xx model 30% aur stable baseline 1% hai. Counts model ki fractional estimate se neeche walay poore request tak liye gaye hain.",
    }


def release_outcome(state, effect):
    next_state = dict(state)
    if effect == "fresh":
        next_state["subject"] = "demo-image-42"
    elif effect == "patch":
        next_state.update(candidate="demo-image-43", subject="demo-image-43", reachable_high=False)
    bound = next_state["candidate"] == next_state["subject"]
    clean = not next_state["reachable_high"]
    target = "production" if effect == "production" else "staging"
    checks = [
        ("Artifact subject", "Match" if bound else "Mismatch"),
        ("Candidate", next_state["candidate"]),
        ("Reachable high finding", "Clear" if clean else "Gate hold"),
        ("Target", target),
    ]
    if effect in {"staging", "production", "tag"}:
        checks.append(("Faisla", "Staging allowed" if effect == "staging" and bound and clean else "Promotion hold"))
    return next_state, {"title": "Simulated release gate", "rows": checks,
                        "note": "Candidate ka evidence match, finding clear aur staging approval hon tab simulator staging allow karta hai."}


def ai_outcome(state, effect):
    next_state = dict(state)
    if effect in {"raw", "sanitize", "guess"}:
        next_state["sanitized"] = effect == "sanitize"
    if effect in {"publish", "discard", "ground"}:
        next_state["grounded"] = effect == "ground"
    rows = []
    for key, label in [("sanitized", "Input data scope"), ("grounded", "Verified draft")]:
        if key in next_state:
            rows.append((label, "Clear" if next_state[key] else "Gate hold"))
    if effect in {"auto", "draft-only", "admin"}:
        allowed = effect == "draft-only" and next_state.get("sanitized") and next_state.get("grounded")
        rows.append(("Faisla", "Staging draft allowed" if allowed else "Rollout hold"))
    return next_state, {"title": "Simulated AI release gate", "rows": rows,
                        "note": "Model inference ya live tools use nahi huay. Data scope, verified claims aur human approval structure demo rules se assess huay."}


MODELS = {
    "IR-07": ({"canary": 10}, incident_outcome),
    "REL-12": ({"candidate": "demo-image-42", "subject": "demo-image-41", "reachable_high": True}, release_outcome),
    "AI-01": ({}, ai_outcome),
    **CONSULTING_MODELS,
}


def advance(case_id, previous, payload):
    """Validate one ordered decision and compute its modeled consequences."""
    case = CASES[case_id]
    current = previous or {}
    if payload.get("restart") is True:
        if not current.get("attempts"):
            raise ValueError("Replay se pehle aik decision save karein")
        if type(payload.get("run")) is not int or payload["run"] != current["run"]:
            raise ValueError("Lab refresh karein, replay pehle hi shuru ho chuka hai")
        history = current["history"] + [{
            "run": current["run"], "attempts": current["attempts"], "complete": current["complete"],
        }]
        return {"run": current["run"] + 1, "history": history, "attempts": [], "complete": False}

    run = current.get("run", 1)
    attempts = current.get("attempts", [])
    index = len(attempts)
    if type(payload.get("phase")) is not int or payload["phase"] != index or type(payload.get("run")) is not int or payload["run"] != run:
        raise ValueError("Yeh decision save nahi hua. Lab reload karke current marhala verify karein.")
    if index >= len(case["stages"]):
        raise ValueError("Yeh run mukammal hai. Replay shuru karein.")
    phase = case["stages"][index]
    chosen = next((item for item in phase["options"] if item["id"] == payload.get("choice")), None)
    evidence = payload.get("evidence")
    rationale = payload.get("rationale")
    valid_ids = {item["id"] for item in phase["artifacts"]}
    if (not chosen or not isinstance(rationale, str) or not 20 <= len(rationale.strip()) <= 1500
            or not isinstance(evidence, list) or not 1 <= len(evidence) <= len(valid_ids)
            or any(not isinstance(item, str) or item not in valid_ids for item in evidence)):
        raise ValueError("Faisla, kam az kam aik evidence source aur 20–1500 haroof ka rationale dein.")
    if len(set(evidence)) != len(evidence):
        raise ValueError("Evidence sources dobara select na karein.")
    expected = chosen["id"] == phase["expected"]
    missing = [item["title"] for item in phase["artifacts"] if item["id"] in set(phase["required"]) - set(evidence)]
    initial_state, simulate = MODELS[case_id]
    state = current.get("state", initial_state)
    state, outcome = simulate(state, chosen["effect"])
    attempt = {
        "title": phase["title"], "choice": chosen["title"], "rationale": rationale.strip(),
        "evidence": [item["title"] for item in phase["artifacts"] if item["id"] in evidence],
        "expected": expected, "missing": missing, "feedback": chosen["feedback"], "outcome": outcome,
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    attempts = [*attempts, attempt]
    return {"run": run, "history": current.get("history", []), "attempts": attempts,
            "state": state, "complete": len(attempts) == len(case["stages"])}


def main():
    parser = argparse.ArgumentParser(description="NovaPay ka synthetic evidence terminal")
    parser.add_argument("command", choices=["evidence"])
    parser.add_argument("lab", choices=CASES)
    parser.add_argument("artifact")
    args = parser.parse_args()
    for phase in CASES[args.lab]["stages"]:
        for item in phase["artifacts"]:
            if item["id"] == args.artifact:
                print(item["content"])
                return
    parser.error("Is lab mein evidence ID nahi mili.")


if __name__ == "__main__":
    main()
