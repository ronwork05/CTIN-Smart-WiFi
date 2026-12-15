#!/bin/sh
set -eu

fail_closed() {
    echo "[FAIL-CLOSED] $1" >&2
    exit 1
}

RADIUS_SHARED_SECRET="${RADIUS_SHARED_SECRET:-}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-}"
POSTGRES_USER="${POSTGRES_USER:-ctin_portal}"
POSTGRES_DB="${POSTGRES_DB:-ctin_smart_wifi}"
RADIUS_CLIENT_CIDR="${RADIUS_CLIENT_CIDR:-127.0.0.1/32}"
RADIUS_SESSION_TIMEOUT="${RADIUS_SESSION_TIMEOUT:-900}"

if [ -z "${RADIUS_SHARED_SECRET}" ]; then
    fail_closed "RADIUS_SHARED_SECRET must be non-empty."
fi
case "${RADIUS_SHARED_SECRET}" in
    CHANGE_ME*)
        fail_closed "RADIUS_SHARED_SECRET cannot use a CHANGE_ME placeholder."
        ;;
esac

if [ -z "${POSTGRES_PASSWORD}" ]; then
    fail_closed "POSTGRES_PASSWORD must be non-empty."
fi
case "${POSTGRES_PASSWORD}" in
    CHANGE_ME*)
        fail_closed "POSTGRES_PASSWORD cannot use a CHANGE_ME placeholder."
        ;;
esac

if [ -z "${RADIUS_CLIENT_CIDR}" ]; then
    fail_closed "RADIUS_CLIENT_CIDR must be non-empty."
fi

case "${RADIUS_SESSION_TIMEOUT}" in
    ''|*[!0-9]*)
        fail_closed "RADIUS_SESSION_TIMEOUT must be a positive integer."
        ;;
esac
if [ "${RADIUS_SESSION_TIMEOUT}" -le 0 ]; then
    fail_closed "RADIUS_SESSION_TIMEOUT must be > 0."
fi

export RADIUS_SHARED_SECRET POSTGRES_PASSWORD POSTGRES_USER POSTGRES_DB RADIUS_CLIENT_CIDR RADIUS_SESSION_TIMEOUT

render_template() {
    src="$1"
    dst="$2"
    awk '
    function replace_all(str, pat, val,    pos, out, pat_len) {
        out = ""
        pat_len = length(pat)
        while ((pos = index(str, pat)) > 0) {
            out = out substr(str, 1, pos - 1) val
            str = substr(str, pos + pat_len)
        }
        return out str
    }
    {
        line = $0
        line = replace_all(line, "__RADIUS_SHARED_SECRET__", ENVIRON["RADIUS_SHARED_SECRET"])
        line = replace_all(line, "__RADIUS_CLIENT_CIDR__", ENVIRON["RADIUS_CLIENT_CIDR"])
        line = replace_all(line, "__POSTGRES_USER__", ENVIRON["POSTGRES_USER"])
        line = replace_all(line, "__POSTGRES_PASSWORD__", ENVIRON["POSTGRES_PASSWORD"])
        line = replace_all(line, "__POSTGRES_DB__", ENVIRON["POSTGRES_DB"])
        line = replace_all(line, "__RADIUS_SESSION_TIMEOUT__", ENVIRON["RADIUS_SESSION_TIMEOUT"])
        print line
    }' "${src}" > "${dst}"
}

mkdir -p /etc/raddb/mods-available /etc/raddb/mods-enabled /etc/raddb/mods-config/sql/main/postgresql /etc/raddb/sites-available /etc/raddb/sites-enabled

render_template /etc/raddb-templates/clients.conf.tmpl /etc/raddb/clients.conf
render_template /etc/raddb-templates/mods-available/sql.tmpl /etc/raddb/mods-available/sql
render_template /etc/raddb-templates/mods-config/sql/main/postgresql/queries.conf.tmpl /etc/raddb/mods-config/sql/main/postgresql/queries.conf
cp /etc/raddb-templates/sites-available/default /etc/raddb/sites-available/default

ln -sf ../mods-available/sql /etc/raddb/mods-enabled/sql
rm -f /etc/raddb/sites-enabled/inner-tunnel
ln -sf ../sites-available/default /etc/raddb/sites-enabled/default

chown root:radius /etc/raddb/clients.conf /etc/raddb/mods-available/sql
chmod 640 /etc/raddb/clients.conf /etc/raddb/mods-available/sql
chmod 644 /etc/raddb/mods-config/sql/main/postgresql/queries.conf /etc/raddb/sites-available/default

radiusd -C
exec radiusd -f -l stdout
