#!/bin/bash
set -euo pipefail

PROJECT_DIR="/home/deploy/archive"
BUCKET="s3://backups"
TIMESTAMP=$(date +%F-%H%M%S)
AGE_RECIPIENT="age1wh9k6dvyjcpkym5ss4d0k2zxv7axdrh7ma94cehfa3g90ntumg3qxhrt33"
TMP="/tmp/secrets-${TIMESTAMP}.tar"

cd "$PROJECT_DIR"

age -r "$AGE_RECIPIENT" .env > "/tmp/env-${TIMESTAMP}.age"
aws s3 cp "/tmp/env-${TIMESTAMP}.age" "${BUCKET}/env-${TIMESTAMP}.age"
rm -f "/tmp/env-${TIMESTAMP}.age"

age -r "$AGE_RECIPIENT" docker/nginx/secrets/cloudflare.ini > "/tmp/cloudflare-${TIMESTAMP}.age"
aws s3 cp "/tmp/cloudflare-${TIMESTAMP}.age" "${BUCKET}/cloudflare-${TIMESTAMP}.age"
rm -f "/tmp/cloudflare-${TIMESTAMP}.age"

echo "$(date -Is) OK: env-${TIMESTAMP}.age, cloudflare-${TIMESTAMP}.age"

FILENAME="db-research-archive-${TIMESTAMP}.dump"
docker compose exec -T db pg_dump -U research-archive -Fc research-archive \
  | aws s3 cp - "${BUCKET}/${FILENAME}"

echo "$(date -Is) OK: ${FILENAME}"
