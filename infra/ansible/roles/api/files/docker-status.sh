#!/bin/bash

/usr/bin/docker ps \
  --filter "name=single-node-wazuh" \
  --format '{{.Names}}|{{.Status}}'
