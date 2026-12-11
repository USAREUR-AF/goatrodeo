# Security policy

goat handles identity, authentication and encrypted transit at the boundary between edge and cloud. Security reports are prioritised over feature work.

## Reporting a vulnerability

**Do not open a public issue.** Use GitHub Private Vulnerability Reporting on this repository: *Security* → *Report a vulnerability*. This opens a private advisory visible only to the maintainers.

Include: a description of the issue and its impact; reproduction steps or a proof of concept; the affected versions, commits or deployment surfaces; whether you have shared it elsewhere.

## What to expect

| Step | Target |
|---|---|
| Acknowledgement | 3 working days |
| Triage and severity | 7 working days |
| Fix or mitigation for a confirmed high or critical issue | 30 days, with a coordinated disclosure date agreed with you |
| Public advisory | when the fix is released, crediting you unless you prefer otherwise |

## Scope

In scope: the code in this repository and the images and release artifacts built from it. Out of scope: the upstream projects goat assembles (NetBird, Zenoh, Ory, SPIRE, Postgres, WireGuard) — report those to their maintainers, and tell us too if goat's integration is affected; any deployment you do not own.

## Safe harbor

If you research and report a vulnerability in good faith under this policy, we consider your research authorized. We will not pursue or support legal action against you for it. If a third party takes action against you for research that followed this policy, we will make known that it was authorized.

Good faith means you:

- test only the code and release artifacts in this repository, or a goatnet you run yourself;
- stop once you have shown the vulnerability, and access, change or keep no data beyond what shows it;
- do not degrade any service, and do not test a deployment you do not own;
- keep the details private until the advisory is published.

A goat deployment belongs to its operator, whose own policy decides whether you may test it.

## Supported versions

Pre-1.0, the latest tagged release of each component is supported. Fixes land on `main` and are released by tag.
