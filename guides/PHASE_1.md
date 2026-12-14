# Phase 1: Assessment ("Find the rot")

**Hat:** Security auditor. Your job is to find what is wrong, prove it, and rank it the way a CTO needs to hear it.
**Time:** 3–4 hours.
**Unlocks after:** Phase 0 is marked PASS.
**Pass condition:** your findings register and threat model are accepted, you survive the mentor's scoring, and you write the risk statements.

---

## Briefing

> The CTO says: "The contractor told me the pipeline is production-ready. I do not believe him. Tell me what is wrong, how sure you are, and what I should worry about first. I do not want scanner output. I want a list I can defend in front of the board."

**Important:** do not change any file in the repo during this phase. You audit. You do not fix. Phase 2 is when you fix things.

---

## What you will learn

- How to map a delivery system before you scan it, so you know what to look for.
- What each scanner is good at, and what it is blind to.
- How to read a file as an attacker would, asking who can trigger it, what it trusts, and what it can reach.
- How to rate severity with reasons, not gut feeling.
- How to separate real findings from noise, and write down why.

---

## Downloads

Nothing new. You need the tools from Phase 0. Check them again:
```bash
cd ~/paylite-lab && bash scripts/verify-env.sh
```

---

## Step 1.1: Set up your evidence folder

**Goal:** a private place for raw evidence, which git will not publish.

**Do:**
```bash
cd ~/paylite-lab
mkdir -p audit/scans
grep -qxF 'audit/' .gitignore || echo 'audit/' >> .gitignore
git status --short
```

**Expected:** `.gitignore` now lists `audit/`, and `audit/` does not appear in `git status`.

**Why:** raw scanner output can contain secret values. Anything in `audit/` stays on your machine. Anything in `portfolio/` is public.

**If stuck**
- Hint 1: Think about what goes in a public portfolio and what does not.
- Hint 2: `.gitignore` is a plain text file. Each line is a pattern that git skips.

---

## Step 1.2: Map the system before you scan

**Goal:** know the actors, the assets, and the trust boundaries. Scanners are good at finding patterns. They are bad at telling you what matters. The map tells you what matters.

**Do:** create `audit/threat-model.md` and answer these four blocks.

**Block A: Actors.** List every person and system that can touch the pipeline. For each, write what they can do: write code, open a pull request from a fork, approve, merge, read secrets, deploy.

**Block B: Assets.** What would hurt PayLite if it were lost, leaked, or changed? Rank them. Ask: which one leads to card data?

**Block C: Data flow.** Draw the path from a developer's laptop to the cloud. Use a simple text diagram:
```
developer → GitHub (pull request) → workflow runner → AWS account → S3 bucket
```
Add every hop you find when you read the repo files. Do not skip the hops that look boring.

**Block D: Trust boundaries.** Mark each place in your diagram where trust changes hands. A trust boundary is where input crosses from someone more trusted to someone less trusted, or from code you wrote to code someone else wrote. For each boundary, ask: **what crosses this, and who could forge or tamper with it?**

**Use STRIDE as a checklist** for each boundary. STRIDE stands for Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege. You do not need to fill every cell. Write the ones that matter, and say why the others do not.

**Expected output:** a threat model file with four blocks and at least four trust boundaries. Write that number down; the mentor compares it later.

**If stuck**
- Hint 1: A trust boundary is wherever a less-trusted party can send input into a more-trusted process.
- Hint 2: For CI, ask who can make a workflow run and with which secrets. The answer changes with the trigger type.

---

## Step 1.3: Run the scanners

**Goal:** get machine evidence. Each scanner has a job. Know it before you run it.

| Scanner | Good at | Blind to |
|---|---|---|
| `trivy config` | Known misconfiguration patterns in Terraform and workflows | Your specific business context |
| `checkov` | Policy checks for Terraform, and GitHub Actions checks | Logic that needs human reasoning |
| `gitleaks dir` | Secrets in current files, matched by pattern | Secrets that do not match a known pattern |
| `gitleaks git` | Secrets in every commit, including deleted ones | Anything not stored in git |

