#!/bin/sh
# Is this server ready for Birka? Run it before the first install, and again
# once `.env` is filled (server-runbook.md, step 2):
#
#   sh infra/check-server.sh
#
# It reads; it changes nothing, starts nothing and writes no file. It never
# prints a value from `.env`, only the setting's name. It asks the sites the
# build and the app need whether they answer, and sends them nothing.
#
# Each line begins with:
#   ok    as the runbook wants it
#   look  cannot be judged from here, or works but is not as the runbook says
#   FIX   the install or the shops' work would fail on it; the line says how
# It exits 1 while a FIX is left.
set -u
LC_ALL=C
export LC_ALL

infra=$(cd "$(dirname "$0")" && pwd)
env_file=$infra/.env
# Where the kernel tells of itself; another only in the tests.
proc=${BIRKA_CHECK_PROC:-/proc}

problems=0
ok() { printf 'ok    %s\n' "$1"; }
look() { printf 'look  %s\n' "$1"; }
fix() {
  problems=$((problems + 1))
  printf 'FIX   %s\n' "$1"
}
have() { command -v "$1" >/dev/null 2>&1; }

# --- the machine -------------------------------------------------------------
echo "The server"
if [ "$(uname -s)" = Linux ]; then
  case $(uname -m) in
    x86_64 | aarch64 | arm64) ok "Linux, $(uname -m)" ;;
    *) fix "the processor is $(uname -m): the images are built for x86_64 and arm64 only" ;;
  esac
else
  fix "this is $(uname -s), not Linux: run it on the server itself"
fi

docker_answers=
if ! have docker; then
  fix "Docker is not installed: Docker Engine 28 or later with the Compose plugin, https://docs.docker.com/engine/install/"
else
  engine=$(docker version --format '{{.Server.Version}}' 2>/dev/null | head -n 1)
  major=${engine%%.*}
  case $major in
    '' | *[!0-9]*)
      fix "Docker's engine does not answer you: start it (sudo systemctl start docker), or add yourself to its group (sudo usermod -aG docker \"\$USER\") and sign in again" ;;
    *)
      docker_answers=yes
      if [ "$major" -ge 28 ]; then
        ok "Docker Engine $engine"
      else
        fix "Docker Engine $engine: 28 or later is needed, an older one lets the server's own network reach unpublished ports"
      fi ;;
  esac
  if docker compose version >/dev/null 2>&1; then
    ok "the Compose plugin"
  else
    fix "\`docker compose\` does not run: install the docker-compose-plugin package"
  fi
fi

cpus=$(grep -c '^processor' "$proc/cpuinfo" 2>/dev/null)
if [ "${cpus:-0}" -ge 2 ]; then
  ok "$cpus processors"
else
  look "${cpus:-0} processor(s) seen: the runbook estimates 2 for two shops"
fi
# A server sold as 2 GB shows a little less: the kernel keeps some.
memory=$(awk '/^MemTotal:/ {print int($2 / 1024)}' "$proc/meminfo" 2>/dev/null)
if [ "${memory:-0}" -ge 1800 ]; then
  ok "$memory MB of memory"
else
  look "${memory:-0} MB of memory: the runbook estimates 2 GB for two shops"
fi

# The disks that fill: Docker's own (the images, the database) and this
# checkout's (the backups). The limit is the one the watcher warns at.
docker_root=
[ -n "$docker_answers" ] && docker_root=$(docker info --format '{{.DockerRootDir}}' 2>/dev/null)
[ -d "$docker_root" ] || docker_root=/
measured=
for place in "$docker_root" "$infra"; do
  set -- $(df -Pk "$place" | awk 'NR == 2 {print $1, $2, $4}')
  [ $# -eq 3 ] && [ "$2" -gt 0 ] || continue
  case " $measured " in *" $1 "*) continue ;; esac
  measured="$measured $1"
  size=$(($2 / 1048576))
  free=$(($3 / 1048576))
  share=$(($3 * 100 / $2))
  if [ "$free" -lt 3 ] || [ "$share" -lt 15 ]; then
    fix "the disk under $place has $free GB free of $size ($share %): under 3 GB or 15 % the bot already warns the owner. Free some, or take a bigger disk"
  elif [ "$size" -lt 18 ]; then
    look "the disk under $place is $size GB, $free free: the runbook estimates 20 for two shops, and the nightly drill needs room for a second database"
  else
    ok "the disk under $place: $free GB free of $size"
  fi
