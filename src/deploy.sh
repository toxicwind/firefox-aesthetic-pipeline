#!/bin/bash
# rsync-based deployment to mildlyawesome.com
# Delta sync - only transfers changed files

set -e

# Load .env
source "$(dirname "$0")/../.env"

# Rsync with delta algorithm
rsync -avz --delete \
  --exclude 'node_modules' \
  --exclude '.git' \
  --exclude '*.log' \
  --exclude 'baselines/' \
  --exclude 'diffs/' \
  --compress-level=9 \
  --progress \
  ~/development/firefox-aesthetic-pipeline/ \
  "${DEPLOY_USER}@${DEPLOY_HOST}:${DEPLOY_PATH}"

echo "Deployment complete to ${DEPLOY_HOST}"
