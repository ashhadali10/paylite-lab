"""Offline review contract for one fictional PayLite workload."""

KUBERNETES_REVIEW = {
    "folder": "kubernetes",
    "title": "PayLite Kubernetes workload hardening review",
    "file": "rendered-controls.json",
    "branch": "platform/receipt-worker-hardening",
    "author": "Bilal",
    "role": "Platform Engineer",
    "minutes": 35,
    "prepared": "Bilal ne receipt worker ke rendered Helm/GitOps controls ka simplified snapshot bheja. Worker ko Kubernetes API access ki zaroorat nahi.",
    "why": "Workload ko zaroorat se zyada node, API ya network access mile to aik compromise ka asar doosray workloads tak phail sakta hai.",
    "responsibility": "Pod, RBAC, identity aur allowed traffic ka scope review karein. Fix verify karke pehle audit, phir canary enforcement aur rollback ka handoff likhein.",
    "theory": "Pod Security Admission aur policy-as-code controls workloads ki admission par protections laga sakte hain. RBAC aur network isolation alag boundaries hain. Operator ke generated resources bhi review scope mein hon.",
    "flow": ["Helm / GitOps snapshot", "Admission review", "Worker identity", "Network aur runtime evidence"],
    "context": [
        ("Worker ka contract", "Named service account, API token mount aur RBAC grant ki zaroorat nahi. Sirf internal receipt API aur DNS egress required hai. Direct inbound traffic required nahi."),
        ("Defense-in-depth", "Unprivileged pod, no host namespaces ya mounts, dropped capabilities, RuntimeDefault seccomp aur read-only root filesystem. Proposed controls ko staging compatibility se compare karein."),
        ("Fleet rollout", "Kyverno ya OPA policy-as-code aur Pod Security Admission ko audit baseline se canary enforcement tak le jane ka plan likhein. Workload owner se exception expiry aur rollback agree karein. Runtime alerts ko observed behavior samjhein, policy pass ko runtime proof na samjhein."),
        ("Supply chain", "Approved base image, image scan aur SBOM ka evidence alag review karein. Yeh fixture image ya registry verify nahi karti."),
    ],
    "hint": "Dashboard par check apply karne se pehle har boundary alag check karein. Node access kam karna service account authority ya network traffic automatically restrict nahi karta.",
    "revision_message": "Bilal ne pod, identity aur network baseline revise ki hai. Checks ke hadood aur rollout ki compatibility review aap ke zimmedar hain.",
    "scope": "Local synthetic control snapshot. Live cluster, operators, Helm, runtime detection aur policy engines execute nahi hotay. Koi breakout ya privilege-escalation reproduction nahi.",
    "handoff": "Platform owner ko baseline finding, verified control, canary criteria, rollback aur baqi runtime evidence dein.",
    "fields": [("reference", "Pod, identity ya network field ka diff reference"),
               ("impact", "Workload aur doosri services par mumkin asar"),
               ("test_plan", "Expected controls, staging verification aur rollback")],
}

EXPECTED = {
    "pod": {"privileged": False, "allow_privilege_escalation": False, "run_as_non_root": True,
            "host_network": False, "host_pid": False, "host_ipc": False, "host_path_mounts": [],
            "drop_capabilities": ["ALL"], "add_capabilities": [], "seccomp": "RuntimeDefault",
            "read_only_root_filesystem": True},
    "identity": {"service_account": "receipt-worker", "automount_token": False, "rbac_grants": []},
    "network": {"default_deny_ingress": True, "default_deny_egress": True,
                "egress_allow": ["cluster-dns", "receipt-api"]},
}


def matches_control(observed, expected):
    return type(observed) is type(expected) and observed == expected


def workload_checks(snapshot):
    results = []
    for boundary, controls in EXPECTED.items():
        section = snapshot.get(boundary)
        for name, expected in controls.items():
            observed = section.get(name) if isinstance(section, dict) else None
            results.append((f"{boundary}.{name}", matches_control(observed, expected), str(observed), str(expected)))
    return results
