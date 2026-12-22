---
id: f1311fa3-df8a-42c1-9a5f-1482307e0672
---

# CD, Deployment Strategies and Releases

**Deployment is putting a new version of an app live so real users get it.**

## What deployment is
<!-- bite: c0b1e661-5d07-4245-9ff0-1880b529df85 -->

How does a new version reach real users? CD is doing that automatically once the code has passed its checks.

A deploy pipeline needs setting up, a way to roll back a bad release, and a way to cut a release; the ways to switch users over to the new version safely each come after it.

## CD Pipeline — Deployment
<!-- bite: 833d0941-8bfe-42d8-a06a-161d5cd521d6 -->

### CD Pipeline Structure

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      environment:
        type: choice
        options: [staging, production]
        default: staging

jobs:
  deploy-staging:
    name: Deploy to Staging
    runs-on: ubuntu-latest
    environment:
      name: staging
      url: https://staging.yourdomain.com
    steps:
      - uses: actions/checkout@v7
      - name: Deploy
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.STAGING_HOST }}
          username: ${{ secrets.STAGING_USER }}
          key: ${{ secrets.STAGING_SSH_KEY }}
          script: |
            cd ~/app
            docker compose pull
            docker compose up -d --remove-orphans
            docker image prune -f

  smoke-test:
    name: Smoke Test
    runs-on: ubuntu-latest
    needs: deploy-staging
    steps:
      - name: Wait for service
        run: |
          for i in {1..12}; do
            STATUS=$(curl -s -o /dev/null -w "%{http_code}" https://staging.yourdomain.com/health)
            [ "$STATUS" = "200" ] && echo "Healthy" && exit 0
            echo "Attempt $i: status $STATUS. Waiting..."
            sleep 10
          done
          echo "Service did not become healthy" && exit 1

  deploy-production:
    name: Deploy to Production
    runs-on: ubuntu-latest
    needs: smoke-test
    environment:
      name: production
      url: https://yourdomain.com
    # GitHub will pause here if production env has required reviewers
    steps:
      - uses: actions/checkout@v7
      - name: Deploy
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.PROD_HOST }}
          username: ${{ secrets.PROD_USER }}
          key: ${{ secrets.PROD_SSH_KEY }}
          script: |
            cd ~/app
            echo "${{ github.sha }}" > .current-sha
            docker compose pull
            docker compose up -d --remove-orphans
            docker image prune -f

  notify:
    name: Notify
    runs-on: ubuntu-latest
    needs: [deploy-production]
    if: always()
    steps:
      - name: Notify Slack
        uses: slackapi/slack-github-action@v4
        with:
          webhook: ${{ secrets.SLACK_WEBHOOK_URL }}
          webhook-type: incoming-webhook
          payload: |
            {
              "text": "${{ needs.deploy-production.result == 'success' && '✅' || '❌' }} Deploy to production: ${{ needs.deploy-production.result }}\nCommit: ${{ github.sha }}\nBy: ${{ github.actor }}"
            }
```

### Rollback Workflow

```yaml
# .github/workflows/rollback.yml
name: Rollback

on:
  workflow_dispatch:
    inputs:
      environment:
        type: choice
        options: [staging, production]
        required: true
      sha:
        description: 'Git SHA to roll back to (leave empty for previous)'
        required: false

jobs:
  rollback:
    runs-on: ubuntu-latest
    environment: ${{ inputs.environment }}
    steps:
      - uses: actions/checkout@v7

      - name: Determine rollback target
        id: target
        run: |
          if [ -n "${{ inputs.sha }}" ]; then
            echo "sha=${{ inputs.sha }}" >> $GITHUB_OUTPUT
          else
            # Get the SHA before the current one
            PREV=$(git log --format="%H" -n 2 | tail -1)
            echo "sha=$PREV" >> $GITHUB_OUTPUT
          fi

      - name: Execute rollback
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets[format('{0}_HOST', inputs.environment)] }}
          username: ${{ secrets[format('{0}_USER', inputs.environment)] }}
          key: ${{ secrets[format('{0}_SSH_KEY', inputs.environment)] }}
          script: |
            cd ~/app
            IMAGE="ghcr.io/${{ github.repository }}:sha-${{ steps.target.outputs.sha }}"
            echo "Rolling back to: $IMAGE"
            docker pull $IMAGE
            IMAGE_TAG=sha-${{ steps.target.outputs.sha }} docker compose up -d
            echo "${{ steps.target.outputs.sha }}" > .current-sha
            echo "Rollback complete"