done

# --- its clock ---------------------------------------------------------------
if have timedatectl; then
  if [ "$(timedatectl show -p NTPSynchronized --value 2>/dev/null)" = yes ]; then
    ok "the clock is synchronized"
  else
    fix "the clock is not synchronized: sudo timedatectl set-ntp true. Telegram's sign-in is refused when the clock is wrong"
  fi
  zone=$(timedatectl show -p Timezone --value 2>/dev/null)
  case $zone in
    Europe/Kyiv | Europe/Kiev) ok "the time zone is Kyiv's" ;;
    *) fix "the time zone is ${zone:-unknown}: sudo timedatectl set-timezone Europe/Kyiv, or the nightly backup runs at another hour" ;;
  esac
else
  look "no timedatectl here: see for yourself that the clock is synchronized and the time zone is Kyiv's"
fi

# --- the ports ---------------------------------------------------------------
# Who listens, by the kernel's own tables: no tool to install. A line's
# second field ends with the port in hex, its fourth is the state.
taken() {
  cat "$proc/net/$1" "$proc/net/${1}6" 2>/dev/null |
    awk -v port=":$2" -v state="$3" 'toupper(substr($2, length($2) - 4)) == port && $4 == state {found = 1}
                                     END {exit !found}'
}
own_caddy=
[ -n "$docker_answers" ] && own_caddy=$(docker ps -q --filter label=com.docker.compose.project=birka \
  --filter label=com.docker.compose.service=caddy 2>/dev/null)
if [ -n "$own_caddy" ]; then
  ok "ports 80 and 443 are Birka's own Caddy's already"
else
  busy=
  taken tcp 0050 0A && busy="80"
  taken tcp 01BB 0A && busy="$busy 443"
  taken udp 01BB 07 && busy="$busy 443/udp"
  if [ -z "$busy" ]; then
    ok "ports 80 and 443 are free"
  else
    fix "taken by another program: port $(echo $busy). \`sudo ss -lntup\` names it; stop it for good, often nginx or apache2"
  fi
fi

# --- what it can reach -------------------------------------------------------
if have curl; then
  unreached=$(
    for site in github.com registry-1.docker.io deb.debian.org apt.postgresql.org pypi.org \
      files.pythonhosted.org registry.npmjs.org api.telegram.org acme-v02.api.letsencrypt.org; do
      (curl -sS -o /dev/null --max-time 15 "https://$site/" 2>/dev/null || echo "$site") &
    done
    wait
  )
  if [ -z "$unreached" ]; then
    ok "it reaches Docker Hub, the libraries, Telegram and the certificates' issuer"
  else
    fix "no answer from: $(echo $unreached). The build, the bot or the certificate needs each; ask the hosting whether it closes the way out"
  fi
else
  fix "curl is not installed: the runbook's checks use it (sudo apt install curl)"
fi

# Caddy reads it with no privilege of root's (ADR-0017).
case $(ls -l "$infra/Caddyfile" 2>/dev/null | cut -c8) in
  r) ok "Caddy may read infra/Caddyfile" ;;
  *) fix "infra/Caddyfile is not readable by everyone: chmod 644 $infra/Caddyfile" ;;
esac

# --- the settings ------------------------------------------------------------
echo
echo "The settings, infra/.env"
finish() {
  echo
  if [ "$problems" -eq 0 ]; then
    echo "Nothing to fix. $1"
    exit 0
  fi
  echo "To fix: $problems. Then run this again."
  exit 1
}
if [ ! -f "$env_file" ]; then
  look "there is none yet: server-runbook.md, step 2, then run this again"
  finish "The settings are still to come."
fi

