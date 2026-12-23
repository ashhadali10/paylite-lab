"""One curriculum organized independently by responsibility and learning level."""

from scripts.novaops_consulting import PROFILE, consulting_note
from scripts.novaops_systems import MODULES as SYSTEMS_MODULES, PROFILE as SYSTEMS_PROFILE

AREAS = [
    ("appsec", "Application Security Labs", "Source review, threat model, API boundaries aur regression evidence.", "Secure SDLC, Java, JavaScript, TypeScript, microservices, event-driven systems, third-party reviews aur secure defaults."),
    ("devsecops", "DevSecOps aur Supply Chain Labs", "CI permissions, dependency gates aur staged release decisions.", "Git, GitHub Actions, GitLab CI, Jenkins, templates, runners, OIDC, SBOM, artifact provenance, registries aur policy as code."),
    ("cloud", "Cloud aur Infrastructure Labs", "IAM scope, Terraform aur cloud guardrails.", "AWS, Azure, GCP comparison, VPC, Entra ID, SCP, CloudTrail, GuardDuty, WAF, CloudFront, edge exposure, Key Vault, Terraform state aur drift, Ansible, Helm, Bash, Python, YAML aur JSON."),
    ("ai", "AI Security Labs", "Data boundary, AI output verification aur human approval.", "LLM, RAG, embeddings, vector stores, prompt injection defenses, model evaluation, tool permissions aur sanitized automation."),
    ("tooling", "Vulnerability Management Labs", "Scanner finding ko evidence aur owner ke saath prioritize karein.", "SAST, SCA, DAST, IAST, authorized pentest report review, secrets, IaC aur image scanning. OWASP ZAP, SonarQube, Burp Suite, Trivy, Gitleaks, Checkov aur retest concepts."),
    ("containers", "Containers aur Kubernetes Labs", "Workload hardening, deployment aur availability.", "Docker, images, registries, RBAC, Secrets, NetworkPolicy, Ingress, observability, disruption budgets, upgrades, OpenShift, CNAPP, CSPM, operators aur CRDs, Helm/GitOps, Kyverno/OPA, runtime detections aur multi-cluster policy rollout."),
    ("ops", "Security Operations Labs", "Triage, containment, monitoring aur incident recovery.", "Runbooks, detections, alert tuning, on-call, postmortem, break-glass, disaster recovery aur production access."),
    ("audit", "Compliance aur Audit Labs", "Control ko testable evidence aur owner se jorein.", "NIST, CIS, ISO/IEC 27001, PCI DSS, NIS2, EU CRA, framework aur regulation ka farq, scope, exception aur audit trail."),
    ("practice", "Professional Practice Labs", "Risk samjhayein, trade-offs compare karein aur portfolio evidence rakhein.", "Developer partnership, concise executive updates, ADR, FinOps, recovery report, Security Champions, German aur English management briefs aur stakeholder communication."),
    ("systems", "Linux Systems Security Labs", "Bare-metal host hardening, tenant isolation, eBPF monitoring aur secure storage.", "Linux kernel, namespaces, cgroups, KVM, Firecracker, seccomp, AppArmor, SELinux, eBPF, Falco, host networking, storage access controls, NIST SP 800-88 secure deletion, Go, Rust, C, C++, agent-driven development aur secure defaults."),
]

ROLES = [
    ("all", "Tamam security areas", ()),
    ("application", "Application Security Engineer", ("appsec", "tooling", "devsecops", "practice")),
    ("security", "Security Engineer", ("ops", "appsec", "cloud", "tooling", "audit", "practice")),
    ("devsecops", "DevSecOps Engineer", ("devsecops", "tooling", "containers", "cloud", "practice")),
    ("consultant", "DevSecOps Consultant", ("devsecops", "practice", "tooling", "appsec", "cloud", "audit", "ops", "containers", "ai")),
    ("cloud", "Cloud Security Engineer", ("cloud", "ops", "audit", "containers", "practice")),
    ("kubernetes", "Container aur Kubernetes Security Consultant", ("containers", "cloud", "devsecops", "ops", "practice")),
    ("product", "Product Security / Vulnerability Management Engineer", ("tooling", "appsec", "devsecops", "practice")),
    ("platform", "Cloud Infrastructure / Platform Engineer", ("cloud", "containers", "devsecops", "ops", "practice")),
    ("ai", "AI Security Engineer", ("ai", "appsec", "ops", "practice")),
    ("systems", "Systems Security Engineer", ("systems", "cloud", "ops", "containers", "devsecops", "ai", "practice")),
]

LEVELS = [
    ("junior", "Junior", "Source, permissions aur runtime signals ko evidence ke saath samjhein."),
    ("engineer", "Engineer", "Control implement ya review karein aur uska outcome verify karein."),
    ("senior", "Senior", "Production risk, cross-team ownership aur policy trade-offs handle karein."),
    ("professional", "Professional Practice", "Decision, audit evidence aur business impact ko stakeholder ke liye jorein."),
]

