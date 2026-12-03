#!/usr/bin/env bash
# Read-only environment check for the PayLite lab. Installs nothing, changes nothing.
cd "$(dirname "$0")/.." || exit 1
pass=0
fail=0

check() {
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "PASS  $name"; pass=$((pass + 1))
  else
    echo "FAIL  $name"; fail=$((fail + 1))
  fi
}

check "git installed"            command -v git
check "python3 >= 3.10"          python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'
check "docker daemon reachable"  docker info
check "terraform installed"      command -v terraform
check "aws CLI runs"             aws --version
check "gh installed"             command -v gh
check "trivy installed"          command -v trivy
check "semgrep installed"        command -v semgrep
check "gitleaks installed"       command -v gitleaks
check "checkov installed"        command -v checkov
check "conftest installed"       command -v conftest
check "cosign installed"         command -v cosign
check "jq installed"             command -v jq
check "LocalStack reachable"     curl -fsS http://localhost:4566/_localstack/health
check "repo tree present"        test -f app/app.py -a -f terraform/main.tf -a -f .github/workflows/build.yml

echo "----"
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
