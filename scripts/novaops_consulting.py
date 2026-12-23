"""DevSecOps consulting outcomes attached to the existing NovaPay curriculum."""

PROFILE = {
    "role": "consultant",
    "title": "DevSecOps Consultant",
    "sequence": ["NP-101", "NP-201", "NP-102", "TRIAGE", "NP-202", "REL-12", "NP-103",
                 "NP-304", "NP-305", "NP-502", "NP-303"],
    "context": "NovaPay ke SDLC ka evidence-based jaiza lein aur controls, owners aur aglay faislay recommend karein. Yeh role focus di gayi job posting se liya gaya hai.",
    "requirements": "Posting mein relevant degree ya comparable qualification, kai saal ka security aur software development ka tajurba, bohat achi German, achi English aur client travel ki tayyari mangi gayi hai. Lab practice in hiring requirements ki verification nahi karti.",
    "capabilities": [
        ("standards", "DevOps lifecycle ki security requirements", ("NP-304",)),
        ("assessment", "People, Process aur Technology ka maturity jaiza", ("NP-305",)),
        ("champions", "Security Champions program aur pilot", ("NP-502",)),
        ("architecture", "SDLC architecture aur trust boundaries", ("NP-101", "NP-201", "NP-304")),
        ("toolchain", "CI/CD toolchain aur release gates", ("NP-102", "NP-202", "REL-12")),
        ("testing", "Application security testing aur finding triage", ("TRIAGE", "NP-202", "NP-304")),
        ("cloud", "Cloud controls aur workload identity", ("NP-103", "NP-301", "NP-302")),
        ("executive", "Leadership recommendation aur decision request", ("NP-305", "NP-502")),
    ],
}

