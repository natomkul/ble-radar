#!/bin/bash
set -e

app="$1"
if [[ "$app" == "central" ]]; then
  sn="${2:-1057770480}"
elif [[ "$app" == "peripheral" ]]; then
  sn="${2:-1057769495}"
else
  echo "Usage: $0 central|peripheral [serial_number]" >&2
  exit 1
fi

cd "$(dirname "$0")/.."

docker run -t --rm --privileged -v /dev:/dev -v "$PWD":/app -w /app -e ACCEPT_JLINK_LICENSE=1 \
  ble-radar-ncs:v3.4.1 "
  nrfutil device program --firmware build_docker/$app/$app/zephyr/zephyr.hex --serial-number $sn &&
  nrfutil device reset --serial-number $sn
"
