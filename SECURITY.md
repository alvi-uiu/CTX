# Security Policy

## Threat model

CTX is a local-only tool. It runs entirely on your machine, has no cloud dependencies, and makes no network requests (except the local web UI on `127.0.0.1`).

**What CTX does NOT do:**
- Send data to external servers
- Store passwords, API keys, or secrets
- Execute untrusted code
- Open ports to the network (the UI binds to `127.0.0.1` only)

## What counts as a vulnerability

1. A skill's content being readable by another process it shouldn't be — though skills are stored as plain markdown files in `~/.ctx/skills/`, same as any other file on your system.
2. The local web UI (`ctx ui`) exposing endpoints that could be accessed from another machine or used for injection. It binds to `127.0.0.1` specifically.
3. Any crash or corruption when reading malformed skill files.

## Reporting

Open a [GitHub Security Advisory](https://github.com/alvi-uiu/CTX/security/advisories/new) for anything sensitive, or a regular issue otherwise.
