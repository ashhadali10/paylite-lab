"""Job-derived responsibilities and synthetic scanner triage."""

COMPETENCIES = [
    ("Application aur Product Security", "PayLite feature ka secure design aur source review", "Data flow, trust boundary, API authorization, secure defaults aur Java, Python aur Node.js source review", "NP-101, NP-201", "Diagram, source citation aur proposed regression assertion", "Peer diagram aur finding ko code se trace kare."),
    ("Security Tooling aur Vulnerability Management", "Release alerts ko verify aur prioritize karna", "SAST source, SCA dependencies, DAST authorized staging, IAST instrumented runtime aur scoped client pentest report ke different signals", "TRIAGE, NP-202, NP-304", "Triage decisions, rationale, owner aur retest plan", "Synthetic classification check aur rationale ka manual review."),
    ("DevSecOps aur Supply Chain", "CI runner ki access aur release gate review karna", "Least privilege, Git review, short-lived OIDC, SBOM, pinned artifacts aur lifecycle governance", "NP-102, NP-202, REL-12, NP-304", "Permission diff, gate decision, expected fail/pass evidence", "Local fixture inspect karein aur hosted runner ko separately validate karein."),
    ("Containers aur Kubernetes", "PayLite workload deploy aur troubleshoot karna", "Docker, registries, Kubernetes RBAC, network isolation, observability, resource limits, upgrades aur OpenShift concepts", "NP-203, NP-204", "Image baseline, manifest diff aur healthy rollout", "Disposable cluster mein policy aur rollback verify karein."),
    ("Cloud aur Infrastructure", "Release worker aur cloud resources ka scope review karna", "IAM, Terraform state aur drift, AWS aur Azure governance, GCP comparison, edge exposure aur WAF", "NP-103, NP-301, NP-302", "Access matrix, scoped policy aur approvals", "Fixture scope check karein aur real provider behavior ke liye staged plan likhein."),
    ("Security Operations aur Reliability", "Support signal triage aur recovery coordinate karna", "Liveness, monitoring, alert tuning, on-call, break-glass aur disaster recovery", "NP-101, IR-07", "Signal ki limitation, incident timeline aur runbook", "Manual review mein observation, inference aur escalation alag rakhein."),
    ("Compliance aur Audit", "PayLite control se audit evidence tak trace banana", "NIST, CIS, ISO/IEC 27001, NIS2 aur EU CRA ki scope research", "NP-303", "Control source, version, owner, exception aur remediation record", "Applicable scope aur evidence coverage ko reviewer confirm kare."),
    ("AI aur Security Engineering", "Sanitized alerts par AI-assisted triage review karna", "RAG, prompt injection defenses, limited tool access, evaluation aur human approval", "AI-01, NP-401, NP-402", "Sanitized input, expected result, errors aur human sign-off", "Local synthetic inputs se defense aur limitations evaluate karein."),
    ("Communication aur Professional Practice", "Developer aur manager ko decision handoff karna", "People/Process/Technology assessment, Security Champions, trade-offs, ownership aur optional German/English executive brief", "NP-305, NP-501, NP-502", "Support update, PR-style note aur cloud rollout handoff", "Peer check kare ke rationale, next action aur owner clear hain."),
    ("Linux Systems aur Bare-Metal Security", "Bare-metal fleet par security controls build aur operate karna", "Linux kernel, host hardening, tenant isolation (namespaces, cgroups, KVM, Firecracker), eBPF runtime monitoring, storage access controls, NIST SP 800-88 secure deletion, Go/Rust/C/C++ systems programming aur agent-driven development", "SYS-101, SYS-102, SYS-103, SYS-104, SYS-105", "Hardening baseline, isolation decision record, detection plan, secure deletion evidence aur agent-review record", "Har control ka security, reliability aur usability par effect defend karein."),
]

