"""First-day curriculum and roadmap for NovaPay Global."""

MISSIONS = [
    {
        "id": "NP-101", "title": "PayLite ka secure source review", "team": "Payments Platform",
        "skill": "AppSec aur threat modeling", "minutes": 25, "difficulty": "Ibtidai",
        "scope": "Poora local · source sirf parhein",
        "context": "Aap NovaPay Global ki Payments Platform team mein naye engineer hain. Support pooch rahi hai ke service ka health signal asal mein kya batata hai.",
        "why": "Agar health signal ka scope clear ho, on-call team incident mein sahi dependency ko investigate karti hai.",
        "objective": "Request ka route trace karein, ek trust boundary mark karein aur health signal ki ek limitation likhein.",
        "prerequisites": "Repository aur terminal. Flask optional hai. Koi account ya credential darkaar nahi.",
        "architecture": "Client → HTTP → Flask route → JSON response. App ka token store process memory mein hai.",
        "concepts": "Route request ko handler tak le jata hai. Trust boundary wahan hoti hai jahan input ek naye trust level mein enter karta hai. Liveness ka matlab process jawab de raha hai.",
        "risk": "Incident INC-01 mein health green hai magar customer operation fail report ho raha hai. Support ko batayein kaunsa sawal health response se abhi bhi khula hai.",
        "safety": "Sirf local source aur optional in-process test client use karein. Koi service expose, customer data submit ya production request na karein. Simulated cloud cost $0.",
        "hints": ["Decorator aur us ke neeche function ko saath parhein.", "Dekhein handler response se pehle kaunsi dependencies ko check karta hai."],
        "troubleshooting": "rg available na ho to editor mein health search karein. Flask missing ho to source trace complete karein aur runtime check ko evidence mein skipped mark karein.",
        "verification": "Manual checklist. Route aur response prediction source se match karein, trust boundary diagram review karein aur liveness ki ek limitation document karein.",
        "evidence": "Route reference, request flow, boundary, test result ya skipped reason, aur remaining risk.",
        "cleanup": "Source review koi file change nahi karta. In-process test khatam hote hi local Flask client band ho jata hai.",
        "recall": "Green liveness se aap customer operation ke baare mein kya infer kar sakte hain?",
        "answer": "Process ne probe ka jawab diya. Customer operation aur dependencies ka health alag evidence mangta hai.",
        "executive": "Support lead ko do jumlon mein signal ka scope aur agla evidence request batayein.",
        "next": "NP-102 mein isi service ke change-review identity ka access scope dekhein.",
    },
    {
        "id": "NP-102", "title": "CI access aur scanner triage", "team": "Release Engineering",
        "skill": "CI/CD access aur vulnerability triage", "minutes": 45, "difficulty": "Ibtidai",
        "scope": "Poora local · GitHub token permissions aur synthetic scanner report",
        "context": "NovaPay Global ka review job repository contents read karta hai. Release Engineering ne token ka scope review ke liye bheja hai.",
        "why": "Job ki zaroorat se zyada access ho to accidental repository changes ka impact barh jata hai.",
        "objective": "Synthetic review job ka token scope narrow karein aur scanner alerts se release decision justify karein.",
        "prerequisites": "NP-101 ya HTTP aur repository basics. Python 3 aur editor. GitHub account darkaar nahi.",
        "architecture": "Review job → token permissions fixture → local static check. Fixture GitHub Actions ke permissions block ki simplified representation hai.",
        "concepts": "Least privilege mein identity ko sirf required operations milte hain. Read inventory ka kaam karti hai. Write repository state change kar sakti hai.",
        "risk": "Change-review token ko contents read se zyada permissions mil rahi hain. Review job ka kaam source inspect karna hai. Owner Release Engineering hai.",
        "safety": "Sirf lab/novaops/review-permissions.json edit karein. Real workflows, secrets ya remote runners use karne se pehle owner approval aur test branch verification chahiye. Simulated cloud cost $0.",
        "hints": ["Job contents read karti hai. Har doosri permission ko purpose se justify karein.", "GitHub permissions vocabulary mein read, write aur none ka difference dekhein."],
        "troubleshooting": "Check JSON error de to json.tool se syntax dekhein. File mil na rahi ho to repository root aur exact path check karein.",
        "verification": "Automatic static check fixture mein required contents read aur extra effective grants ki absence check karta hai. Actual workflow settings, inheritance, branch protection aur runner execution manual review hain.",
        "evidence": "Pehla aur aakhri check, permission ka reason, triage faislay aur rollback ke baad baqi risk.",
        "cleanup": "Apni original fixture values pehle note karein. Rollback ke liye editor se wahi values restore karein aur check dobara chalayein.",
        "recall": "Review identity ko publish identity se separate rakhne ka faida kya hai?",
        "answer": "Read-only review task ke paas release mutation authority nahi hoti, is liye unintended write ka scope kam hota hai.",
        "executive": "Release lead ko allowed activity aur reduced change risk do jumlon mein explain karein.",
        "next": "NP-103 mein action aur resource scope ko cloud identity par apply karein.",
        "reading": ["GitHub Actions workflow syntax · permissions", "https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions"],
    },
    {
        "id": "NP-103", "title": "Cloud release role ka scope", "team": "Cloud Platform",
        "skill": "Cloud IAM", "minutes": 35, "difficulty": "Ibtidai",
        "scope": "Juzwi simulation · offline IAM policy check",
        "context": "NovaPay Global release worker ko synthetic bucket novapay-training ke releases/ prefix se artifacts read karne hain. Cloud Platform ne role review ticket diya hai.",
        "why": "Action aur resource scope mil kar release worker ke access aur potential incident impact ko limit karte hain.",
        "objective": "Fixture mein sirf s3:GetObject ko synthetic releases prefix ke object ARN tak scope karein.",
        "prerequisites": "NP-102 ya least privilege basics. Python 3 aur editor. AWS CLI, credentials aur emulator darkaar nahi.",
        "architecture": "Release worker → role identity policy fixture → simulated artifact bucket object scope. Checker ek constrained document shape inspect karta hai.",
        "concepts": "Principal kaun hai, action kya hai, resource kis par hai. Object ARN bucket ARN se alag hota hai. Azure RBAC mein role aur scope ka similar maqsad hai magar evaluation model alag hai.",
        "risk": "Release role ke broad grant se unrelated artifacts ka access ya mutation ho sakti hai. Owner Cloud Platform hai.",
        "safety": "Sirf lab/novaops/release-role.json edit karein. Cloud account, API, Terraform apply aur emulator ki zaroorat nahi. Production mein owner approval, staging, monitoring aur rollback chahiye. Simulated cloud cost $0.",
        "hints": ["Bucket name aur object path ko alag mark karein. GetObject object par apply hota hai.", "Wildcard ka use required prefix ki object keys tak limited rakhein."],
        "troubleshooting": "JSON parse fail ho to quotes aur commas check karein. Check scope reject kare to bucket ARN aur object ARN compare karein.",
        "verification": "Automatic static check single Allow statement, exact action aur expected synthetic resource scope inspect karta hai. Manual review mein matrix aur AWS policy interactions samjhayen. Trust policies, explicit denies, SCPs aur bucket policies evaluate nahi hotin.",
        "evidence": "Pehla aur aakhri check, expected allow/deny matrix, owner, rollback aur baqi risk.",
        "cleanup": "Editor se sirf apni fixture changes undo karein jab baseline replay chahiye. Koi cloud resource provision nahi hua.",
        "recall": "Identity policy akeli effective AWS access prove kyun nahi karti?",
        "answer": "Account, resource aur org-level policies aur explicit denies bhi evaluation par asar dal sakte hain.",
        "executive": "Cloud owner ko batayein allowed kaam kya hai aur real rollout se pehle kaunsa evidence chahiye.",
        "next": "Weekly reflection mein application, CI aur cloud trust boundaries compare karein. Containers path planned hai.",
        "reading": ["AWS IAM policies and permissions", "https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies.html"],
    },
]