# The value as compose takes it: the last line of that name, its quotes and a
# Windows line end off. For comparing only: nothing below prints one.
setting() {
  sed -n "s/^[[:space:]]*$1=//p" "$env_file" | tail -n 1 | tr -d '\r' |
    sed -e 's/[[:space:]]*$//' -e 's/^"\(.*\)"$/\1/' -e "s/^'\(.*\)'\$/\1/"
}
matches() { printf '%s\n' "$1" | grep -Eq -e "$2"; }

case $(ls -l "$env_file" | cut -c1-10) in
  -rw------- | -r--------) ok "only you read it" ;;
  *) fix "others on the server may read it: chmod 600 $env_file" ;;
esac
if grep -q 'AGE-SECRET-KEY' "$env_file"; then
  fix "the owner's PRIVATE key is in it. It must never be on the server: whoever takes the server would read every backup. Delete the line, keep the key with the owner, and make a new pair if anyone else could have read this file"
fi

case $(setting BIRKA_APP_ENV) in
  '' | production) ok "BIRKA_APP_ENV is production" ;;
  staging) look "BIRKA_APP_ENV is staging: right for a trial, production for the shops" ;;
  *) fix "BIRKA_APP_ENV is neither production nor staging: the API will not start" ;;
esac

domain=$(setting BIRKA_DOMAIN)
if [ -z "$domain" ] || [ "$domain" = localhost ]; then
  fix "BIRKA_DOMAIN is not set: the shop's domain, like shop.example.com"
elif ! matches "$domain" '^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$'; then
  fix "BIRKA_DOMAIN must be the name alone, like shop.example.com: no https://, no slash, no port, no spaces"
elif matches "$domain" '^[0-9.]+$'; then
  fix "BIRKA_DOMAIN is an address, not a name: Telegram opens the app by a domain with a certificate"
elif ! have getent; then
  look "no getent here: see for yourself that the domain's A record is this server's address, and that it has no AAAA record"
else
  named=$(getent ahostsv4 "$domain" 2>/dev/null | awk '{print $1}' | sort -u)
  # A name with IPv4 alone comes back here as ::ffff:1.2.3.4.
  six=$(getent ahostsv6 "$domain" 2>/dev/null | awk '{print $1}' | grep -v '^::ffff:' | sort -u)
  own=$(hostname -I 2>/dev/null)
  if [ -z "$named" ]; then
    fix "the domain has no address yet: make its A record at the registrar, this server's IPv4 address. A new record may take an hour"
  else
    named=$(echo $named)
    case $named in
      127.*) fix "this server takes the domain for itself ($named): remove its line from /etc/hosts, then run this again" ;;
      *' '*) fix "the domain has several addresses ($named): leave the one A record of this server" ;;
      *)
        case " $own " in
          *" $named "*) ok "the domain points at this server ($named)" ;;
          *) look "the domain points at $named; this server calls itself ${own:-nothing}. Right only if the hosting's panel gives $named as this server's public address" ;;
        esac ;;
    esac
  fi
  if [ -n "$six" ]; then
    fix "the domain has an AAAA record: remove it. Every phone on IPv6 would reach the app as one address and share one sign-in limit"
  else
    [ -z "$named" ] || ok "the domain has no AAAA record"
  fi
fi

owner_password=$(setting POSTGRES_PASSWORD)
app_password=$(setting BIRKA_APP_DB_PASSWORD)
secret=$(setting BIRKA_SESSION_SECRET)
# Both passwords go into an address: a character with a meaning there breaks
# it, and `$` is compose's own. base64 has none that does.
for name in POSTGRES_PASSWORD BIRKA_APP_DB_PASSWORD; do
  value=$(setting "$name")
  if [ -z "$value" ]; then
    fix "$name is empty: openssl rand -base64 32"
  elif [ "${#value}" -lt 32 ]; then
    fix "$name is shorter than 32 characters: openssl rand -base64 32"
  elif ! matches "$value" '^[A-Za-z0-9+/=_.-]+$'; then
    fix "$name has a character that breaks the database's address: openssl rand -base64 32 makes none"
  else
    ok "$name"
  fi