# IDs link to an implemented mission or a specific planned outcome in the roadmap.
TASKS = [
    ("NP-101", "junior", "appsec", "PayLite ka secure source review", "Request flow aur trust boundary map karein.", "Threat diagram, source citation aur health-check ki hadd.", ()),
    ("NP-102", "junior", "devsecops", "Review token aur CI triage", "Review job ka access scope karein aur scanner decisions justify karein.", "Permission fixture check, alert rationale aur retest note.", ()),
    ("NP-103", "junior", "cloud", "Cloud IAM role scope karein", "Release worker ko required object prefix tak scope karein.", "IAM check, allow/deny matrix aur rollback plan.", ()),
    ("TRIAGE", "junior", "tooling", "Teen scanner alerts ka faisla", "Exposure, reachability aur owner se findings prioritize karein.", "Teen synthetic decisions, har finding ka rationale aur retest owner.", ("NP-101",)),
    ("NP-201", "engineer", "appsec", "PayLite receipt export ka security review", "Fictional PR review karein aur developer revision check karein.", "Finding, receipt contract checks aur review decision.", ("NP-101",)),
    ("REL-12", "engineer", "devsecops", "Release gate ka faisla", "Candidate evidence check karein aur staged rollout authorize ya hold karein.", "Decision report, artifact binding aur release rationale.", ("NP-102",)),
    ("NP-202", "engineer", "tooling", "Receipt pipeline ka release gate review", "Gate ki precision review karein aur changed scanner cases replay karein.", "Gate rationale, pass/hold matrix aur release handoff.", ("NP-201", "NP-102")),
    ("NP-203", "engineer", "containers", "PayLite image secure karein", "Local image harden karein aur runtime assumptions check karein.", "Image review, scan output aur rollback note.", ("NP-201", "REL-12")),
    ("IR-07", "engineer", "ops", "Checkout canary incident handle karein", "Cohort failure isolate karein aur recovery criteria validate karein.", "Cohort comparison, action report aur on-call handoff.", ("NP-101",)),
    ("AI-01", "engineer", "ai", "AI triage assistant ki boundaries", "Sanitized input, output verification aur approval enforce karein.", "Decision report, evidence IDs aur approved draft handoff.", ("TRIAGE",)),
    ("NP-204", "senior", "containers", "PayLite Kubernetes workload hardening review", "Pod, ServiceAccount aur network isolation ka defensive review karein.", "Control diff, local checks aur audit-to-canary rollout note.", ("NP-103",)),
    ("NP-301", "senior", "cloud", "AWS Terraform plan ka guardrail review", "Protected S3 plan par allow, hold aur block cases replay karein.", "Plan finding, guardrail matrix aur staged enforcement handoff.", ("NP-103", "NP-202")),
    ("NP-302", "senior", "cloud", "Azure guardrails design karein", "Managed identity, network aur policy ko safe rollout mein jorein.", "RBAC map, rollout evidence aur AWS/GCP control comparison.", ("NP-103", "NP-204")),
    ("NP-401", "senior", "ai", "RAG controls ka evaluation", "Retrieval scope aur untrusted documents par defensive regression suite plan karein.", "Sanitized cases, evaluation results aur approval boundaries.", ("AI-01",)),
    ("NP-304", "senior", "devsecops", "SDLC security standard review karein", "Plan se monitor tak controls, owner aur evidence ka contract define karein.", "Lifecycle policy, test strategy aur exception boundaries.", ("NP-201", "NP-202", "REL-12")),
    ("NP-305", "senior", "practice", "DevSecOps maturity jaiza", "People, Process aur Technology ke evidence par training baseline score karein.", "Assessment report, confidence aur prioritized actions.", ("NP-304",)),
    ("NP-303", "professional", "audit", "Receipt release ka control evidence", "Fictional control ko traceable release evidence se compare karein.", "Control reference, sample replay aur evidence handoff.", ("NP-201", "NP-202")),
    ("NP-402", "professional", "ai", "AI-assisted security workflow review", "Sanitized logs aur generated test draft ka engineer sign-off design karein.", "Evaluation log, failure cases aur approved runbook.", ("AI-01", "NP-401")),
    ("NP-501", "professional", "practice", "Cost, risk aur reliability ka faisla", "Simulated cost options compare karke executive recommendation likhein.", "ADR, assumed costs aur two-minute manager update.", ("IR-07", "NP-303")),
    ("NP-502", "professional", "practice", "Security Champions aur leadership brief", "Protected time aur outcome metrics ke saath two-team pilot recommend karein.", "Pilot charter, KPI baseline aur management decision request.", ("NP-305",)),
    ("NP-601", "professional", "practice", "NovaPay capstone defend karein", "Approved change se postmortem aur risk handoff tak evidence jorein.", "Sanitized portfolio aur reviewer ke sawalon ka jawab.", ("NP-303", "NP-402", "NP-501", "NP-502")),
    ("SYS-101", "junior", "systems", "Linux host ka security baseline", "SSH, kernel parameters, services aur file permissions review karke risks prioritize karein.", "Hardening checklist, prioritized findings aur rollback note.", ()),
    ("SYS-102", "engineer", "systems", "Tenant isolation ka design review", "Namespaces, cgroups, KVM aur Firecracker ki security boundaries compare karke isolation model defend karein.", "Isolation decision record, threat-model snippet aur tradeoff rationale.", ("SYS-101", "NP-103")),
    ("SYS-103", "engineer", "systems", "eBPF se runtime security monitoring", "Process, file aur network activity observe karke suspicious behavior ka detection plan banayein.", "Detection plan, example trace aur false-positive tuning note.", ("SYS-102", "IR-07")),
    ("SYS-104", "senior", "systems", "Storage access controls aur secure deletion", "Tenant storage isolation map karein aur NIST SP 800-88 secure deletion requirement design mein jorein.", "Access map, deletion procedure aur verification evidence.", ("SYS-103", "NP-301")),
    ("SYS-105", "professional", "systems", "Systems code ka security review aur agent validation", "Go, Rust, C ya C++ code review checklist, fuzz plan aur agent-generated change ka security validation likhein.", "Review checklist, fuzz plan aur agent-review record.", ("SYS-104", "AI-01")),
    ('NP-206', 'engineer', 'tooling', 'Vendor security assessment aur disclosure triage', 'Authorized assessment ka scope aur vendor findings ka handoff tayyar karein.', 'Expected 4 reports, 1 out of scope aur 1 duplicate pair. Sanitized intake script ka output, vendor handoff aur retest matrix jama karein.', ('TRIAGE', 'NP-201')),
    ('NP-207', 'engineer', 'appsec', 'White-box receipt contract aur AI patch ka jaiza', 'Source trace aur security contract tests se generated patch ka jaiza lein.', 'Matrix mein 1 allow aur 3 deny expected hain. Source citation, verified test output aur aik regression case jama karein.', ('NP-201',)),
    ("NP-208", "engineer", "appsec", "Client PR ka Secure by Design acceptance review", "UI, API aur data boundaries ko developer acceptance tests aur handoff se jorein.", "Four-case test matrix, source citation aur reviewer sign-off note.", ("NP-207",)),
    ('NP-306', 'senior', 'ops', 'SOC telemetry aur AI triage ka evidence replay', 'Endpoint, network aur cloud signals se incident timeline aur alert quality measure karein.', '18 second detect aur 42 second respond expected hain. D2 manual review mein jana chahiye. Timeline, Python output aur incident owner ko diya gaya handoff jama karein.', ('IR-07', 'AI-01')),
    ('NP-307', 'senior', 'ai', 'Agent aur MCP tool access ki guardrail', 'Browser ya agent ke tool intent par server-side authorization aur budget validate karein.', 'Expected 1 allow aur 4 deny. Policy tests, reason-coded deny log aur operator ko alert bhejne ki condition jama karein.', ('NP-401',)),
    ('NP-308', 'senior', 'ai', 'RAG ingest aur retrieval ki boundary', 'Data source approval, tenant scope aur result budget ko local assertions se enforce karein.', 'Given order mein D1 expected hai. D2 aur D3 kabhi return nahi hon. Guardrail tests, quarantine record aur missing tenant case jama karein.', ('NP-307', 'NP-401')),
    ('NP-309', 'senior', 'devsecops', 'SBOM aur provenance ke saath AI-assisted release gate', 'Dependency advisory aur build evidence ko release decision mein jorein.', 'Given sample mein mismatch ki wajah se HOLD aur ADVISORY-DEMO-1 ki aik match expected hai. Gate output, policy tests aur short manager summary jama karein.', ('NP-202', 'NP-304')),
]


def career_catalog(ready):
    return {
        "consulting": PROFILE,
        "systems": SYSTEMS_PROFILE,
        "areas": [dict(zip(("id", "title", "summary", "topics"), row)) for row in AREAS],
        "roles": [dict(zip(("id", "title", "areas"), row)) for row in ROLES],
        "levels": [dict(zip(("id", "title", "summary"), row)) for row in LEVELS],
        "tasks": [{**dict(zip(("id", "level", "area", "title", "task", "evidence", "requires"), row)),
                   "available": row[0] in ready, "consulting": consulting_note(row[0])}
                  for row in TASKS],
    }
