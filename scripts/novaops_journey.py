"""Job-oriented sequence for the existing NovaPay curriculum."""

STAGES = [
    {"id": "P0", "title": "AppSec aur DevSecOps ka core", "effort": "6–10 ghantay",
     "why": "Bug bounty se finding aur impact ki practice ka faida uthayein. Pehle developer ko source evidence, fix aur retest ke saath handoff dena seekhein. Phir isi kaam ko pipeline gate mein jorein.",
     "outcome": "Aik review ki hui PR, authorization regression, CI gate aur release evidence.",
     "tasks": ["NP-201", "NP-207", "NP-208", "NP-202", "NP-304", "NP-309"]},
    {"id": "P1", "title": "Enterprise mein kaam own karein", "effort": "9–16 ghantay",
     "why": "Core PR aur pipeline evidence ke baad release identity, cloud, containers aur control ownership ko usi application se jorein.",
     "outcome": "Scope aur remediation handoff, cloud/Kubernetes review, incident summary aur portfolio.",
     "tasks": ["NP-206", "REL-12", "NP-103", "NP-203", "NP-301", "NP-204", "IR-07", "NP-303",
               "AI-01", "NP-402", "NP-502", "NP-601"]},
    {"id": "P2", "title": "Role ke mutabiq specialization", "effort": "8–16 ghantay",
     "why": "Target vacancy mein additional responsibility ho to focused practice chunain.",
     "outcome": "RAG aur agent eval, Azure design ya platform assurance ka targeted artifact.",
     "tasks": ["NP-302", "NP-305", "NP-401", "NP-307", "NP-308", "NP-306", "NP-501", "SYS-102", "SYS-105"]},
    {"id": "P3", "title": "Bunyaad ka review aur baad ki practice", "effort": "3–6 ghantay",
     "why": "Zaroorat par Git, Linux, IAM ya alert triage ka gap cover karein. Runtime internals aur retention ko relevant ticket ke saath parhein.",
     "outcome": "Focused refresher note aur jis core task mein gap tha us ka dobara review.",
     "tasks": ["NP-101", "NP-102", "TRIAGE", "SYS-101", "SYS-103", "SYS-104"]},
]
OUTSIDE = []  # Existing missions all support at least one target or adjacent skill.

# Lead task, refresher, scenario, options, answer, rationale.
DIAGNOSTIC = [
    ("NP-201", "NP-101", "Receipt API mein browser action chhupa deta hai. Backend review mein kis cheez ko source aur test se verify karenge?",
     ["UI mein action chhupa hona", "Authenticated caller ka server-side tenant aur resource access", "Response ka JSON format"],
     1, "UI presentation aur API authorization ki boundaries alag hain. Handler aur data-access trace se check karein."),
    ("NP-202", "NP-102", "Review job sirf source parhti hai. Identity aur gate review mein pehla faisla kya hoga?",
     ["Review aur publish ko aik write token dein", "Har scanner alert par release fail karein", "Review ko read scope dein aur scanner failure ko finding se alag handle karein"],
     2, "Job ke access aur scanner result ki semantics alag verify karein."),
    ("NP-301", "NP-103", "Cloud worker approved receipt prefix sirf read karta hai. Review ka evidence kya hoga?",
     ["Principal, action aur resource matrix mein aik allowed aur do denied cases", "Sirf bucket ka naam", "Aik successful request se saaray grants confirm karna"],
     0, "Positive case availability cover karta hai aur negative cases permission ki boundary."),
]

# Topic, expected depth, role relevance, learning evidence, mission links.
SKILLS = [
    ("Threat modeling, web/API aur developer retest", "P0 · Hands-on proficiency",
     "Application Security, Product Security",
     "Bug bounty ka impact assessment reuse karein. HTTP aur Git aana assume hai, diagnostic se check hoga. Data flow, authentication, authorization aur testable fix ko review mein explain karein.",
     ["NP-101", "NP-201", "NP-207"]),
    ("Secure software delivery aur cross-stack review", "P0 · Hands-on proficiency",
     "Application Security, DevSecOps, Product Security",
     "Aik stack mein code aur test likhein. Java/Spring, C#/ASP.NET, JavaScript/TypeScript aur Vue/React mein handler, policy aur UI boundary identify karna working knowledge hai. Secure by Design, Zero Trust, OWASP aur CWE ko acceptance criteria mein apply karein.",
     ["NP-208", "NP-304", "NP-502"]),
    ("Git, scanning, gates aur supply chain", "P0 · Hands-on proficiency",
     "DevSecOps, Application Security",
     "PR review aur read-only token scope ke baad SAST, SCA, secrets aur IaC findings triage karein. DAST aur IAST ke liye working knowledge se shuru karein. Scan error, false positive, SBOM aur provenance ka release matrix banayein.",
     ["NP-102", "NP-202", "NP-309", "REL-12"]),
    ("Linux, container, Kubernetes, cloud aur IaC", "P1 · Hands-on proficiency aik provider par",
     "DevSecOps, Cloud Security",
     "Linux permissions, HTTP/DNS/TLS aur scripting refresher zaroorat par. AWS/IAM/Terraform par evidence dein. Azure, GCP, IONOS aur CNAPP/CSPM ka working knowledge role ke mutabiq. Kubernetes identity, policies aur rollout local snapshot se review karein.",
     ["SYS-101", "NP-103", "NP-203", "NP-301", "NP-204", "NP-302"]),
    ("Vulnerability management, assurance aur incident handoff", "P1 · Hands-on proficiency",
     "Product Security, Application Security",
     "Bug bounty intake ko owner, retest aur closure tak le jayein. Observability se incident timeline banayein. Customer assurance, NIST SSDF, CIS, ISO 27001 aur SOC 2 control evidence samjhein. NIS2 aur EU CRA awareness mein Compliance se applicability confirm karein.",
     ["NP-206", "IR-07", "NP-303", "NP-601"]),
    ("AI-assisted review aur client delivery", "P1 · Working knowledge, P2 · Specialization",
     "Application Security, Product Security, Applied AI Forward Deployed Engineer",
     "Sanitized context aur source-grounded AI output review karein. Mistral-style client pilot ke liye RAG eval, Python API boundary, tool approvals, acceptance metric aur customer handoff combine karein. Fine-tuning aur production model serving baad ki specialization hain.",
     ["AI-01", "NP-402", "NP-307", "NP-308"]),
]
