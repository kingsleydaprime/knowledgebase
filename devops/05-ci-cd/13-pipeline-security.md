---
id: a606c35b-9b15-4b85-9d8c-8d62deb3980c
---

# Securing the Pipeline

**Pipeline security is protecting your CI/CD system itself.**

## What pipeline security is
<!-- bite: 876fe17d-b76c-4187-8022-7d56775d361c -->

Who could break in through your CI? The pipeline holds the keys to your live app and runs code written by other people, so a weak pipeline is an easy way in for an attacker.

## Secret Management Best Practices
<!-- bite: 11e95843-705f-4cee-aa71-bffa778dfa18 -->

```yaml
# ✅ Good: use secrets context
- run: ./deploy.sh
  env:
    API_KEY: ${{ secrets.API_KEY }}

# ❌ Bad: hardcoded secret in workflow
- run: API_KEY=mysecret ./deploy.sh

# ❌ Bad: printing secrets (GitHub masks common secrets but not all)
- run: echo "Key is ${{ secrets.API_KEY }}"

# ✅ Mask custom values in logs
- name: Set dynamic secret
  run: |
    TOKEN=$(generate_token.sh)
    echo "::add-mask::$TOKEN"     # mask this value in all future log output
    echo "token=$TOKEN" >> $GITHUB_OUTPUT
```

## Principle of Least Privilege
<!-- bite: 7f483dff-f494-40a5-85ce-7043783341c4 -->

```yaml
# Declare minimal permissions at workflow level
permissions:
  contents: read

# Override with more permissions only where needed
jobs:
  build:
    permissions:
      packages: write      # only this job writes packages
```

## Dependency Scanning
<!-- bite: 324d5af1-147d-453f-a18c-ec6d3fc062ea -->

```yaml
# Dependabot — automatically open PRs for vulnerable dependencies
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: npm
    directory: /
    schedule:
      interval: weekly
    open-pull-requests-limit: 10
    groups:
      devDependencies:
        dependency-type: devDependencies

  - package-ecosystem: docker
    directory: /
    schedule:
      interval: weekly

  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly

# npm audit in CI
- name: Check for vulnerabilities
  run: npm audit --audit-level=high
  # Fails if any HIGH or CRITICAL vulnerabilities found
```

## OIDC for Cloud Authentication
<!-- bite: e575bedb-5b34-45b4-8dc8-5a00c943496a -->

Instead of storing long-lived cloud credentials as secrets, use OpenID Connect to get short-lived tokens:

```yaml
# No AWS keys stored in GitHub — uses OIDC token instead
permissions:
  id-token: write     # required for OIDC
  contents: read

jobs:
  deploy:
    steps:
      - name: Configure AWS credentials via OIDC
        uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::123456789:role/github-actions-role
          aws-region: us-east-1
          # No access key or secret key — GitHub gets a temporary token from AWS

      - run: aws s3 ls    # authenticated automatically
```

## Preventing Supply Chain Attacks
<!-- bite: c71305c9-2875-416a-b1dd-0faab0b3c5f2 -->

```yaml
# ✅ Pin actions to a specific commit SHA (most secure)
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1

# ✅ Pin to a version tag (less secure but practical)
- uses: actions/checkout@v7

# ❌ Avoid mutable refs
- uses: actions/checkout@main     # main could be changed by anyone

# ✅ Use dependabot to keep action versions updated
# .github/dependabot.yml includes github-actions ecosystem
```

## Hardening Workflows
<!-- bite: 4ee4db59-6f03-4c5b-8b5c-5f01d31178b5 -->

```yaml
# Restrict what third-party actions can access
permissions:
  contents: read          # most restrictive by default

# Prevent script injection via PR titles/body
- name: Safe use of PR title
  run: echo "PR title:" $TITLE      # ❌ vulnerable to injection if TITLE contains backticks
  env:
    TITLE: ${{ github.event.pull_request.title }}

- name: Safe use of PR title
  run: echo "PR title: $TITLE"      # ✅ passed as env var, not shell-interpolated
  env:
    TITLE: ${{ github.event.pull_request.title }}
```

---

## Related
<!-- bite: ab6f0d90-227c-4269-af7b-977953f2a356 -->
- [[devops/06-secret-management/index|Secret Management]] — where secrets should live
- [[cybersecurity/index|Cybersecurity]] — supply-chain attacks in their wider context
- [[devops/05-ci-cd/05-contexts-secrets-and-environments|Contexts and Secrets]] — the mechanics being hardened here
- [[devops/05-ci-cd/index|CI/CD module map]]

## About this lesson
<!-- bite: 07480c5b-2472-4a36-82e3-f2a1aaa86a8e -->

**Level:** Intermediate → Advanced. **Covers:** Your CI system holds production credentials and runs arbitrary third-party code. Secret handling, least privilege, dependency scanning, OIDC instead of long-lived keys, and supply-chain hardening.