ROADMAP = [
    {"id": m["id"], "title": m["title"], "topic": m["skill"], "requires": MISSIONS[i-1]["id"] if i else "None", "status": "Implemented"}
    for i, m in enumerate(MISSIONS)
] + [
    {"id": key, "title": title, "topic": topic, "requires": parent, "status": "Planned"}
    for key, title, topic, parent in [
        ("NP-201", "Bunyadi concepts aur AppSec review", "Linux, DNS, TLS, Git, APIs, databases, deployment, threat modeling, code review and triage", "NP-101"),
        ("NP-202", "Release gates lagayein aur verify karein", "Dependency policy, SBOMs, pipeline identities and secrets", "NP-102, NP-201"),
        ("NP-203", "Container mein PayLite deliver karein", "Image hardening, registries, observability and rollback", "NP-202"),
        ("NP-204", "Kubernetes workload chalayein", "RBAC, networking, audit-first admission and troubleshooting", "NP-203"),
        ("NP-301", "AWS security operations ki mashq", "Organizations, IAM, VPC, EC2, S3, KMS, Secrets Manager, CloudTrail, CloudWatch, Config, GuardDuty, Security Hub and IaC", "NP-103, NP-204"),
        ("NP-302", "Azure security operations ki mashq", "Entra ID, management groups, subscriptions, RBAC, managed identities, VNets, NSGs, storage, Key Vault, Policy, monitoring, Defender and Sentinel", "NP-103, NP-204"),
        ("NP-303", "Governance aur incident response ki mashq", "NIST CSF and controls, CIS, ISO 27001, PCI DSS, evidence, monitoring, containment and recovery", "NP-301, NP-302"),
        ("NP-401", "AI aur LLM ki defensive security", "RAG, embeddings, vector stores, data classification, prompt injection defenses, tool permissions, evaluations and governance", "NP-303"),
        ("NP-402", "Roz ke engineering kaam mein AI", "Sanitized logs, code, policies, triage, test design and human review", "NP-401"),
        ("NP-501", "FinOps aur management ko update", "Simulated costs, trade-offs, ADR and executive risk update", "NP-303"),
        ("NP-601", "NovaPay ka aakhri project", "Approved change, incident review and sanitized portfolio", "NP-402, NP-501"),
    ]
]

