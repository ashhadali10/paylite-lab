# Phase 2: Identity and secrets ("Kill the key that never expires")

**Hat:** Identity and secrets engineer. This is the first phase where you **change** things.
**Time:** 4–6 hours.
**Unlocks after:** Phase 1 is marked PASS.
**Pass condition:** the mentor checks your ADR, your trust and permissions policies, the secret scans before and after, and your history rewrite. All must be consistent.

---

## Briefing

> The CTO: "Our pipeline holds a key that never expires. If someone copies it, they are us, forever. I want it gone. I also want to know it is gone, and I want the history cleaned. Show me the design before you touch anything."

---

## What you will learn

- Why short-lived, federated credentials beat static keys, and what exactly the trust is built on.
- How to write a trust policy that binds a credential to one repo and one branch.
- How to write least-privilege policies, and justify every statement.
- How to remove a secret from git history, and why that alone is never enough.
- How to decide what is in scope for this phase and what is deferred, and to write that down.

---

## Downloads

| Item | Why | How |
|---|---|---|
| `git-filter-repo` | Rewrites git history safely | `sudo apt-get install -y git-filter-repo` (Step 2.5) |

Everything else you already have. LocalStack must be running (Phase 0, Step 0.2).

---

## Target design (read this before you start)

Right now, the pipeline has a long-lived key stored in its files. Your target looks like this:

```
GitHub Actions run
   │  1. GitHub issues a short-lived OIDC token that says:
   │     "this job is from repo X, branch Y, workflow Z"
   ▼
AWS STS (AssumeRoleWithWebIdentity)
   │  2. AWS checks the token's signature and claims against a trust policy
   ▼
IAM role (temporary credentials, about 1 hour)
   │  3. Permissions policy limits what the role can do
   ▼
S3 bucket (only the prefix the pipeline needs)
```

**Where the security comes from:** the trust policy. If the trust policy matches every repo, every branch, or every fork, you have built a different hole. Your job is to decide the narrowest conditions that still work.

**What LocalStack cannot prove:** LocalStack does not verify GitHub's token signature. So you cannot fully test the OIDC exchange locally. You will prove the design with the policy files and the commands below, and you will write down this limit in your ADR. Knowing where your lab ends is part of the job.

---

## Step 2.0: Make a safe place to work

**Goal:** you can undo anything you do in this phase.

**Do:**
```bash
cd ~/paylite-lab
git status --short                         # must be clean
git switch -c phase-2-identity
STAMP=$(date +%F-%H%M)
git bundle create ~/paylite-backup-$STAMP.bundle --all
git bundle verify ~/paylite-backup-$STAMP.bundle
```

**Expected:** `git bundle verify` ends with `... is okay`.

**Why:** the bundle is a full copy of the repo and its history. Step 2.5 rewrites history. Without a bundle, a mistake is permanent.

---

## Step 2.1: Write the decision record first (ADR)

**Goal:** make the design decision on paper before you change code. Engineers who skip this step ship designs they cannot defend.

**Do:** create `docs/adr/0001-oidc-for-ci.md` with these sections:

1. **Context:** what the pipeline does, what it holds, what the risk is. Two or three sentences.
2. **Options considered:** list at least four. Include at least:
   - keep static keys and rotate them on a schedule
   - OIDC federation (GitHub → AWS role)
   - a self-hosted runner with an instance role
   - no cloud access from CI at all (deploy by a human)
3. **Decision:** which one you chose and why. Use "because" at least twice.
4. **Trust conditions:** list the exact claims you will require in the trust policy, and why each one matters. Explain what happens if you leave one out.
5. **Blast radius:** if the role is stolen, what can the attacker do, and for how long?
6. **Limits:** what this design does not protect against, and what LocalStack cannot test.

**If stuck**
- Hint 1: Compare the options on two axes: how long the credential lives, and where it lives.
- Hint 2: Read the AWS docs page on OpenID Connect and the GitHub docs page on "security hardening with OpenID Connect". Find the claims the token contains. Look at `sub`, `aud`, and `repository` in particular.

**Expected:** an ADR file that another engineer could follow without asking you questions.

---

## Step 2.2: Record the baseline secret scan

**Goal:** a "before" picture you can compare against.

**Do:**
```bash
cd ~/paylite-lab
gitleaks dir . --report-format json --report-path audit/scans/phase2-before-dir.json --exit-code 0
gitleaks git . --report-format json --report-path audit/scans/phase2-before-history.json --exit-code 0
jq 'length' audit/scans/phase2-before-dir.json audit/scans/phase2-before-history.json
```

**Expected:** a number for each file. JSON output is the reliable way to count. Compare the numbers with the secrets you recorded in Phase 1. If the count is different, find out why before you go on. A scanner that misses something you found by hand is a finding about your scanner.

---

## Step 2.3: Create the OIDC provider and the role in LocalStack

**Goal:** the cloud side of your design exists.

**Set up the CLI for LocalStack** (you did this in Phase 0, but each new terminal needs it):
```bash
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=eu-central-1
export AWS_ENDPOINT=http://localhost:4566
awsl() { aws --endpoint-url "$AWS_ENDPOINT" "$@"; }
```

