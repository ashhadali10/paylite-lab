"""Systems Security Engineer role profile derived from a real job description.

Reference posting: "Systems Security Engineer" at Blacksmith. The role builds and
operates security controls for a bare-metal fleet, with responsibility extending
to the AWS control plane, application services and the broader organization.
The profile below maps each posting requirement to platform modules so a learner
can track evidence against every line of the JD.
"""

PROFILE = {
    "role": "systems",
    "title": "Systems Security Engineer",
    "company": "Blacksmith (reference JD)",
    "context": ("Bare-metal fleet par security controls build aur operate karein. Zimmedari AWS control plane, "
                "application services aur poore organization tak phailti hai. Systems engineers ke saath mil kar "
                "production systems harden karein, workload isolation mazboot karein aur security issues investigate "
                "karke remediation tak drive karein. Yeh posting Systems Security Engineer role focus ka source hai."),
    "duties": [
        ("risk", "Bare-metal fleet, AWS control plane, application services aur organization bhar mein security risks identify, prioritize aur remediate karein."),
        ("isolation", "Platform bhar mein tenant isolation, host hardening, network boundaries aur access controls mazboot karein."),
        ("controls", "Secure configuration, vulnerability remediation, intrusion detection aur response ke automated controls build aur operate karein — production reliability ya performance compromise kiye baghair unki effectiveness validate karein."),
        ("incident", "Security incidents investigate aur respond karein aur remediation ko completion tak drive karein."),
        ("defaults", "Engineering aur IT ke saath secure defaults aur practical security standards establish karein — security, reliability aur usability ka balance rakhte hue."),
    ],
    "fit": [
        "Strong Linux systems experience — kernel, networking aur storage stack par production issues debug karna.",
        "Security fundamentals: least privilege, defense in depth, threat modeling — risks ko technical solutions mein translate karna.",
        "Virtualization aur Linux isolation primitives: Firecracker, KVM, namespaces, cgroups — unki security boundaries aur tradeoffs samajhna.",
        "Storage access controls, tenant isolation aur secure data deletion samajhna.",
        "eBPF se runtime security monitoring: process, file aur network activity observe karke suspicious behavior detect karna.",
        "Production AWS environments secure karna: IAM, networking, audit logging.",
        "Go, Rust, C, C++ ya similar mein production code likhna aur debug karna; config management aur IaC se security changes automate karna.",
        "Agent-driven development: coding agents direct karna, unki changes review karna, correctness aur security validate karna.",
        "Mushkil problems ko practical solutions mein turn karna, implementation se production rollout tak ownership lena, aur tradeoffs engineers, leadership aur non-technical partners ko samjhana.",
    ],
    "requirements": ("Posting security engineering, systems engineering aur SRE backgrounds ko welcome karti hai. Strong systems "
                     "fundamentals aur apne operate kiye infrastructure ko secure karne ka demonstrated interest darkaar hai. "
                     "Lab practice in hiring requirements ki verification nahi karti."),
    "capabilities": [
        ("linux", "Linux systems fundamentals", ("SYS-101",)),
        ("isolation", "Tenant isolation aur virtualization", ("SYS-102", "NP-204")),
        ("ebpf", "eBPF runtime security monitoring", ("SYS-103",)),
        ("storage", "Storage access controls aur secure deletion", ("SYS-104",)),
        ("code", "Systems programming (Go, Rust, C, C++)", ("SYS-105",)),
        ("aws", "AWS control plane security", ("NP-103", "NP-301")),
        ("response", "Incident investigation aur remediation", ("IR-07",)),
        ("agentic", "Agent-driven development review", ("AI-01", "NP-402")),
    ],
}

# How each posting requirement shows up as engineering work in the lab.
MODULES = {
    "SYS-101": ("Linux host ka security baseline banaein. SSH config, kernel parameters, running services aur file permissions review karein aur har finding ko risk se link karein.",
                "Hardening checklist, prioritized findings aur rollback note.",
                "Har control ka reliability ya usability par expected effect alag likhein."),
    "SYS-102": ("Namespaces, cgroups, KVM aur Firecracker ki security boundaries compare karein. Tenant workload ke liye isolation model choose karke uski tradeoffs defend karein.",
                "Isolation decision record aur threat-model snippet.",
                "Har primitive ka escape surface aur performance cost explain karein."),
    "SYS-103": ("eBPF se process, file aur network activity observe karne ka detection plan likhein. Suspicious behavior ke liye rule idea aur false-positive budget suggest karein.",
                "Detection plan, example trace aur tuning note.",
                "Observation, inference aur alert ka farq clearly rakhein."),
    "SYS-104": ("Storage par tenant access controls map karein aur secure deletion requirement (NIST SP 800-88 reference) ko design mein jorein.",
                "Access map, deletion procedure aur verification evidence.",
                "Media type aur encryption state ke hisaab se deletion claim ki scope likhein."),
    "SYS-105": ("Go, Rust, C ya C++ ke security-relevant behavior (memory safety, error handling, parsing) ka review checklist banayein aur fuzzing test plan propose karein.",
                "Review checklist, fuzz plan aur agent-generated code ka review record.",
                "Agent-driven change ka diff, tests aur security validation alag evidence karein."),
}
