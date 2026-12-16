#!/bin/bash
set -eu

tmp=$(mktemp -d /etc/kea/ansible-XXXXXX)
trap 'rm -rf -- "$tmp"' EXIT

chown root:_kea "$tmp"
chmod 0750 "$tmp"

install -o root -g _kea -m 0640 "$1" "$tmp/kea-dhcp4.conf"

runuser -u _kea -- /usr/sbin/kea-dhcp4 -t "$tmp/kea-dhcp4.conf"
