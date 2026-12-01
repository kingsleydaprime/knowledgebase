#!/bin/sh
# Runs a command against a throwaway Kubernetes cluster made by kind, in podman (or docker), deleted afterwards.
# Needs kind and kubectl on PATH, and the kindest/node image (about 1 GB; kind pulls it the first time) and
# node:24-alpine. The cluster gets its own kubeconfig in a temporary folder, so ~/.kube/config is never touched.
# Builds ./app as localhost/mama-put:lab and loads it into the cluster.
# Usage: sh with-kind.sh <command> [args...]    The command sees KUBECONFIG.
set -eu
dir=$(mktemp -d)
name=lab-$$
run=$(command -v podman || command -v docker)
export KIND_EXPERIMENTAL_PROVIDER=$(basename "$run")
export KUBECONFIG="$dir/kubeconfig"
stop() { kind delete cluster --name "$name" >/dev/null 2>&1 || true; rm -rf "$dir"; }
trap stop EXIT
kind create cluster --name "$name" --kubeconfig "$KUBECONFIG" --wait 180s >/dev/null 2>&1
"$run" build -q -t localhost/mama-put:lab app >/dev/null
# `kind load docker-image` only works with Docker; an image archive works with both.
"$run" save -o "$dir/image.tar" localhost/mama-put:lab >/dev/null
kind load image-archive "$dir/image.tar" --name "$name" >/dev/null
"$@"