**Do:**
```bash
cd ~/paylite-lab
trivy config . > audit/scans/trivy-config.txt 2>&1
checkov -d terraform --framework terraform --compact > audit/scans/checkov-terraform.txt 2>&1
checkov -d .github/workflows --framework github_actions --compact > audit/scans/checkov-workflows.txt 2>&1
gitleaks dir . -v > audit/scans/gitleaks-dir.txt 2>&1
gitleaks git . -v > audit/scans/gitleaks-history.txt 2>&1
ls -la audit/scans
```

**Expected:** five non-empty files. Some scanners exit with a non-zero code when they find something. That is normal. Look at the file, not the exit code.

**Count the hits** and write them in `audit/threat-model.md` under a "Scanner summary" heading:
```bash
for f in audit/scans/*.txt; do echo "$f: $(grep -ciE 'fail|error|secret|finding|critical|high' "$f") lines matching"; done
```

**If stuck**
- Hint 1: If a file is empty, check that the command ran from the repo root with `pwd`.
- Hint 2: `checkov --list` shows which checks it runs. `gitleaks git --help` shows the history option.

---

## Step 1.4: Read each file as an attacker

**Goal:** scanners find patterns. You find intent and context. Read the files yourself.

**Files to read, in this order:**
1. `.github/workflows/build.yml`
2. `.github/workflows/pr-review.yml`
3. `terraform/main.tf`
4. `app/Dockerfile` and `app/requirements.txt`
5. The commit history: `git log --stat`

**For every file, answer these seven questions in `audit/manual-review.md`:**

