# Phase 0: Bootstrap ("Day 0 at PayLite")

**Hat:** Platform engineer. Your job is to make the workbench safe and working.
**Time:** 45–60 minutes, not counting downloads.
**Pass condition:** all six evidence items below are pasted to the mentor, and the mentor marks PASS.

---

## Briefing

> The CTO walks over. "Compliance says we cannot launch without a secure delivery pipeline. You are our first security engineer. Day 0: make sure your tools work, your cloud sandbox runs, and the repo is on GitHub. Nothing else today."

You will not fix anything in this phase. You will set up the workbench you use for the rest of the lab.

---

## What you need to download or install

Most tools are already on your machine. Check them with `verify-env.sh` in Step 0.6. These are the ones you must add.

| # | Item | Why you need it | How you get it | Size and time |
|---|---|---|---|---|
| 1 | AWS CLI v2 (apt package `awscli`) | Talks to AWS, or to LocalStack | Step 0.1 | Small, 1–2 minutes |
| 2 | LocalStack image (`localstack/localstack`) | A fake AWS in Docker: IAM, S3, STS | Step 0.2 | Large, about 1 GB, 5–15 minutes |
| 3 | Python 3.11 container (`python:3.11-slim`) | Runs the app tests the same way CI does | Automatic when you use `docker run` | Already on your disk |
| 4 | Terraform AWS provider | Lets Terraform talk to AWS | Already downloaded by `terraform init`. Cached in `terraform/.terraform`, which git ignores. | Done |
| 5 | GitHub login (`gh auth login`) | Pushes the repo to GitHub | Step 0.4 | 1 minute, needs a browser |

**Already installed (check with `verify-env.sh`):** git, docker, terraform, trivy, semgrep, gitleaks, checkov, conftest, cosign, jq, gh, go.

**Accounts you need:** a GitHub account (free). You do **not** need an AWS account. LocalStack may ask for a free account token. See Step 0.2.

---

## Step 0.1: Fix the AWS CLI

**Goal:** `aws --version` prints a version from the apt package, not the broken binary.

**Why it is broken:** `/usr/local/bin/aws` is an old PyInstaller build that cannot find its Python library. Your shell finds it first because `/usr/local/bin` comes before `/usr/bin` in `PATH`. So installing a new `aws` elsewhere does nothing until the broken file is gone.

**Do:**
```bash
which -a aws                      # shows every aws on your PATH, in order
sudo rm -f /usr/local/bin/aws     # removes only the broken binary
sudo apt-get update
sudo apt-get install -y awscli
hash -r                           # tells bash to forget the old location
aws --version
```

**Expected:** a line starting with `aws-cli/2.`

**If stuck**
- Hint 1: Look at the output of `which -a aws`. Which file runs first?
- Hint 2: PATH order decides which program runs. A file earlier in PATH wins, even when a newer one is installed.

---

## Step 0.2: Start LocalStack

**Goal:** LocalStack answers on `localhost:4566`.

**Do:**
```bash
docker start localstack 2>/dev/null || docker run -d --name localstack -p 4566:4566 localstack/localstack
sleep 20
curl -fsS http://localhost:4566/_localstack/health
```

**Expected:** JSON that lists services such as `s3`, `iam`, and `sts`, with states like `available` or `running`.

**If `docker run` asks for an auth token:**
1. Create a free account at localstack.cloud and copy your auth token.
2. Run:
```bash
docker rm -f localstack 2>/dev/null
docker run -d --name localstack -p 4566:4566 -e LOCALSTACK_AUTH_TOKEN=<paste-your-token> localstack/localstack
```

**If stuck**
- Hint 1: Run `docker logs localstack | tail -30`. The last lines usually say what failed.
- Hint 2: Port 4566 must be free, and the container must show `Up` in `docker ps`.

---

## Step 0.3: Talk to LocalStack with the real AWS CLI

**Goal:** understand the one idea that makes LocalStack work: **the CLI is the same, only the URL changes.**

**Do:**
```bash
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=eu-central-1

aws --endpoint-url http://localhost:4566 sts get-caller-identity
aws --endpoint-url http://localhost:4566 s3 ls
```

**Expected:**
- `get-caller-identity` returns an `Account` of `000000000000`.
- `s3 ls` returns nothing and no error.

