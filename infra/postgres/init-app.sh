#!/bin/sh
# Called only when the official PostgreSQL image initializes an empty volume.
set -eu

case "${APP_DB_PASSWORD:-}" in
  ""|replace-me) echo 'Set APP_DB_PASSWORD to a local password before initialization.' >&2; exit 1 ;;
esac

psql --set=ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv app_password APP_DB_PASSWORD
\getenv database_name POSTGRES_DB
CREATE ROLE careermatch LOGIN PASSWORD :'app_password' NOSUPERUSER NOCREATEDB NOCREATEROLE;
REVOKE ALL ON DATABASE :"database_name" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"database_name" TO careermatch;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA careermatch AUTHORIZATION careermatch;
REVOKE ALL ON SCHEMA careermatch FROM PUBLIC;
ALTER ROLE careermatch IN DATABASE :"database_name" SET search_path = careermatch;
SQL