| # | Question | Why it matters |
|---|---|---|
| Q1 | What does this file do, in one sentence? | If you cannot say it, you do not understand it yet. |
| Q2 | Who can make it run? Does it run on code from outside the team? | This is the attacker's entry point. |
| Q3 | Which secrets or credentials can it reach? | This is the prize. |
| Q4 | What does it trust without checking? (other people's code, input from a pull request, a branch name) | Trust is where attacks land. |
| Q5 | How are external things referenced? (a version tag, a branch name, a commit SHA) | A tag can be moved. A branch changes every day. A SHA does not. |
| Q6 | What can the identity in this file do? List the actions. | Count what the key can do, not what you hope it does. |
| Q7 | If an attacker controlled one input, what is the worst thing that happens? | This is your severity input. |

**Rule:** write a row for each **problem**, not for each scanner hit and not for each clean line. If a file is clean, write "clean, because …" so the mentor can see you checked it.

**If stuck**
- Hint 1: For each workflow, find the line that says when it runs. Then find every line that uses a secret. Connect them.
- Hint 2: GitHub's own docs have a page on "security hardening for GitHub Actions". Read the part about untrusted input and about the trigger types.

---

## Step 1.5: Check the settings that are not in files

**Goal:** some controls live in GitHub's settings, not in git. Check them with the CLI.

**Do** (after Phase 0 Step 0.5, when the repo is on GitHub):
```bash
cd ~/paylite-lab
gh api repos/$(gh repo view --json nameWithOwner -q .nameWithOwner)/branches/main/protection > audit/branch-protection.json 2>&1
cat audit/branch-protection.json
```

**Expected:** either a JSON description of protection rules, or an error saying the branch is not protected. Save the output either way. An error is also evidence.

**Think about it:** if this setting is missing, can any file in the repo show you? What does that tell you about where a scanner can and cannot look?

**If stuck**
- Hint 1: `gh api` calls GitHub's REST API. The URL pattern is `repos/OWNER/REPO/...`.
- Hint 2: Look up "GitHub REST API branch protection" in the docs.

---

## Step 1.6: Rate the severity, with reasons

**Goal:** a severity without a reason is an opinion. Give every finding a severity and a one-line reason.

**Use this rubric.** You decide where each finding falls.

| Severity | Meaning in PayLite terms |
|---|---|
| **Critical** | An outsider, or a low-privilege person, can reach production cloud access, card data, or ship code without review. Exploitable with no special conditions. |
| **High** | Exposes a credential or lets someone gain more privilege. Needs one precondition. |
| **Medium** | Weakens defense in depth. Needs several steps, or an insider. |
| **Low** | Hygiene. No direct path to harm. |

**For each finding, write:**
- Likelihood: how easy is it to exploit? (low, medium, high)
- Impact: what happens if it is exploited? (low, medium, high)
- Severity: the rubric level, with one sentence of reasoning.

**Critique your own ranking.** Pick your two highest-ranked findings. Write one paragraph arguing that each one is **less** severe than you said. If you cannot argue it, your reasoning is probably sound. If you can, you have found a weakness in your own thinking.

**If stuck**
- Hint 1: Ask: "Who is the attacker? Do they need an account?"
- Hint 2: "Critical" means the attacker can get money, customer data, or a way to ship their own code, without help from you.

---

## Step 1.7: Build the findings register

**Goal:** one table the CTO could read. Create `audit/findings.md`.

**Table columns:**

| ID | Title | Location (file:line) | Evidence (command or quote) | Trust boundary | Likelihood | Impact | Severity | Found by (scanner or manual) |
|---|---|---|---|---|---|---|---|---|

**Also create `audit/noise.md`.** For every scanner hit you do not count as a finding, write one line: the hit, and why it does not matter here. "Not applicable" needs a reason.

**Rule:** a finding with no evidence is not a finding. A finding with no location is not a finding.

---

## Step 1.8: Compare the two lists

**Goal:** learn where tools and humans disagree.

**Do:** make two short lists:
- Found by a scanner but not by you. For each: did you reject it correctly, or did you miss it?
- Found by you but not by any scanner. For each: write the scanner blind spot that explains it.

This comparison is one of the most useful habits you can build. Put it in `audit/threat-model.md`.

---

## Step 1.9: Self-check before you paste

Tick every box. If you cannot tick one, go back.

- [ ] `audit/` is ignored by git (`git status` does not show it)
- [ ] I can draw my data flow from memory
- [ ] I listed at least four trust boundaries and wrote how many I found
- [ ] Each finding has a location, evidence, and a severity with a reason
- [ ] Each noise item has a reason
- [ ] I argued against my own top two severities
- [ ] I did not change any repo file

---

## Evidence to paste back to your mentor

1. `audit/findings.md`
2. `audit/noise.md`
3. `audit/threat-model.md`
4. The output of `ls -la audit/scans`
5. The output of `cat audit/branch-protection.json`

**What the mentor does next:**
1. Checks your findings against the answer key, without showing you the key.
2. Gives you a score: how many you found, how many you missed, and how many of your findings were real but not on the key (these count for you).
3. For each miss, names the tool or technique that would have caught it.
4. Then you write the **CTO risk statements**: one paragraph per critical finding, in the order you would present them. The mentor critiques your order.

---

## Checkpoint questions (answer in writing)

1. Which of your findings could a scanner never find by reading files, and how would you detect it? Name the evidence you would collect.
2. A scanner reports a secret in the current files. List, in order, what you do in the next ten minutes. Think about the secret's validity, the history, and who must know.
3. You have ten findings. Name the one you would fix first, and explain why that choice is not the same as "highest severity."

---

## Common errors

| What you see | Likely cause | What to do |
|---|---|---|
| `checkov: no such file or directory` | Running from the wrong folder | `cd ~/paylite-lab` and retry |
| Scanner output is huge | Normal for IaC scanners | Keep raw files in `audit/scans/`. Summarise only the findings you keep. |
| `gh api` returns 401 or 403 | Not logged in, or the repo is private | `gh auth status` and check the repo visibility from Phase 0 |
| You want to fix something | You are in Phase 1 | Write it in `findings.md` as "fix in Phase 2". That is the discipline. |

---

## Estimated time

- Map and threat model: 45 minutes
- Scanners: 15 minutes
- Manual review: 90–120 minutes (the longest part, and the most valuable)
- Register, noise, and self-check: 45 minutes

**Badge unlocked:** `Auditor's Eye`