done
if [ -z "$secret" ]; then
  fix "BIRKA_SESSION_SECRET is empty: openssl rand -base64 48"
elif [ "${#secret}" -lt 32 ]; then
  fix "BIRKA_SESSION_SECRET is shorter than 32 bytes: the API will not start. openssl rand -base64 48"
elif matches "$secret" '[[:space:]$]'; then
  # Compose ends a value at « #» and puts a variable for `$name`: the API
  # would get less than is written here.
  fix "BIRKA_SESSION_SECRET has a space or a dollar sign: the API would get only a part of it. openssl rand -base64 48 makes none"
else
  ok "BIRKA_SESSION_SECRET"
fi
if [ -n "$owner_password$app_password$secret" ] && {
  [ "$owner_password" = "$app_password" ] || [ "$owner_password" = "$secret" ] || [ "$app_password" = "$secret" ]
}; then
  fix "two of the passwords and the session secret are the same: each needs its own"
fi

token=$(setting BIRKA_TELEGRAM_BOT_TOKEN)
if [ -z "$token" ]; then
  fix "BIRKA_TELEGRAM_BOT_TOKEN is empty: @BotFather gives it"
elif matches "$token" '^[0-9]+:[A-Za-z0-9_-]{30,}$'; then
  ok "BIRKA_TELEGRAM_BOT_TOKEN has a token's form"
else
  fix "BIRKA_TELEGRAM_BOT_TOKEN is not a bot's token: digits, a colon, then about 35 letters and digits, with no spaces"
fi

recipients=$(setting BIRKA_BACKUP_AGE_RECIPIENTS | tr ', ' '\n\n' | grep -v '^$')
if [ -z "$recipients" ]; then
  fix "BIRKA_BACKUP_AGE_RECIPIENTS is empty: every nightly backup would fail. The owner's public key, age1… (backup-restore-runbook.md, step 1)"
elif printf '%s\n' "$recipients" | grep -Evq '^age1[02-9ac-hj-np-z]{58}$'; then
  fix "BIRKA_BACKUP_AGE_RECIPIENTS holds something that is not a public age key: each is age1 and 58 more characters"
else
  ok "BIRKA_BACKUP_AGE_RECIPIENTS: $(printf '%s\n' "$recipients" | grep -c .) key(s). Only the owner's test opening proves it is the right one"
fi

admins=$(setting BIRKA_ADMIN_TELEGRAM_IDS)
if [ -z "$admins" ]; then
  look "BIRKA_ADMIN_TELEGRAM_IDS is empty: only the owner would hear of trouble"
elif matches "$admins" '^[0-9]+([[:space:],;]+[0-9]+)*[[:space:],;]*$'; then
  ok "BIRKA_ADMIN_TELEGRAM_IDS"
else
  fix "BIRKA_ADMIN_TELEGRAM_IDS must be Telegram ids, digits separated by commas: not names, not phone numbers with a +"
fi
heartbeat=$(setting BIRKA_HEARTBEAT_URL)
if [ -z "$heartbeat" ]; then
  look "BIRKA_HEARTBEAT_URL is empty: nobody would hear if the whole server died (step 8a)"
elif matches "$heartbeat" '^https://[^[:space:]]+$'; then
  ok "BIRKA_HEARTBEAT_URL"
else
  fix "BIRKA_HEARTBEAT_URL must be the whole address, from https://"
fi
[ -z "$(setting BIRKA_SENTRY_DSN)" ] ||
  look "BIRKA_SENTRY_DSN is set: the owner decided error details stay in the server's log (2026-10-03)"

if [ "$problems" -eq 0 ] && [ -n "$docker_answers" ]; then
  if (cd "$infra" && docker compose config -q >/dev/null 2>&1); then
    ok "compose takes the file"
  else
    fix "compose does not take it: \`cd $infra && docker compose config -q\` says why"
  fi
fi
look "not seen from here: whether the hosting's own firewall lets 80 and 443 in (443 over UDP too)"
finish "Go on with step 3."
