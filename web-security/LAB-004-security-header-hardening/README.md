# LAB-004 — Web Security Hardening & Automated CSP Validation

**Analyst / site owner:** Syed Mohqiq Hussain  
**Assessment date:** 14 December 2026  
**Asset:** [mohqiq.vercel.app](https://mohqiq.vercel.app/) — personal static cybersecurity portfolio  
**Domain:** Web security · Security configuration · DevSecOps  
**Outcome:** D → A+; five missing HTTP security headers remediated; six of six detected; initial CI run passed.

## Executive summary

I assessed the HTTP security headers of my own deployed portfolio using SecurityHeaders.com by Snyk. The initial result was grade D, with only Strict-Transport-Security detected. The site already used a restrictive hash-based Content Security Policy (CSP) in an HTML meta element, but five security headers were absent from the HTTP response.

With AI-assisted implementation, I configured Vercel response headers, added a Python validator and a GitHub Actions workflow, and rescanned the deployed site. The second scan reported A+ and detected all six evaluated headers. This is a real configuration-hardening project on an owned production website, not a penetration test, a real-world incident response engagement, or a claim that the site is vulnerability-free.

## Scope and methodology

- Asset owner authorized assessment of the portfolio's public HTTPS homepage.
- Baseline and retest used SecurityHeaders.com with follow redirects enabled; both report summaries are based on the author's supplied screenshots.
- Source review covered the existing HTML meta CSP, Vercel configuration and validation workflow via the portfolio repository.
- Remediation focused on browser security controls, not exploitation or testing other Vercel customers.
- No authenticated areas, third-party services or other hosts were assessed.

## Timeline and evidence

| Stage | Evidence | Result |
| --- | --- | --- |
| Baseline | E01 — screenshot, 14 Dec 2026 06:34:35 UTC | D; HSTS present; five missing headers |
| Configuration | [Header configuration commit](https://github.com/syedmohqiq/Cybersecurity-Portfolio/commit/cc0978037da370d98a5389bb41bfdecb62eaf819) | Five response headers configured |
| Automation | [Validator commit](https://github.com/syedmohqiq/Cybersecurity-Portfolio/commit/d49dcc4f6032a4c0ac6e1414830587fa9d8ad4fc), [workflow commit](https://github.com/syedmohqiq/Cybersecurity-Portfolio/commit/c1267fb7de38433c49f82ca577cf00ad510a8f5d) | Automated source-policy verification |
| CI verification | [GitHub Actions run 49228786552](https://github.com/syedmohqiq/Cybersecurity-Portfolio/actions/runs/49228786552) | validate-csp job and validation step succeeded |
| Retest | E02 — screenshot, 14 Dec 2026 06:44:16 UTC | A+; all six headers detected |

The two scan timestamps are 9 minutes 41 seconds apart. This measures elapsed time between scans, not the duration of each engineering task. The original screenshots are embedded below; see the [evidence register](evidence/README.md) for filenames and recorded SHA-256 digests.

### E01 — Baseline scan (D)

![SecurityHeaders baseline scan showing grade D and five missing headers](evidence/01-before-securityheaders-d.png)

*Figure 1 — 14 December 2026, 06:34:35 UTC. Only HSTS detected.*

### E02 — Post-remediation scan (A+)

![SecurityHeaders retest showing grade A+ and all six headers](evidence/02-after-securityheaders-a-plus.png)

*Figure 2 — 14 December 2026, 06:44:16 UTC. All six evaluated headers detected.*

## Findings and remediation

| ID | Header | Baseline | Remediation | Retest |
| --- | --- | --- | --- | --- |
| F01 | Content-Security-Policy | Missing from HTTP response; HTML meta policy existed | Preserve restrictive hash-based CSP; deliver HTTP CSP with frame-ancestors 'none' and upgrade-insecure-requests | Present |
| F02 | X-Frame-Options | Missing | DENY; complements CSP framing restriction | Present |
| F03 | X-Content-Type-Options | Missing | nosniff | Present |
| F04 | Referrer-Policy | Missing | no-referrer | Present |
| F05 | Permissions-Policy | Missing | Disable camera, microphone, geolocation, payment and USB access | Present |
| F06 | Strict-Transport-Security | Present | Retain hosting-platform-provided HSTS | Present |

These are missing defense-in-depth controls, not proof of exploitable XSS, clickjacking or MIME confusion. CSP limits permitted sources and mitigates certain injection risks; framing restrictions reduce clickjacking exposure; nosniff reduces MIME interpretation ambiguity; referrer and permissions policies reduce unnecessary browser disclosure and feature access. The initial meta policy was not equivalent to delivering all protections via HTTP; notably frame-ancestors must be delivered as a response header.

## Remediation design

The portfolio is static HTML with two executable inline JavaScript blocks and one inline stylesheet. The existing meta policy already specified a deny-by-default source policy and SHA-256 hashes. I retained the executable code and stylesheet unchanged during the original remediation and added the missing server response controls in vercel.json.

The resulting response CSP preserves default-src 'none', object-src 'none', base-uri 'none', form-action 'none', connect-src 'none', data-only images, and exact hashes for executable scripts and styles. It adds frame-ancestors 'none' and upgrade-insecure-requests. No unsafe-inline or unsafe-eval exceptions were introduced. HSTS was already provided by the hosting platform, so it was not duplicated in the new configuration.

Implementation references (portfolio source repository is private; links require authorized access):
- [vercel.json at remediation commit](https://github.com/syedmohqiq/Cybersecurity-Portfolio/blob/cc0978037da370d98a5389bb41bfdecb62eaf819/vercel.json)
- [scripts/validate_csp.py at initial successful workflow commit](https://github.com/syedmohqiq/Cybersecurity-Portfolio/blob/c1267fb7de38433c49f82ca577cf00ad510a8f5d/scripts/validate_csp.py)
- [Security workflow](https://github.com/syedmohqiq/Cybersecurity-Portfolio/blob/c1267fb7de38433c49f82ca577cf00ad510a8f5d/.github/workflows/security-headers.yml)
- [Maintenance documentation](https://github.com/syedmohqiq/Cybersecurity-Portfolio/blob/3b2076d901aec15ba50410ccede7dada8793673a/SECURITY.md)

## Automated CSP validation

The dependency-free Python validator parses the HTML, extracts executable inline script and style contents, computes SHA-256 digests and encodes them in Base64. It excludes inert JSON data blocks. It compares the expected hash sets against both HTML meta and HTTP policies, checks the restrictive baseline and required configured headers, rejects unexpected inline style/event-handler attributes and selected overriding directives, and exits nonzero on a mismatch.

GitHub Actions invokes the validator on pushes, pull requests and manual dispatch, with read-only repository contents permission. The initial recorded run completed successfully. This is a detection check, not an enforced deployment gate: Vercel can deploy independently unless repository and deployment protections are configured.

For maintainers, run `python3 scripts/validate_csp.py` from the portfolio repository root before changing script or style content. Review intended changes and synchronize the hashes in both policies. Do not weaken CSP to bypass a failing check.

## Retest results

| Metric | Before | After |
| --- | --- | --- |
| SecurityHeaders grade | D | A+ |
| Evaluated headers present | 1 / 6 | 6 / 6 |
| Missing evaluated headers | 5 | 0 |
| Automated source validation | Not configured | Initial run passed |

The retest screenshot also shows HTTP/2 200 and an access-control-allow-origin wildcard in the visible raw headers. The latter is a separate observation, not a confirmed vulnerability; applicability depends on the resources, credentials and site requirements. It was not changed or evaluated further in this project.

## Residual risk and verification limits

- A+ evaluates the scanner's header criteria at a point in time, not all vulnerabilities, all routes, or application security generally.
- The two screenshots document report summaries; they do not contain complete raw response captures. Independent browser regression testing of every interactive feature is not evidenced here.
- The validator checks source/configuration, not deployed response headers or browser behavior.
- CI success alone does not establish deployment gating. A required check and appropriate Vercel deployment protections are recommended.
- The public site is static; reassess CSP, CORS and permissions if new assets, forms, APIs or integrations are introduced.
- Future verification should capture complete response headers, test theme switching, project filtering/dialogs, credential links and copy-email behavior, and repeat the scanner after material changes.

## Lessons learned

1. Security controls must be verified at the delivery layer, not merely present in source code.
2. A restrictive policy can be retained without adding broad script exceptions; hash validation helps prevent accidental breakage.
3. Baseline, remediation commits, CI results and an external retest form a useful evidence chain.
4. Security configuration findings should be distinguished from demonstrated vulnerabilities and remaining risk.
5. Continuous validation is valuable, but detection and release enforcement are different controls.

## SOC and DevSecOps relevance

This project demonstrates baseline assessment, configuration analysis, risk-aware remediation, change tracking, automated regression checks, evidence documentation and post-remediation validation. It complements the network investigations and cryptographic recovery exercises in this notebook.

**Tools:** SecurityHeaders.com · HTTP security headers · CSP · Vercel · GitHub · GitHub Actions · Python · SHA-256.

## Evidence and attribution

Assessment and post-remediation scans were performed by the site owner; repository implementation and documentation were AI-assisted. Screenshot findings are based on the two original supplied captures and the CI outcome was checked through GitHub. No offensive testing was conducted.
