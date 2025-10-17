#!/usr/bin/env bash
# wait-for-it.sh - wait until a host:port are available

hostport="$1"
shift
cmd="$@"

host="${hostport%:*}"
port="${hostport#*:}"

echo "Waiting for $host:$port..."
until nc -z "$host" "$port"; do
  sleep 1
done
echo "$host:$port is available, starting..."
exec $cmd
