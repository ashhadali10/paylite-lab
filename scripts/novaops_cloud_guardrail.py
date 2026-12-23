"""Offline, scope-limited review of synthetic Terraform plan snapshots."""

from copy import deepcopy

ADDRESS = "aws_s3_bucket_public_access_block.receipts"
BUCKET = "novapay-receipts-training"
FLAGS = ("block_public_acls", "ignore_public_acls", "block_public_policy", "restrict_public_buckets")

CLOUD_REVIEW = {
    "folder": "aws-guardrail",
    "title": "AWS Terraform plan ka guardrail review",
    "file": "receipt-bucket-plan.json",
    "branch": "platform/receipt-bucket-guardrail",
    "author": "Bilal",
    "role": "Cloud Platform Engineer",
    "minutes": 35,
    "prepared": "Bilal ne private receipt store ke Terraform change ka synthetic plan export PR review ke liye bheja. Release workflow is snapshot ka decision use karega.",
    "why": "Guardrail protected storage ka baseline preserve kare aur unrelated changes ko block karne se bache. Unknown value par green result rollout ka risk barhata hai.",
    "responsibility": "Plan ka address, actions, after aur after_unknown compare karein. Har relevant case ka allow, hold ya block decision justify karein. Revised snapshot replay karein aur monitor se enforce honay ke liye rollout note likhein.",
    "theory": "Guardrail aik repeatable deployment rule hai. Terraform plan mein after proposed values deta hai. after_unknown mein true ka matlab stage par value abhi resolve nahi hui. S3 Block Public Access bucket, account aur organization scope par interact karta hai. Local gate sirf is bucket ki declared settings check karta hai.",
    "flow": ["Terraform plan fixture", "PR guardrail", "Staging review", "Production approval"],
    "context": [
        ("Cloud policy", "Protected synthetic receipt bucket ke four Block Public Access flags known aur true hon. Deletion ya replacement ko reviewer ke paas block karein. Missing ya unknown evidence par hold karein."),
        ("Relevant astar", "Unrelated resources private receipt scope ke liye risk finding nahi. Unrelated-only snapshot receipt control ka proof bhi nahi."),
        ("Rollout handoff", "Pehle staging reports mein allow/hold/block compare karein. Cloud Platform se connectivity verify, Architecture se required consumer patterns aur AppSec se scope approval lein. False positives aur rollback trigger document karke enforcement request karein."),
    ],
    "hint": "Unknown aur explicitly false ka result alag hona chahiye. Protected guardrail missing ho to empty result ko pass na dein.",
    "revision_message": "Bilal ne missing plan evidence resolve karke revised snapshot diya hai. Approved value, known disabled value, unknown flag, deleted control aur unrelated change ke cases compare karein.",
    "scope": "Reduced synthetic Terraform plan. Koi provider, AWS credential, Terraform init/plan/apply ya account call nahi. Actual effective access aur organization policies separate validate karni hain.",
    "handoff": "Evidence ka decision, staging se enforcement ka owner aur rollout/rollback trigger likhein.",
    "fields": [("reference", "Resource address aur plan field"), ("impact", "Exposure aur intended consumer par asar"),
               ("test_plan", "Allow / hold / block matrix aur rollout validation")],
}


def plan_decision(plan):
    version = plan.get("format_version")
    changes = plan.get("resource_changes")
    if not isinstance(version, str) or not version.startswith("1.") or not isinstance(changes, list):
        return "hold"
    matches = [item for item in changes if isinstance(item, dict) and item.get("address") == ADDRESS]
    if len(matches) != 1:
        return "hold"
    resource = matches[0]
    if resource.get("mode") != "managed" or resource.get("type") != "aws_s3_bucket_public_access_block":
        return "hold"
    change = resource.get("change")
    if not isinstance(change, dict) or not isinstance(change.get("actions"), list):
        return "hold"
    actions = change["actions"]
    if "delete" in actions:
        return "block"
    after, unknown = change.get("after"), change.get("after_unknown")
    if actions not in (["no-op"], ["create"], ["update"]) or not isinstance(after, dict) or not isinstance(unknown, dict):
        return "hold"
    if after.get("bucket") != BUCKET or unknown.get("bucket", False) is not False:
        return "hold"
    if any(unknown.get(key, False) is False and after.get(key) is False for key in FLAGS):
        return "block"
    if any(unknown.get(key, False) is not False or after.get(key) is not True for key in FLAGS):
        return "hold"
    return "allow"


def guardrail_checks(plan):
    cases = [("Revised protected plan", plan, "allow")]
    # Policy edge cases are built independently so a malformed candidate cannot mask case results.
    secure_change = {"address": ADDRESS, "type": "aws_s3_bucket_public_access_block", "mode": "managed",
                     "change": {"actions": ["update"], "after": {"bucket": BUCKET, **dict.fromkeys(FLAGS, True)}, "after_unknown": {}}}
    for label, new_change, expected in [
        ("Public-access flag disabled", {"after": {**secure_change["change"]["after"], FLAGS[0]: False}}, "block"),
        ("Value unknown", {"after_unknown": {FLAGS[0]: True}}, "hold"),
        ("Guardrail replacement", {"actions": ["delete", "create"]}, "block"),
    ]:
        item = deepcopy(secure_change)
        item["change"].update(new_change)
        cases.append((label, {"format_version": "1.2", "resource_changes": [item]}, expected))
    unrelated = {"address": "aws_s3_bucket_public_access_block.docs"}
    cases.append(("Unrelated update alongside receipt guardrail", {"format_version": "1.2", "resource_changes": [secure_change, unrelated]}, "allow"))
    cases.append(("No receipt guardrail evidence", {"format_version": "1.2", "resource_changes": [unrelated]}, "hold"))
    results = []
    for label, snapshot, expected in cases:
        actual = plan_decision(snapshot)
        results.append((label, actual == expected, actual, expected))
    return results
