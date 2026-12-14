# PayLite: Secure SDLC Lab (start here)

Read this file once. Then open the phase you are on.

| Phase | File | You are | Time | Status |
|---|---|---|---|---|
| 0 | [PHASE_0.md](PHASE_0.md) | Platform engineer | 1 hour | Start here |
| 1 | [PHASE_1.md](PHASE_1.md) | Security auditor | 3–4 hours | Unlocks after Phase 0 PASS |
| 2 | [PHASE_2.md](PHASE_2.md) | Identity and secrets engineer | 4–6 hours | Unlocks after Phase 1 PASS |

## The story

PayLite is a fintech startup. It is building an API that turns card numbers into tokens. Compliance says it cannot launch without a secure software delivery process.

You are its **first security engineer**. The company is small today. Over the next phases it grows: more code, more people, more cloud, more rules. Each phase adds one layer of that growth. The skills stack.

| Company stage | Phases | What changes |
|---|---|---|
| One repo, one engineer | 0–1 | You learn what exists and what is wrong |
| Identity and secrets | 2 | You remove long-lived keys and rebuild trust |
| Pipeline gates | 3 | You add checks that block bad code |
| Infrastructure policy | 4 | You guard the cloud config |
| Attackers arrive | 5 | You attack your own controls |
| Signed release | 6 | You prove what you ship is what you built |
| Interview | 7 | You explain it to a hiring manager |

## Your three hats

Every phase makes you wear one hat. Think like that role, not like a student.

- **Engineer:** you build things that work and are easy to keep working.
- **Auditor:** you find what is wrong, and you can prove it with evidence.
- **Architect:** you choose between options and can defend the trade-off.

## Rules of the lab

1. **Evidence beats opinion.** Every claim needs a command, a file, or an output. Paste the real output.
2. **Read before you run.** Know what a command does before you run it. Use `--help`.
3. **Write the decision down.** When you choose one option over another, write one short paragraph: what you chose, what you rejected, and why. These are your critical-thinking records.
4. **Hints come in tiers.** If stuck, ask for Hint 1 (the area to look in). Then Hint 2 (the concept or tool name). The full solution only comes from your mentor, after you have tried.
5. **No spoilers for yourself.** Do not search the repo history for "the answer." Finding it is the lab.
6. **Stop at the phase boundary.** Each phase ends with a mentor check. Do not start the next phase until the previous one is marked PASS.

## Folder map

```
paylite-lab/
├── guides/        ← you are here (phase guides)
├── portfolio/     ← your public log: one file per phase (you write it)
├── audit/         ← your private evidence (raw scanner output, never publish)
├── app/           ← seed tokenization API
├── terraform/     ← legacy infrastructure
├── .github/       ← legacy CI workflows
├── config/        ← leftover config
├── scripts/       ← verify-env.sh
└── tests/         ← app tests
```

## Your portfolio (build it as you go)

After each phase, write `portfolio/phase-N.md` using this template. Recruiters and hiring managers read these. Write them so a stranger can follow.

```markdown
# Phase N: <title>

**Problem:** one or two sentences, in business terms.
**What I built or found:** bullets, with the key evidence (short command or output).
**Decisions I made:** for each: what I chose, what I rejected, why.
**What broke and how I fixed it:** the one thing that surprised me.
**What I would do at 50 repos / 500 engineers:** one paragraph.
**What I still do not understand:** be honest. This is the most valuable line.
```

Keep raw scanner output and anything with real or fake secret values out of `portfolio/`. Put it in `audit/`, which git ignores.

## Tool glossary

| Tool | Phase | What it does, in one line |
|---|---|---|
| AWS CLI (`awscli`) | 0 | Talks to AWS, or to LocalStack with `--endpoint-url`. |
| LocalStack | 0 | A fake AWS running in Docker. Free for IAM, S3, STS. |
| GitHub CLI (`gh`) | 0 | Creates repos and reads GitHub settings from the terminal. |
| Terraform | 0, 2, 4 | Describes cloud resources as code. |
| Trivy | 1, 3 | Finds vulnerabilities and misconfigurations in files and images. |
| Checkov | 1, 4 | Checks Terraform and CI files against security policies. |
| Gitleaks | 1, 2, 3 | Finds secrets in files and in git history. |
| Semgrep | 1, 3 | Finds risky code patterns with rules you can read. |
| git-filter-repo | 2 | Rewrites git history to remove files or strings. |
| Conftest / OPA | 4 | Checks Terraform plans against rules you write. |
| cosign | 6 | Signs container images and verifies the signature. |

## What you should feel after each phase

Phase 0: "My workbench works, and I know what each tool is for."
Phase 1: "I found real problems, and I can prove them."
Phase 2: "The pipeline no longer holds a key that never expires, and I can explain why that matters."

If you do not feel that, stop and ask your mentor. Do not push on.