**Why:** `--endpoint-url` sends the request to your laptop instead of real AWS. The credentials `test` / `test` are dummy values. LocalStack does not check them. Real AWS would reject them. Remember that difference. It matters when we talk about secrets in Phase 2.

**If stuck**
- Hint 1: Did you run `export` in the same terminal where you run `aws`?
- Hint 2: If you see "Could not connect to the endpoint URL", LocalStack is not running. Go back to Step 0.2.

---

## Step 0.4: Log in to GitHub

**Goal:** `gh` knows who you are.

**Do:**
```bash
! gh auth login
```
Choose: GitHub.com → HTTPS → Login with a web browser.

Then check:
```bash
gh auth status
```

**Expected:** `Logged in to github.com as <your-username>`.

> Tip: the `!` prefix runs the command in your own terminal, so the interactive login works.

---

## Step 0.5: Publish the repo to GitHub

**Decision first (write it in your portfolio):** the repo must be **public**.

Why public: GitHub Free does not enforce branch protection on private repos. Phase 3 needs branch protection, so a private repo would need a paid plan. The repo only contains fake credentials.

**Do:**
```bash
cd ~/paylite-lab
gh repo create paylite-lab --public --source . --push
gh repo view --json url,visibility
```

**Expected:** a repo URL and `"visibility":"PUBLIC"`.

**If stuck**
- Hint 1: "name already exists" means you already created it. Use `gh repo view` to check.
- Hint 2: If GitHub blocks the push, paste the full message. A blocked push can be a real control working. Do not bypass it without asking.

---

## Step 0.6: Run the environment check and the tests

**Do:**
```bash
cd ~/paylite-lab
bash scripts/verify-env.sh
docker run --rm -v "$PWD":/work -w /work python:3.11-slim \
  sh -c "pip install -q -r app/requirements.txt pytest && pytest -q tests"
```

**Expected:**
- `verify-env.sh` → `15 passed, 0 failed`
- Tests → `2 passed`

**Why the tests run in a container:** the app pins old libraries (Werkzeug 2.0.1, Flask 2.0.1). They break on Python 3.12 and later. Your machine has Python 3.14. CI uses 3.11. The container matches CI. This is a real-world lesson: legacy pins are a risk, and you have to know which Python they expect.

---

## Step 0.7: Start your portfolio

**Do:** create `portfolio/phase-0.md` with the template from `guides/README.md`. Fill in:
- The decision you made about public vs private repo, and why.
- One thing that surprised you during setup.
- One thing you still do not understand.

Do not commit it yet. The mentor will tell you when.

---

## Evidence to paste back to your mentor

1. The output of `aws --version`
2. The output of `curl -fsS http://localhost:4566/_localstack/health`
3. The output of `aws --endpoint-url http://localhost:4566 sts get-caller-identity`
4. The output of `gh repo view --json url,visibility`
5. The output of `bash scripts/verify-env.sh`
6. The output of the test command (`2 passed`)

---

## Checkpoint questions (answer in writing, 2–3 sentences each)

1. The tests fail on your Python 3.14 but pass on Python 3.11 in a container. What does that tell you about how legacy dependencies should be handled in a real company?
2. LocalStack accepted the dummy `test` / `test` credentials. Name one thing that real AWS would reject, and explain why accepting a fake credential here is fine but hard-coding a real one anywhere is not.

---

## Common errors

| What you see | Likely cause | What to do |
|---|---|---|
| `error while loading shared libraries: libpython3.14.so` | The broken `/usr/local/bin/aws` is still first in PATH | Repeat Step 0.1, then `hash -r` |
| `Cannot connect to the Docker daemon` | Docker Desktop WSL integration is off | Turn on WSL integration for this distro in Docker Desktop |
| `port is already allocated` on 4566 | Something else uses the port | `docker ps` and stop the other container, or `ss -ltnp \| grep 4566` |
| `AttributeError: module 'ast' has no attribute 'Str'` | You ran pytest on Python 3.12 or later | Use the container command from Step 0.6 |
| `curl: (7) Failed to connect` | LocalStack is still starting | Wait 30 seconds, then retry. Check `docker logs localstack` |
| `Permission denied` on `scripts/verify-env.sh` | Script is not executable | `chmod +x scripts/verify-env.sh` |

---

## Estimated time

- Downloads: 15–25 minutes (LocalStack image is most of it)
- Steps: 30–40 minutes
- Total: about 1 hour

**Badge unlocked:** `Workbench Ready`