# Each note gives the learner an observable artifact and a way to challenge the claim.
MODULES = {
    "NP-101": (("architecture",), "Dev team se SDLC discovery karein. Client, Flask route, data store aur trust boundaries mark karein. Java, Python ya Node.js review mein bhi pehle data flow samajh aata hai.",
               "Aik data-flow diagram aur source reference.", "Peer route, stored data aur unverified assumptions ko code se trace kar sake."),
    "NP-102": (("toolchain", "testing"), "Review job ka kaam aur token ki authority compare karein. Workflow reviewer aur release publisher ki permissions alag likhein.",
               "Permission matrix aur least-privilege decision.", "Fixture pass ko hosted runner aur org settings ki pending checks se alag record karein."),
    "NP-103": (("cloud", "toolchain"), "Cloud Platform se puchhein pipeline ko kaunsa artifact access chahiye. Action, resource aur environment ki boundary scope karein.",
               "IAM access matrix aur rollback owner.", "Required positive case aur unrelated resource ka negative case explain karein."),
    "TRIAGE": (("testing", "assessment"), "Finding ka source pehle identify karein. SAST source analyze karta hai, SCA dependencies dekhta hai, DAST running staging app observe karta hai, IAST instrumented runtime mein test paths dekhta hai. Authorized pentest report ko owner aur retest ke saath triage karein.",
               "Teen evidence-based decisions aur retest ownership.", "High severity, actual reachability aur scanner availability ko aik signal na samjhein."),
    "NP-201": (("architecture", "testing"), "Developer change ko business requirement, trust boundary aur expected behavior se compare karein. PR review mein evidence aur suggested test dono cite karein.",
               "Source-backed finding, regression checklist aur reviewer handoff.", "Candidate check ka scope separate likhein aur production validation ke liye owner dein."),
    "REL-12": (("toolchain", "standards"), "Build aur delivery chain ko artifact identity se jorein. Stale exception aur wrong environment approval ko decision record mein isolate karein.",
               "Release decision, evidence reference aur staging scope.", "Promotion ke liye evidence ka artifact match aur authorized target dono verify karein."),
    "NP-202": (("toolchain", "testing"), "AppSec testing ko developer flow se jorein. Low-risk observations advisory rakhein, confirmed reachable high block karein, aur scanner failure ko separate gate rakhein.",
               "Pass, advisory, block aur hold matrix.", "Poore simulator cases replay karein aur hosted testing ke liye staged validation likhein."),
    "NP-203": (("toolchain", "architecture"), "Build se runtime tak image base, dependency inventory, registry access aur runtime permissions ka control assign karein.",
               "Proposed image review checklist aur exception owner.", "Future local lab mein built image, config aur rollback ka evidence compare hoga."),
    "IR-07": (("architecture", "executive"), "Operate aur monitor phases ka feedback SDLC mein wapas le jayein. Scope, impact aur hold ya rollback ke reason ko short update mein likhein.",
              "Cohort-led incident handoff aur next owner.", "Liveness se customer recovery claim na karein. Agla verification window specify karein."),
    "AI-01": (("standards", "architecture"), "AI-assisted triage ko bhi SDLC policy mein cover karein. Sanitized inputs, evidence validation aur human approval ka owner specify karein.",
              "Approved use boundary aur rollout decision.", "Draft authority aur production action approval separate test cases hon."),
    "NP-204": (("architecture", "cloud"), "Kubernetes staging design mein workload identity, network boundary, break-glass aur rollback ownership map karein.",
               "Proposed trust boundary diagram aur rollout checklist.", "Local snapshot checks ke baad staging connectivity, runtime signals aur availability separately verify karein."),
    "NP-301": (("cloud", "standards"), "AWS design review mein environment boundary, IAM ownership, Terraform drift aur monitoring controls ko planned change se link karein.",
               "S3 plan finding, offline CI gate matrix aur staged enforcement note.", "Fixture par allow, hold aur block compare karein. Provider verification aur account-level controls ka scope alag note karein."),
    "NP-302": (("cloud", "architecture"), "Azure design stakeholders ke saath Entra identity, RBAC aur staging policy scope map karein. AWS ya GCP ke exact equivalents assume na karein.",
               "Proposed identity map, provider differences aur rollout owner.", "Future test mein staging dry run aur escalation path evaluate hoga."),
    "NP-401": (("testing", "architecture"), "RAG retrieval, generation aur tool action ki boundaries ko release-gate report mein traceable banayein.",
               "Proposed evaluation plan, supported claims aur human approval tests.", "Future tests representative false-positive aur false-negative cases cover karenge."),
    "NP-304": (("standards", "architecture", "toolchain", "testing"), "Client-specific SDLC standard likhein. Har phase ko owner, control, evidence aur mode dein. Tool use aur rollout approver ka scope document karein.",
               "Lifecycle policy, testing matrix aur policy revision handoff.", "All-phase evidence contract aur stage-appropriate safety rules par local check chalayein."),
    "NP-305": (("assessment", "executive"), "Interview claims ko observed artifacts se compare karke People, Process aur Technology separately score karein.",
               "Evidence-cited maturity baseline aur priority findings.", "Rubric decision training model se compare hoga. Reasons aur recommendation client workshop mein review honge."),
    "NP-303": (("standards", "assessment"), "Policy ki requirement se specific revision ke checked evidence tak trace banayein. Retention setting aur actual retention observation separate rakhein.",
               "Control reference, stale-report result aur audit handoff.", "Negative cases mein stale revision aur missing approver reject hon."),
    "NP-402": (("testing", "standards"), "AI-assisted code aur policy review ke liye acceptance bar aur human owner identify karein. Data owner se fixtures ki classification confirm karein.",
               "Proposed review runbook aur invalid result handling.", "Future review mein automation scope, gate failure aur audit evidence reproduce hoga."),
    "NP-501": (("executive", "assessment"), "Management ko current risk, budget impact aur trade-offs samjha kar decision request rakhein.",
               "Proposed ADR, cost assumptions aur decision deadline.", "Future review mein estimated aur measured numbers separate honge."),
    "NP-502": (("champions", "executive", "assessment"), "Two-team Security Champions pilot design karein. Protected time, escalation route, meaningful metrics aur leadership ask define karein.",
               "Pilot charter, success measures aur executive recommendation.", "Scenario checks pilot capacity aur success measures assess karte hain. Written brief manual review mein jata hai."),
    "NP-601": (("executive", "standards", "assessment"), "Proposal, assessment, verified control aur leadership decision ko sanitized client pack mein jorein.",
               "Proposed executive summary, evidence index aur follow-up owner.", "Future panel review recommendation ko evidence, priority aur residual risk se trace karega."),
    "SYS-101": (("architecture", "standards"), "Client fleet ka host hardening baseline review karein. Har control ka reliability aur usability par effect separate note karein.",
                "Hardening checklist, prioritized risks aur rollback owner.", "Checklist item ko observed system state aur specific risk se link karein."),
    "SYS-102": (("architecture", "cloud"), "Multi-tenant platform ke liye isolation model recommend karein. Namespaces, cgroups, KVM aur Firecracker ki boundaries aur costs compare karein.",
                "Isolation decision record aur threat-model snippet.", "Recommended primitive ki security boundary aur escape surface defend karein."),
    "SYS-103": (("testing", "architecture"), "Runtime monitoring ke liye eBPF-based detection plan likhein. Suspicious behavior, data source aur tuning budget specify karein.",
                "Detection plan, example trace aur false-positive guardrail.", "Observation aur inference ko alag rakhein aur alert validation ka owner dein."),
    "SYS-104": (("standards", "cloud"), "Storage access controls aur secure deletion requirement design review mein cover karein. NIST SP 800-88 scope media aur encryption state ke saath cite karein.",
                "Tenant access map, deletion procedure aur verification evidence.", "Deletion claim ki scope media type aur crypto erasure ke hisaab se narrow karein."),
    'NP-206': (
        ('testing', 'architecture'),
        'Authorized assessment ka scope aur vendor findings ka handoff tayyar karein.',
        'Expected 4 reports, 1 out of scope aur 1 duplicate pair. Sanitized intake script ka output, vendor handoff aur retest matrix jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    'NP-207': (
        ('testing', 'architecture'),
        'Source trace aur security contract tests se generated patch ka jaiza lein.',
        'Matrix mein 1 allow aur 3 deny expected hain. Source citation, verified test output aur aik regression case jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    "NP-208": (("architecture", "testing"), "Client ki UI aur API change ko security acceptance criteria mein badlein.",
               "Decision matrix, local test report aur frontend/backend owners ka handoff.", "Source observation, test prediction aur observed output alag pesh karein."),
    'NP-306': (
        ('testing', 'architecture'),
        'Endpoint, network aur cloud signals se incident timeline aur alert quality measure karein.',
        '18 second detect aur 42 second respond expected hain. D2 manual review mein jana chahiye. Timeline, Python output aur incident owner ko diya gaya handoff jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    'NP-307': (
        ('testing', 'architecture'),
        'Browser ya agent ke tool intent par server-side authorization aur budget validate karein.',
        'Expected 1 allow aur 4 deny. Policy tests, reason-coded deny log aur operator ko alert bhejne ki condition jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    'NP-308': (
        ('testing', 'architecture'),
        'Data source approval, tenant scope aur result budget ko local assertions se enforce karein.',
        'Given order mein D1 expected hai. D2 aur D3 kabhi return nahi hon. Guardrail tests, quarantine record aur missing tenant case jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    'NP-309': (
        ('testing', 'architecture'),
        'Dependency advisory aur build evidence ko release decision mein jorein.',
        'Given sample mein mismatch ki wajah se HOLD aur ADVISORY-DEMO-1 ki aik match expected hai. Gate output, policy tests aur short manager summary jama karein.',
        'Interview mein input, control decision, output aur aik limitation ko apne evidence se explain karein.',
    ),
    "SYS-105": (("testing", "standards"), "Systems code (Go, Rust, C, C++) ka security review checklist banayein. Agent-generated changes ka diff, tests aur security validation alag evidence karein.",
                "Review checklist, fuzzing plan aur agent-review record.", "Memory safety, parsing aur error handling ke liye concrete checks likhein."),
}


