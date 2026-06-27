#!/bin/bash
# =============================================================================
# EOMS Backend — Docker Entrypoint
# =============================================================================
set -e

echo "🔍 Waiting for database..."
while ! python -c "
import sys, django, os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()
from django.db import connection
connection.ensure_connection()
print('Database ready')
" 2>/dev/null; do
    echo "  Database not ready yet — retrying in 2s..."
    sleep 2
done
echo "✅ Database is ready"

echo "🔍 Waiting for Redis..."
while ! python -c "
import redis, os
r = redis.from_url(os.environ.get('REDIS_URL', 'redis://redis:6379/0'))
r.ping()
print('Redis ready')
" 2>/dev/null; do
    echo "  Redis not ready yet — retrying in 2s..."
    sleep 2
done
echo "✅ Redis is ready"

exec "$@"
