# Installation and runtime prerequisites

## Current offline pattern

The source-definition normalization example uses bundled fixture data and standard-library Python. It does not require Airbyte, kind, abctl, Postgres, DuckDB, credentials, or network access.

```bash
python examples/pattern.py
python -m unittest discover -s tests -v
```

## Optional Airbyte deployment

Live connector runs require the Airbyte local deployment supported by the selected release, including its Kubernetes/kind or Docker prerequisites and `abctl` version. This repository does not pin the Airbyte release, provide a deployment manifest, or validate a connector run.

Use the official [Airbyte documentation](https://docs.airbyte.com/) and version-matched local deployment guide. Record Airbyte/abctl versions, Kubernetes/kind and Docker versions, resource requirements, service ports, and persistent volumes. Source/destination credentials must be secret-managed and never committed. Use disposable Postgres/DuckDB destinations and authorized test sources.

**Status: offline fixture runnable; live Airbyte installation and connector pipelines not implemented or validated.**
