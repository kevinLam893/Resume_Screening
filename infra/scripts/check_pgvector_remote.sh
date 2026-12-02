#!/bin/bash
set -e
echo "=== postgres process ==="
ps -p 20264 -o args= || ps aux | grep '[p]ostgres' | head -20
echo "=== find psql ==="
command -v psql || true
find /usr -name 'psql' 2>/dev/null | head -20
echo "=== packages ==="
rpm -qa 2>/dev/null | grep -iE 'postgres|vector' | sort || true
echo "=== version / extension ==="
PSQL=$(find /usr -name psql 2>/dev/null | head -1)
if [ -z "$PSQL" ]; then
  echo "psql not found"
  exit 1
fi
echo "using $PSQL"
sudo -u postgres "$PSQL" -c "SELECT version();"
sudo -u postgres "$PSQL" -c "SELECT name, default_version, installed_version FROM pg_available_extensions WHERE name='vector';"
sudo -u postgres "$PSQL" -d resumescreening -c "SELECT current_database(), current_user;" || true
sudo -u postgres "$PSQL" -d resumescreening -c "CREATE EXTENSION IF NOT EXISTS vector;" || true
sudo -u postgres "$PSQL" -d resumescreening -c "SELECT extname, extversion FROM pg_extension WHERE extname='vector';" || true