def consulting_note(task_id):
    skills, task, artifact, review = MODULES[task_id]
    return {"skills": skills, "task": task, "artifact": artifact, "review": review}


def consulting_stage(title, clock, task, lesson, artifacts, choices, expected, required, hints):
    return {
        "title": title, "clock": clock, "task": task, "lesson": lesson,
        "artifacts": [dict(zip(("id", "title", "description", "content"), item)) for item in artifacts],
        "options": [dict(zip(("id", "title", "feedback", "effect"), item)) for item in choices],
        "expected": expected, "required": required, "hints": hints,
    }


MATURITY_LEVELS = (
    ("0", "Level 0 · Is scope mein practice ka evidence nahi"),
    ("1", "Level 1 · Ad hoc ya kuch teams tak limited"),
    ("2", "Level 2 · Dono teams mein documented aur repeatable"),
    ("3", "Level 3 · Repeatable aur outcome metrics se evaluate hoti hai"),
)

MATURITY_RUBRIC = "NovaPay training rubric use karein. 0 ka matlab reviewed scope mein practice unobserved hai. 1 ad hoc/partial, 2 repeatable aur 3 measured. Aik small sample se poori organization ka claim na karein."


def maturity_stage(dimension, title, clock, task, artifacts, expected, rationale, required, hints):
    choices = [(score, label, rationale, f"{dimension}:{score}") for score, label in MATURITY_LEVELS]
    return consulting_stage(title, clock, task, MATURITY_RUBRIC, artifacts, choices, expected, required, hints)


