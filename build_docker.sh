#!/bin/bash
NAMESPACE="${1:-codebase_b1043_app}"
docker build -t "$NAMESPACE" .