PLACEMENT = [
    ("NP-101", "Health endpoint ka 200 kis claim ko directly support karta hai?", ["Route ne jawab diya", "Saari dependencies healthy hain", "Service secure hai"], 0),
    ("NP-102", "Review job sirf repository parhti hai. Kaunsi permission fit hai?", ["Admin", "Contents read", "Contents write"], 1),
    ("NP-103", "Artifact access mein blast radius kam karne ke liye kya scope karein?", ["Sirf region name", "Sirf username", "Action aur resource"], 2),
]

GLOSSARY = {
    "Trust boundary": "Jahan data ya request ek trust level se doosre mein jati hai.",
    "Liveness": "Signal ke running process probe ka jawab de raha hai.",
    "Least privilege": "Identity ko kaam ke liye minimum zaroori access dena.",
    "ARN": "AWS resource ka structured identifier.",
    "Residual risk": "Control apply hone ke baad baqi reh janay wala risk.",
    "Threat model": "Asset, data flow, trust assumptions aur controls ka naqsha.",
    "SAST": "Source ya compiled code ko analyze karke potential security issues flag karta hai.",
    "SCA": "Dependencies ki inventory aur un se related security alerts check karta hai.",
    "DAST": "Running application ke behavior ko authorized test scope mein inspect karta hai.",
    "SBOM": "Software ke components ki inventory. Finding ka affected artifact identify karne mein help karti hai.",
    "OIDC": "Identity assertion ka standard. CI se short-lived cloud access design karne mein use ho sakta hai.",
    "Evidence": "Observed result jis se aap kisi specific claim ko support karte hain.",
}