CONSULTING_CASES = {
    "NP-305": {
        "title": "DevSecOps maturity jaiza",
        "category": "Consulting · Assessment",
        "team": "NovaPay · Client workshop",
        "minutes": 35,
        "summary": "Interview claims aur delivery records se People, Process aur Technology ka evidence-based jaiza banayein.",
        "preflight": "NP-304 ka control standard aur NP-202 ka gate review pehle dekhain. Browser aur local fixtures kaafi hain.",
        "map": ["Scope", "Interviews aur artifacts", "Rubric", "Priority recommendations"],
        "artifact": "Evidence-cited maturity baseline, confidence aur priority actions",
        "context": "Areeba ne Payments aur Billing teams ka diagnostic workshop book kiya hai. Sample mein do teams aur pichlay chaar haftay hain. Director ko teen alag baseline ratings aur unki uncertainty chahiye.",
        "boundary": "Yeh fictional NovaPay rubric hai. Yeh OWASP SAMM ka official scoring instrument ya organization-wide rating nahi. Har score ke saath scope aur evidence cite karein.",
        "stages": [
            maturity_stage(
                "people", "People ki capability assess karein", "09:20",
                "Champion coverage aur protected time par score dein. Stakeholder claim ko staffing evidence se verify karein.",
                [
                    ("interview", "Manager interview", "Workshop ka claim. Isay corroborate karein.",
                     "SCOPE=Payments,Billing\nManager note: Security support adhoc hai; Payments ke Hina aksar reviews help karti hain."),
                    ("rota", "Team ownership rota", "Named ownership aur allocated time compare karein.",
                     "Payments: volunteer Hina, 0h protected, no backup\nBilling: no named champion\nEscalation: AppSec queue, no agreed response target"),
                    ("training", "Training record", "Quarter ka sample education evidence.",
                     "Payments: 1 ad-hoc secure coding session\nBilling: no recorded session\nRepeatable programme coverage: not recorded"),
                ],
                "1", "Aik volunteer aur aik session actual activity dikhate hain. Dono teams mein documented ownership, protected time aur backup cover nahi. People is scope mein partial hai.",
                ["rota", "training"],
                ["Sirf manager ki statement par score na dein. Rota mein dono teams check karein.", "Aik volunteer ka initiative aur repeatable allocated role alag hain."],
            ),
            maturity_stage(
                "process", "Process ki consistency assess karein", "09:45",
                "Change review process ke repeatable honay ka evidence dhoondhein. Measurement ka claim separately check karein.",
                [
                    ("standard", "Approved review playbook", "Procedure aur ownership.",
                     "Applies to: Payments, Billing\nReview steps: risk label, named approver, expiry for exceptions\nOwner: Release Engineering"),
                    ("sample", "Chaar PRs ka change sample", "Procedure ke follow-through ka sample.",
                     "PAY-18: owner, risk, approval recorded\nPAY-24: owner, risk, approval recorded\nBILL-32: owner, risk, approval recorded\nBILL-39: owner, risk, approval recorded"),
                    ("metrics", "Process KPI status", "Measurement aur improvement feedback.",
                     "Median review lead time: not collected\nException expiry follow-up report: not produced\nSample window: 4 weeks"),
                ],
                "2", "Playbook dono teams par apply hoti hai aur sample usay corroborate karta hai. Outcome metrics absent hain, is liye measured score support nahi hota.",
                ["standard", "sample", "metrics"],
                ["Written process aur repeated execution dono ka signal milega?", "Level 3 ke liye measured outcome chaahiye, sirf approved document kaafi nahi."],
            ),
            maturity_stage(
                "technology", "Technology ki coverage assess karein", "10:10",
                "Kya build aur release controls dono teams mein repeatable hain? Final rationale mein priority gap, owner aur next decision date likhein.",
                [
                    ("coverage", "Toolchain coverage sample", "Dono teams ke applicable pipeline paths compare karein.",
                     "Payments: SCA enforced, scoped workload identity, signed evidence reference\nBilling: SCA advisory only, identity migration pending, release evidence missing"),
                    ("gate", "Scanner failure rehearsal", "Failure handling ka local replay result.",
                     "Payments: scanner_unavailable -> hold\nBilling: scanner_unavailable -> advisory\nSample: 2 pipelines, 1 run each"),
                    ("workload", "Remaining verification", "Production scope aur cloud owner.",
                     "Platform owns Billing identity migration. Hosted runner and actual provider trail pending validation."),
                ],
                "1", "Payments ka stronger control sample Billing ko cover nahi karta. Toolchain baseline partial hai. Limited sample ki confidence aur Platform follow-up record karein.",
                ["coverage", "gate"],
                ["Tool installed honay aur control enforce honay mein kya farq hai?", "Do pipelines aur aik run per pipeline se estate-wide consistency ka claim support nahi hota."],
            ),
        ],
    },
    "NP-502": {
        "title": "Security Champions aur leadership brief",
        "category": "Consulting · Leadership",
        "team": "NovaPay · Engineering Directors",
        "minutes": 35,
        "summary": "Maturity gaps se two-team pilot, meaningful metrics aur executive decision request banayein.",
        "preflight": "NP-305 ka evidence-based jaiza recommend hai. Browser kaafi hai. German ya English brief optional practice hai.",
        "map": ["Maturity gaps", "Pilot charter", "Success measures", "Leadership decision"],
        "artifact": "Pilot charter, KPI baseline aur executive recommendation",
        "context": "NovaPay director do teams ka chaar haftay ka Security Champions pilot consider kar rahe hain. Available capacity 4 protected champion hours per week hai. Central AppSec waivers aur formal risk acceptance own karta hai.",
        "boundary": "Capacity, metrics aur pilot decisions fictional hain. Security Champions training simulation hai. Lab external organisation mein staff role ya hiring skills verify nahi karta.",
        "stages": [
            consulting_stage(
                "Pilot charter aur accountability", "11:00",
                "Role, budget aur escalation cover karne wala two-team pilot choose karein. Rationale mein champion aur AppSec ki accountability alag likhein.",
                "Champion team ke andar security support aur early feedback enable karta hai. Named sponsor, protected time aur escalation route programme ko sustainable banate hain.",
                [
                    ("capacity", "Director ki capacity limit", "Approved pilot scope.",
                     "Duration: 4 weeks\nTeams: Payments + Billing\nTotal protected time: 4 hours/week\nSponsor: Engineering Director"),
                    ("gaps", "Maturity workshop ka handoff", "Pilot kis business problem ko address karega.",
                     "People: partial coverage, no protected time\nProcess: repeatable but metrics absent\nTechnology: partial enforce coverage across teams"),
                    ("charter", "Accountability budget", "Support aur exception decisions ka owner.",
                     "Champion: coach team, help triage, collect feedback\nEngineering manager: protect capacity and nominate backup\nAppSec: resolve technical escalations and own waiver review"),
                ],
                [
                    ("charter", "Har team ka champion, 2h haftay mein, named backup aur AppSec escalation", "Pilot available capacity mein fit karta hai. Risk-waiver authority AppSec ke paas rehti hai.", "charter"),
                    ("volunteer", "Do volunteers nominate karein aur allocated time baad mein dekhein", "Protected time aur sponsor accountability missing hai. Coverage ad hoc reh sakti hai.", "charter_gap"),
                    ("approver", "Champion ko formal risk-waiver approver aur gate override dein", "Role support se risk acceptance ki authority tak phail gaya. Charter approval hold hai.", "charter_gap"),
                ],
                "charter", ["capacity", "charter"],
                ["4 protected hours ko do teams mein kaise baantenge?", "Champion coaching aur waiver approval aik responsibility nahi."],
            ),
            consulting_stage(
                "Outcome metrics aur pilot guardrails", "11:20",
                "Pilot measure set karein. Baseline numerator, denominator, measurement window aur developer impact explain karein.",
                "Useful leading metric repeatable behavior capture karti hai. Guardrail delivery cost ya false-positive burden detect karti hai. Raw alerts aur session counts akelay outcome nahi.",
                [
                    ("baseline", "PR baseline", "Chaar haftay ka pre-pilot sample.",
                     "Eligible risk-sensitive PRs: 12\nThreat review before merge: 3\nMedian review turnaround: 2 business days\nData source: reviewed change log"),
                    ("metrics", "Measurement agreement", "Countermetric aur data owner.",
                     "Primary: early review coverage = reviewed eligible PRs / eligible PRs\nGuardrail: median PR turnaround and blocked false positives\nOwner: Release Engineering"),
                    ("targets", "Pilot review window", "Success ka training target.",
                     "Compare equal 4-week windows\nTarget: at least 8 of 12 reviewed early, if denominator is still 12\nDo not trade coverage for slower unbounded review time"),
                ],
                [
                    ("coverage", "Coverage rate, turnaround aur false positives ko 4 hafton mein review karein", "Baseline 3/12 yani 25% hai. Denominator aur guardrail ke saath result meaningful hai.", "metrics"),
                    ("alerts", "Total scanner alerts ko successful pilot ka score bana dein", "Alert volume changes coverage, false positives aur new tooling se bhi aa sakti hain. Outcome clear nahi.", "metrics_gap"),
                    ("meetings", "Training attendances count karke seedha scale decide karein", "Attendance activity signal hai; early review coverage aur delivery impact verify nahi huay.", "metrics_gap"),
                ],
                "coverage", ["baseline", "metrics"],
                ["12 mein se 3 reviews ka rate nikaal kar compare karein.", "Agar turnaround double ho jaye to coverage gain akela kaafi hai?"],
            ),
            consulting_stage(
                "Leadership ke liye approval request", "11:45",
                "Executive handoff likhein. Top gap, recommendation, cost/capacity, owner aur decision date include karein. Agar charter ya measures incomplete hain to pilot hold ki condition likhein.",
                "Leadership update ko short evidence aur explicit decision request chahiye. Technology rollout, culture pilot aur remaining uncertainty ko alag sections mein rakhein.",
                [
                    ("budget", "Executive budget", "Pilot authority aur review constraint.",
                     "Authorize: 2 teams, 4 hours/week for 4 weeks\nSponsor: Engineering Director\nReview date: end of week 4\nAdditional hires or production policy expansion: separate decision"),
                    ("case", "Risk aur recommendation", "Business story ko observed evidence se jorein.",
                     "Finding: 3 of 12 eligible changes reviewed early\nPriority: role coverage plus early review coaching\nParallel action: Platform owns Billing scanner gate follow-up"),
                    ("language", "German aur English brief ki practice", "Optional fill-in headings, hiring language assessment nahi.",
                     "DE: Befund · Auswirkung · Empfehlung · Verantwortlich · Entscheidung bis\nEN: Finding · Impact · Recommendation · Owner · Decision by"),
                ],
                [
                    ("pilot", "Scoped pilot approval maangein, gaps baqi hon to hold rakhein", "Decision request measurable scope aur named ownership ke saath ready hai. Prior gates clear hon tab pilot recommend karein.", "pilot"),
                    ("wide", "Tamam teams mein immediate programme rollout maangein", "Available capacity aur sample scope se broad rollout justify nahi hua.", "wide"),
                    ("vague", "Sirf security improve karne ki general recommendation dein", "Specific ownership, capacity aur leadership se required decision missing hai.", "vague"),
                ],
                "pilot", ["budget", "case"],
                ["Manager ko kaunsa yes/no decision lena hai aur kis date tak?", "Pilot aur full rollout ko do separate decisions bana kar ownership specify karein."],
            ),
        ],
    },
}