(`awsl` is a shell function, so it works in scripts too. An `alias` does not.)

**Do:**

1. Look up the GitHub OIDC issuer URL in GitHub's docs. Then create the provider:
   ```bash
   awsl iam create-open-id-connect-provider \
     --url <github-issuer-url> \
     --client-id-list sts.amazonaws.com
   ```
   If LocalStack asks for a thumbprint, look up what AWS requires for GitHub and add it. Write down what you found.

2. Write `iam/ci-trust-policy.json`. It must:
   - allow `sts:AssumeRoleWithWebIdentity`
   - trust only the OIDC provider you just created
   - restrict the token's audience, **and** restrict the subject to this repo and this branch

   **Important:** do not use a wildcard on the repo or the branch. Use the exact claim names from the GitHub docs.

3. Create the role:
   ```bash
   awsl iam create-role \
     --role-name paylite-ci \
     --assume-role-policy-document file://iam/ci-trust-policy.json
   awsl iam get-role --role-name paylite-ci
   ```

**Expected:** `get-role` returns your trust policy exactly as written.

**If stuck**
- Hint 1: The trust policy's `Condition` block is where the restriction lives. Look for the condition keys on the OIDC provider, using the provider's own host name.
- Hint 2: The keys are `<provider-host>:aud` and `<provider-host>:sub`. The `sub` value for GitHub includes the repo and the ref. Find the exact format in the GitHub docs.

**Limit to note:** you cannot test a real GitHub token here. The mentor will read your trust policy and check it against the claims.

---

## Step 2.4: Write the least-privilege permissions policy

**Goal:** the role can do exactly what the pipeline needs, and nothing else. Every statement must have a reason.

**Procedure:**
1. List every action the pipeline performs. Read the workflow files. Do not guess. For each step, write what it does on AWS.
2. For each action, decide the narrowest resource it needs: the exact bucket, the exact prefix, the exact key.
3. Decide whether a condition is needed. For example, a path or a tag.
4. Write `iam/ci-permissions-policy.json`.
5. Write `iam/PERMISSIONS.md` with a table: one row per statement.

| Statement | Actions | Resource | Why this is needed | What breaks if removed |
|---|---|---|---|---|

**Rules:**
- No `*` in `Action` or `Resource` unless you write why, and the mentor agrees.
- Every row has a real reason, tied to a workflow step.
- Put a `Sid` on every statement so reviewers can refer to it.

**If stuck**
- Hint 1: Find the exact bucket name and prefix the pipeline writes to. Check the workflow and the Terraform.
- Hint 2: Test your actions list with `aws iam simulate-principal-policy` against LocalStack, or with IAM Policy Simulator docs if LocalStack does not support it. Write what you found.

---

## Step 2.5: Remove the static key, and clean the history

This step has three parts. Do them in order.

### Part A: Make the "before" state real

**Goal:** the key exists in LocalStack, so you can prove you removed it.

**Do:**
```bash
cd ~/paylite-lab/terraform
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test
terraform apply -auto-approve
awsl iam list-access-keys --user-name paylite-ci
```

**Expected:** one access key for `paylite-ci`. Write down its `AccessKeyId`. You will revoke it in Part B.

### Part B: Replace it in Terraform, and revoke it

**Do:**
1. In `terraform/main.tf`, remove the access key resource and the outputs that expose its secret. Add the role and the permissions policy from Step 2.3 and 2.4 as Terraform resources.
2. Plan first, and read the plan:
   ```bash
   terraform plan
   ```
3. Remove the key from Terraform state, then destroy it in LocalStack:
   ```bash
   terraform state rm aws_iam_access_key.ci
   awsl iam delete-access-key --user-name paylite-ci --access-key-id <AccessKeyId-from-Part-A>
   ```
4. Prove it is gone:
   ```bash
   awsl iam list-access-keys --user-name paylite-ci
   ```

**Expected:** an empty list.

**Check your work with a negative test:**
```bash
AWS_ACCESS_KEY_ID=<old-key-id> AWS_SECRET_ACCESS_KEY=<old-secret> awsl sts get-caller-identity
```
Expected: an error. If LocalStack still accepts it, write that down as a limit of the tool. Do not hide it.

**Why `terraform state rm`:** Terraform state holds the secret too. Removing the resource from config without updating state leaves the secret in state. That is a common mistake.

### Part C: Move the workflows to OIDC

**Goal:** no static AWS key appears in any workflow file.

**Do:**
1. In `.github/workflows/build.yml`, remove the `env` block with the AWS keys. Add `permissions: id-token: write` for the job that deploys. Use the role ARN from a repo variable, not a secret, because the ARN is not secret.
2. In `.github/workflows/pr-review.yml`, remove the AWS keys. This workflow does not need AWS at all. If you see any other risk in this file that is outside Phase 2 scope, record it in your register as "Deferred to Phase 3" with the reason. Do not fix it now.
3. Re-run `gitleaks dir` after you finish. Save the output.

**If stuck**
- Hint 1: Look at the action `aws-actions/configure-aws-credentials` in its docs. It has a parameter for the role to assume.
- Hint 2: `permissions:` at job level controls what the token can do. `id-token: write` is the permission that lets the job request an OIDC token.