```

---

## Deployment Strategies
<!-- bite: 79b05f63-afa8-45a9-bcef-c58895d937ae -->

A deployment strategy is the order in which you stop the old version and start the new one. Each one has its own lessons, with a lab that measures it under traffic:

1. [[devops/05-ci-cd/10-deployment-strategies-1/index|Deployment Strategies 1: Recreate and Rolling]]: stop then start (a gap while it boots), or one instance at a time (no gap, but versions mixed).
2. [[devops/05-ci-cd/11-deployment-strategies-2/index|Deployment Strategies 2: Blue-Green]]: two full copies and one flip, back in one step; and the database catch.
3. [[devops/05-ci-cd/12-deployment-strategies-3/index|Deployment Strategies 3: Canary and Feature Flags]]: a small share first, taken out by its error rate; and features turned on per user.

---

## Releasing from CI
<!-- bite: d2a68b4f-1db9-43ba-8256-e22169001710 -->

### Automated Release Workflow

```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    branches: [main]

permissions:
  contents: write
  packages: write
  pull-requests: write

jobs:
  release:
    runs-on: ubuntu-latest
    outputs:
      released: ${{ steps.release.outputs.released }}
      version: ${{ steps.release.outputs.version }}
      tag: ${{ steps.release.outputs.tag }}

    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0            # full history for changelog generation

      - uses: actions/setup-node@v7
        with:
          node-version: 20
          cache: npm

      - run: npm ci

      # semantic-release analyses commits, determines version, creates tag,
      # generates changelog, and publishes release
      - name: Create Release
        id: release
        uses: cycjimmy/semantic-release-action@v8
        with:
          extra_plugins: |
            @semantic-release/changelog
            @semantic-release/git
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

  docker:
    needs: release
    if: needs.release.outputs.released == 'true'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          ref: ${{ needs.release.outputs.tag }}   # checkout the tagged commit

      - uses: docker/setup-buildx-action@v4

      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - uses: docker/build-push-action@v7
        with:
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:latest
            ghcr.io/${{ github.repository }}:${{ needs.release.outputs.version }}
```

**`.releaserc` (semantic-release configuration):**

```json
{
  "branches": ["main"],
  "plugins": [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    ["@semantic-release/changelog", {
      "changelogFile": "CHANGELOG.md"
    }],
    ["@semantic-release/git", {
      "assets": ["CHANGELOG.md", "package.json"],
      "message": "chore(release): ${nextRelease.version} [skip ci]"
    }],
    "@semantic-release/github"
  ]
}
```

### Manual Version Tagging Workflow

```yaml
# .github/workflows/tag-release.yml
name: Tag and Release

on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Version (e.g. 1.2.3)'
        required: true
      release_notes:
        description: 'Release notes'
        required: true

jobs:
  release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v7

      - name: Update package.json version
        run: |
          npm version ${{ inputs.version }} --no-git-tag-version
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add package.json
          git commit -m "chore(release): v${{ inputs.version }} [skip ci]"
          git push

      - name: Create tag and GitHub release
        uses: softprops/action-gh-release@v3
        with:
          tag_name: v${{ inputs.version }}
          name: Release v${{ inputs.version }}
          body: ${{ inputs.release_notes }}
          generate_release_notes: true   # auto-generate from commit history
```

---

## Related
<!-- bite: 2cedb2ee-d6a9-4fc9-82ef-74cf5be923f6 -->
- [[devops/05-ci-cd/08-ci-pipelines|CI Pipelines]] — the build this deploys
- [[devops/10-orchestration/index|Orchestration]] — rolling and canary rollouts as Kubernetes primitives
- [[devops/11-delivery-and-advanced/01-gitops|GitOps]] — the pull-based alternative to deploying from CI
- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — the SemVer contract these releases follow
- [[devops/07-observability/index|Observability]] — what tells you a canary is failing
- [[devops/05-ci-cd/index|CI/CD module map]]

## About this lesson
<!-- bite: 008279d8-7eaa-4c7f-bc1a-b1a4fbbae701 -->

**Level:** Intermediate → Advanced. **Covers:** The deploy half: pipeline structure and rollback, the four rollout strategies in depth (recreate, rolling, blue-green, canary) with the tradeoffs that pick between them, and cutting releases automatically from CI.