def maturity_outcome(state, effect):
    dimension, score = effect.split(":")
    updated = {**state, dimension: int(score)}
    labels = {"people": "People", "process": "Process", "technology": "Technology"}
    rows = [(label, f"Level {updated[key]}" if key in updated else "Jaiza baqi")
            for key, label in labels.items()]
    return updated, {"title": "Aap ka scoped maturity baseline", "rows": rows,
                     "note": "Ratings learner selections hain. Evidence aur training rubric ka match feedback mein hai. Sample do teams aur chaar hafton tak limited hai."}


def champions_outcome(state, effect):
    updated = dict(state)
    if effect.startswith("charter"):
        updated["charter"] = effect == "charter"
    elif effect.startswith("metrics"):
        updated["metrics"] = effect == "metrics"
    rows = [("Pilot scope", "2 teams · 4 haftay"),
            ("Protected time", "4h / hafta" if updated.get("charter") else "Jaiza baqi ya scope gap")]
    if "metrics" in updated:
        rows.append(("Measured baseline", "3 / 12 · 25%" if updated["metrics"] else "Outcome metric missing"))
    if effect in {"pilot", "wide", "vague"}:
        allowed = effect == "pilot" and updated.get("charter") and updated.get("metrics")
        rows.append(("Leadership decision", "Pilot recommendation tayyar" if allowed else "Recommendation hold"))
    return updated, {"title": "Simulated pilot readiness", "rows": rows,
                     "note": "Recommendation scope ke andar charter aur measurable outcomes par depend karti hai. Actual sponsor approval aur outcome review real organisation mein separate hain."}


CONSULTING_MODELS = {
    "NP-305": ({}, maturity_outcome),
    "NP-502": ({}, champions_outcome),
}
