# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| 2.x | Yes |
| 1.x | Security fixes only |

## Built-In SDK Security Controls

- **Header-Only Credentials:** API keys are sent exclusively via `Authorization`, `X-Api-Token`, or `X-Api-Key` headers and never placed in URL query strings.
- **HTTPS & TLS Enforcement:** Plaintext `http://` base URLs are rejected by default for non-localhost hosts, and TLS verification (`ssl.create_default_context()`) is enabled by default.
- **Cross-Origin Redirect Blocking:** Redirects are handled manually; cross-origin redirects are rejected so credentials are never leaked to a third-party domain.
- **Secret Redaction:** `Config`, `FitmentClient`, and `AsyncFitmentClient` redact `api_key` in `repr()` and `to_dict()`.
- **Input & Path Hardening:** Path segments reject traversal tokens (`..`, `.`) and slashes; headers and API keys reject CR/LF/NUL characters.
- **Memory Protection:** Response bodies are bounded by `max_response_bytes` (10 MB default).

## Reporting a Vulnerability

If you discover a security vulnerability in this SDK or in Fitment API, please report it responsibly by emailing **support@fitment-api.com** with the subject `[Security] fitment-sdk-python`.

Please do not open a public GitHub issue for security vulnerabilities. We will acknowledge your report within 48 hours.
