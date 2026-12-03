#!/bin/bash
set -e

app="$1"
if [[ "$app" != "central" && "$app" != "peripheral" ]]; then
  echo "Usage: $0 central|peripheral" >&2
  exit 1
fi

cd "$(dirname "$0")/.."

docker run --rm -v "$PWD":/app -e ZEPHYR_BASE=/ncs/zephyr ble-radar-ncs:v3.4.1 "
  trap 'chown -R $(id -u):$(id -g) /app/build_docker' EXIT
  west build -b nrf54l15dk/nrf54l15/cpuapp $app -d build_docker/$app
"
