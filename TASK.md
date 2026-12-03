# Lab 1: First security engineer at PayLite

## Scenario

You are the first security engineer at **PayLite**, a small fintech startup that builds a card-tokenization API. Compliance has said PayLite cannot launch without a secure software delivery lifecycle (SDLC). A previous contractor left behind a working but insecure delivery setup: a Python app, Terraform, and CI configuration.

Your job in week one is to find what is wrong, fix it, and prove it is fixed.

## Objective

By the end of this lab you should be able to:

1. Audit a delivery pipeline and infrastructure config as a security engineer, and rank findings by risk.
2. Replace long-lived cloud credentials with short-lived federated credentials (OIDC).
3. Write least-privilege IAM policies and justify every statement in them.
4. Build a CI pipeline with severity-based blocking gates for SAST, dependency and image scanning, and secret scanning.
5. Secure Terraform with IaC scanning and custom policy-as-code checks on the plan.
6. Attack your own hardened pipeline and prove the controls hold.
7. Sign container images and verify the signature before deploy.
8. Write a Secure SDLC policy that a CTO could sign, and defend it under review.

## How the lab runs

- The lab runs in **7 phases**, one at a time. Each phase has a task, acceptance criteria, and a checkpoint question.
- **You do the work.** The mentor verifies your evidence (commands, output, diffs) and gives PASS/FAIL per criterion.
- **No spoilers.** If you are stuck, ask for a hint. Hints come in three tiers: area, then concept or tool, then the full solution with explanation.
- **Evidence first.** Paste the actual command output. Describe what you expected and what you got.
- **Free resources only.** Real AWS free tier is not available here, so LocalStack is the cloud target. GitHub public repo for branch protection. No paid tools.

## Phases

| Phase | Name | What you do |
|---|---|---|
| 0 | Environment bootstrap | Confirm the tools, LocalStack, GitHub, and repo are working. |
| 1 | Assessment | Audit the legacy repo, find the flaws, score yourself, write a risk statement for each critical finding. |
| 2 | Identity and secrets | Remove long-lived AWS keys, design OIDC federation, write a least-privilege policy, add Gitleaks, clean git history. |
| 3 | Pipeline gates | Rebuild CI with Semgrep, Trivy, and Gitleaks as blocking gates, pin actions by SHA, fix pipeline injection, add branch protection and required reviews. |
| 4 | Infrastructure as code | Fix Terraform, add Checkov, write 3 Conftest/OPA policies, reject non-compliant plans in CI. |
| 5 | Red team | Attack your own pipeline with three simulated attacks and prove each is blocked or detected. |
| 6 | Sign and close | Sign the image with cosign, verify it before deploy, write the Secure SDLC policy one-pager, and answer the CTO's objection. |
| 7 | Debrief | Eight interview questions with graded answers and a written summary. |

## What you will learn

By completing the lab you will have practised, on a real repo:

- **Secrets management:** why static keys are a liability, how OIDC trust policies scope a token to one repo and branch, and how to detect and remove a leaked secret from git history.
- **Least privilege in practice:** writing an IAM policy from actions and resources, and explaining every statement to a reviewer.
- **Pipeline security:** how untrusted code runs in `pull_request_target` workflows, why interpolating PR titles into `run:` is injection, and how to pin actions to commit SHAs.
- **Security gates:** how to set severity thresholds that block real risk without blocking every release, and how to tell a false positive from an accepted risk with an owner and an expiry.
- **Infrastructure policy:** the difference between a scanner rule and a business rule, and how to enforce business rules on a Terraform plan before apply.
- **Adversarial thinking:** how to test a control by attacking it, and what counts as proof.
- **Supply chain trust:** what a signature proves and what it does not, and where verification belongs in the deploy path.
- **Governance:** how to turn technical controls into a policy with thresholds, owners, and an exception process that a CTO will sign.
- **Interview readiness:** explaining trade-offs, incidents, and scaling to 50 repositories, the kind of questions German DevSecOps hiring managers ask.

## Ground rules

- Work in your own branch. Do not force-push over the lab history unless a phase says to rewrite it.
- Never put a real credential in this repo. Every key in it is fake.
- Do not run destructive commands against real infrastructure. LocalStack only.

## Estimated time

About 12 to 16 hours across all phases, depending on how much you explore. Phase 1 and Phase 3 take the longest.