### Part D: Rewrite history

**Goal:** the secret is gone from every commit.

**Do:**
```bash
sudo apt-get install -y git-filter-repo
cd ~/paylite-lab
git log --all --oneline -- config/legacy-deploy.env       # shows where the file lives
git filter-repo --path config/legacy-deploy.env --invert-paths --force
git log --all --oneline -- config/legacy-deploy.env        # must now be empty
```

**Why `--force`:** `git filter-repo` refuses to run on a repo that is not a fresh clone. You made a backup in Step 2.0, so the force is a deliberate choice. Write that in your portfolio.

**Expected:** the last `git log` prints nothing.

**Important:** rewriting history does not make the old key safe. Anyone who cloned or forked the repo still has the old commits. The key is already compromised. That is why you revoked it in Part B. Write this down in your ADR.

**Do not push the rewritten history to `main`.** Ask the mentor first.

---

## Step 2.6: Add a secret scanning rule set

**Goal:** the scanner knows what counts as a secret here, and documents every exception.

**Do:** create `.gitleaks.toml`:
```toml
title = "PayLite gitleaks policy"

[extend]
useDefault = true

# Every allowlist entry needs a reason and an owner.
# Do not allowlist a real credential. Rotate it instead.
```

Then run it:
```bash
gitleaks dir . --config .gitleaks.toml --report-format json --report-path audit/scans/phase2-after-dir.json --exit-code 0
gitleaks git . --config .gitleaks.toml --report-format json --report-path audit/scans/phase2-after-history.json --exit-code 0
jq 'length' audit/scans/phase2-after-dir.json audit/scans/phase2-after-history.json
```

**Expected:** `0` for the history scan. If the directory scan still finds something, decide for each hit: a real secret to remove, or a documented false positive to allowlist with a reason. Write the decision in `audit/noise.md`.

---

## Step 2.7: Update the register

**Goal:** every finding from Phase 1 has an honest status.

**Do:** in `audit/findings.md`, add a column called "Status" with one of:
- **Fixed in Phase 2**, with the evidence file
- **Deferred to Phase N**, with the reason
- **Accepted risk**, with an owner and an expiry date

Do not mark anything "Fixed" without evidence.

---

## Step 2.8: Write your portfolio entry

Create `portfolio/phase-2.md`. Use the template from `guides/README.md`. Be specific about:
- The trust conditions you chose and what you rejected.
- The one thing in the rewrite that surprised you.
- The limit of LocalStack that you could not get around.

---

## Stretch challenges (optional, for the ones who want more)

- **S1: Split the role.** Pull requests should get a read-only role. Pushes to `main` should get the write role. Design it, justify it, and test the trust policy for each.
- **S2: Scale it.** You now have one repo. Write one page on how you would give 50 repos their own role without copying trust policies by hand.
- **S3: Guard the guard.** Write a script that fails if any file contains a string that looks like an AWS access key. Use it in a pre-commit hook.

---

## Evidence to paste back to your mentor

1. `docs/adr/0001-oidc-for-ci.md`
2. `iam/ci-trust-policy.json` and the output of `awsl iam get-role --role-name paylite-ci`
3. `iam/ci-permissions-policy.json` and `iam/PERMISSIONS.md`
4. The before and after files in `audit/scans/` (`phase2-before-*` and `phase2-after-*`)
5. The output of `awsl iam list-access-keys --user-name paylite-ci` after revocation
6. The output of `git log --all --oneline -- config/legacy-deploy.env` after the rewrite
7. `audit/findings.md` with the Status column filled in

---

## Checkpoint questions (answer in writing)

1. Name two concrete reasons why OIDC is safer than a static key. "It is more secure" does not count.
2. Your trust policy matches `repo:paylite/paylite-lab:*`. What is the blast radius of that choice? Which events can now get the role?
3. After a history rewrite, why must the key still be rotated? Name two places the old commits can still exist.
4. A teammate says: "We'll just rotate the key every 30 days, that's enough." Write a reply in three sentences that a manager would accept.

---

## Common errors

| What you see | Likely cause | What to do |
|---|---|---|
| `EntityAlreadyExists` on create-role | You ran Step 2.3 twice | Use `get-role` to check, then update the trust policy with `update-assume-role-policy` |
| `terraform apply` fails on the key output | You removed the resource but not the output | Remove the output too |
| `filter-repo: refusing to run` | Not a fresh clone | Use `--force`, as Part D explains. Confirm your bundle exists first. |
| `gitleaks git` finds the key after the rewrite | A branch or tag still points to old commits | `git for-each-ref` and delete any old refs you own. Note that clones elsewhere still have the history. |
| `aws-actions` step fails in CI | The role ARN variable is missing | Set the repository variable in GitHub settings. This needs the repo on GitHub. |

---

## Estimated time

- ADR and design: 60–90 minutes
- Cloud side (provider, trust, role): 60 minutes
- Permissions policy: 60–90 minutes
- Secret removal and history rewrite: 60 minutes
- Register and portfolio: 30 minutes

**Badge unlocked:** `Keyless`
