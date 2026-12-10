#!/usr/bin/env bash
# Publish the prepared history and open its review PR. Requires gh auth login.
set -euo pipefail
cd "$(dirname "$0")/.."
gh auth status
owner="$(gh api user --jq .login)"
repo="macbook-air-walker"
branch="feat/learn-to-walk"
if ! gh repo view "$owner/$repo" >/dev/null 2>&1; then
  gh repo create "$owner/$repo" --public --description 'No legs. Just hinge. A MacBook learns to scoot with MuJoCo + PPO.'
fi
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "https://github.com/$owner/$repo.git"
fi
gh auth setup-git
git push -u origin main
git push -u origin "$branch"
if ! gh pr view "$branch" --repo "$owner/$repo" >/dev/null 2>&1; then
  gh pr create --repo "$owner/$repo" --base main --head "$branch" \
    --title 'Teach a hinge-powered MacBook to scoot: PPO, physics checks, and rendered evidence' \
    --body-file docs/PULL_REQUEST.md
fi
gh pr view "$branch" --repo "$owner/$repo" --json url,state