TRIAGE = [
    {"id": "SCAN-01", "title": "Release dependency alert", "source": "SCA",
     "signal": "Synthetic package ka vulnerable version deploy hone wale artifact mein confirm hua. Release team ne running code path aur customer exposure confirm ki hai.",
     "decision": "block", "feedback": "Release owner se upgrade aur regression retest mangain. Evidence se exposure confirm hai."},
    {"id": "SCAN-02", "title": "Sample key alert", "source": "Secrets detection",
     "signal": "Match training docs ka literal PLACEHOLDER_NOT_A_CREDENTIAL hai. File build artifact mein nahi jati aur reviewer ne sample value confirm ki.",
     "decision": "close", "feedback": "False positive ki reason aur exact fixture scope record karein. Global rule disable karne se relevant findings miss ho sakti hain."},
    {"id": "SCAN-03", "title": "Source pattern alert", "source": "SAST",
     "signal": "Tool ne risky pattern flag kiya. Report mein data flow aur reachable caller ka evidence missing hai.",
     "decision": "investigate", "feedback": "Code owner se caller aur input flow ka evidence mangain. Scanner severity akeli gate decision ke liye kaafi nahi."},
]

RESOURCES = [
    ("NIST SSDF", "Existing SDLC mein secure development practices integrate karne ki reading.", "https://csrc.nist.gov/pubs/sp/800/218/final"),
    ("OWASP SAMM", "Maturity assessment aur improvement planning ka official reference. NovaPay ki People/Process/Technology rubric alag hai.", "https://owaspsamm.org/model/"),
    ("OWASP Security Champions Guide", "Champion role, leadership support, programme artifacts aur lessons ki guidance.", "https://owasp.org/projects/security-champions-guide"),
    ("GitHub Code Scanning", "Alert ko triage aur prioritize karne ka context. NP-102 ka report synthetic hai.", "https://docs.github.com/en/code-security/concepts/code-scanning/code-scanning"),
    ("GitHub Actions permissions", "Review aur publish jobs ki token authority compare karein.", "https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions"),
    ("AWS IAM policies", "Principal, action, resource aur additional policy layers samjhein.", "https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html"),
    ("NIST CSF 2.0", "Planned audit mission mein risk outcomes aur evidence organize karne ki reading.", "https://www.nist.gov/cyberframework"),
    ("OWASP GenAI Security Project", "Planned AI mission ke liye 2025 LLM risk categories aur mitigations.", "https://genai.owasp.org/llm-top-10/"),
    ("Firecracker security", "MicroVM isolation model, design choices aur security boundaries ka official documentation.", "https://firecracker-microvm.github.io/docs/security-design/"),
    ("Linux kernel namespaces", "Kernel namespaces aur cgroups ke isolation primitives ki manpage reference.", "https://man7.org/linux/man-pages/man7/namespaces.7.html"),
    ("eBPF documentation", "eBPF se kernel-level observability aur runtime security monitoring ki foundation.", "https://ebpf.io/what-is-ebpf/"),
    ("NIST SP 800-88", "Media sanitization aur secure data deletion ka official guideline.", "https://csrc.nist.gov/pubs/sp/800/88/r1/final"),
    ("SLSA 1.2", "NP-309 mein build provenance aur artifact verification ka reference.", "https://slsa.dev/spec/v1.2/"),
    ("NIST SP 800-61 Rev. 3", "NP-306 incident response, escalation aur recovery handoff ki official reading.", "https://csrc.nist.gov/pubs/sp/800/61/r3/final"),
    ("ISO/IEC 27001:2022", "NP-206 mein ISMS aur assessment evidence ki mapping ka reference.", "https://www.iso.org/standard/27001"),
    ("Sysmon events", "NP-306 mein Windows event fields aur observer ki hadood samjhein.", "https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events"),
    ("AWS security audit logging", "CloudTrail, IAM aur networking controls ke saath AWS control plane ka audit review.", "https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html"),
]
