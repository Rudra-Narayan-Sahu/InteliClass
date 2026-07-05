"""Check Supabase connectivity (reads creds from settings)."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.core.config import settings

URL = settings.SUPABASE_URL
KEY = settings.SUPABASE_KEY
DB_URL = settings.DATABASE_URL

print(f"Supabase URL: {URL}")
print(f"Supabase Key: {KEY[:10]}...{KEY[-4:]}")
print(f"DB URL: {DB_URL[:20]}...{DB_URL[-10:]}")
print()

connected = False

# Method 1: try to import psycopg2 and connect
try:
    import psycopg2
    from urllib.parse import unquote, urlparse
    parsed = urlparse(DB_URL)
    host = parsed.hostname
    port = parsed.port or 5432
    user = parsed.username
    dbname = parsed.path.lstrip("/")
    pw = unquote(parsed.password) if parsed.password else ""
    conn = psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=pw, connect_timeout=8)
    cur = conn.cursor()
    cur.execute("SELECT current_database(), version()")
    row = cur.fetchone()
    print(f"PostgreSQL OK: {row[0]} - {row[1][:50]}")
    cur.close()
    conn.close()
    connected = True
except Exception as e:
    print(f"PostgreSQL direct: {str(e)[:80]}")

# Method 2: Supabase REST API
try:
    from supabase import create_client
    sb = create_client(URL, KEY)
    res = sb.table("users").select("*").limit(3).execute()
    print(f"REST API OK: {len(res.data)} users found")
    connected = True
except Exception as e:
    print(f"REST API: {str(e)[:80]}")

print(f"\nSupabase {'CONNECTED' if connected else 'UNREACHABLE'}")
