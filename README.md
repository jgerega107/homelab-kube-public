# Homelab Kubernetes

This repository shows how an RKE2 cluster and a small Docker Compose host can
share routing, storage, and monitoring. It is a sanitized configuration example.
The Git URLs, domains, addresses, users, and storage locations are placeholders.

## Start with a request

Follow [Home Assistant](apps/homeassistant-external/gateway.yaml) from an
HTTPRoute on the [Cilium gateway](infrastructure/cilium/public-gateway.yaml)
to a [Service and EndpointSlice](apps/homeassistant-external/backend.yaml)
for a device outside Kubernetes. The [certificate issuer](infrastructure/cert-manager/clusterissuer.yaml)
and [DNS providers](infrastructure/external-dns/) handle TLS and DNS.

## Explore the cluster

- [Argo CD](argocd/root.yaml) discovers [child applications](argocd/apps/)
  that combine Helm charts, values files, and Kustomize resources.
- [Jellyfin](apps/jellyfin/) combines GPU scheduling with fallback to CPU
  transcoding. [Immich](apps/immich/) separates photo storage from its database.
- [Longhorn](infrastructure/longhorn/) manages replicated volumes, snapshots,
  and backup jobs. Larger shared libraries use NFS.
- [Observability](infrastructure/observability/) collects metrics and logs
  and provisions Grafana alert rules. [Compose examples](docker/monitor/compose/)
  show where the monitoring services run outside the cluster.

## Using these examples

Adapt individual resources to your environment before deploying. Supply your own
credentials, DNS zones, registry images, node labels, and persistent storage.
Some dependencies stay private, including host configuration, bot workloads,
backups, and operational scripts. Secret references show the expected interfaces.

The files are generated together. Direct edits here will be replaced on the
next update.
