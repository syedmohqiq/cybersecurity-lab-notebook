# LAB-003 — Dark Matter: RSA Cryptanalysis & Ransomware Recovery

**Analyst:** Syed Mohqiq Hussain  
**Date:** 10 December 2026  
**Environment:** [TryHackMe Dark Matter](https://tryhackme.com/room/hfb1darkmatter) — authorized Ubuntu training VM  
**Outcome:** Successful decryption confirmed by the lab application.

## Executive summary

A simulated ransomware incident affected files belonging to a fictional school. The exercise exposed RSA public-key parameters and an encrypted symmetric key in a temporary directory. I identified a weak 128-bit RSA modulus, obtained its prime factors through FactorDB, reconstructed the private exponent using Bash and Python, and submitted that exponent to the recovery interface. The application displayed “Files decrypted successfully!”.

This is a guided training investigation, not a real-world incident or production malware reverse-engineering engagement. The final challenge flag and exact solution keys are intentionally omitted.

## Investigation timeline

| Stage | Action | Result |
| --- | --- | --- |
| 01 | Inspect the temporary directory | Identified `public_key.txt` and `encrypted_aes_key.bin`. |
| 02 | Inspect public key | Identified modulus n and public exponent e = 65537. |
| 03 | Factor the modulus with FactorDB | Database returned FF (fully factored) and two prime factors. |
| 04 | Reconstruct RSA parameters | Calculated n, Euler's totient and the modular inverse d. |
| 05 | Examine encrypted symmetric key | Used xxd and Python to interpret the 16-byte ciphertext and recover a 16-byte candidate AES key. |
| 06 | Recover files | Entered the private exponent into the lab interface; success dialog confirmed decryption. |

## Technical findings

- **Inadequate RSA key length:** the observed modulus was 128 bits, far below the commonly used minimum of 2048 bits for modern RSA.
- **Closely spaced primes:** the two prime factors differed by only 24, making Fermat-style factorization particularly effective. FactorDB was the actual factorization method used in this exercise.
- **Exposed artifacts:** the lab's temporary directory contained a public key and an encrypted AES key. Public-key disclosure is not itself a cryptographic vulnerability; the weak modulus is what made private-key recovery possible.
- **Likely hybrid encryption:** artifact names and successful recovery are consistent with RSA protecting a symmetric encryption key. The precise AES mode, IV, padding and ransomware implementation were not independently inspected.

## Methodology

The public modulus was factored using FactorDB. I used Bash variables and Python's arbitrary-precision integers for calculations that exceed Bash's native integer range.

```text
n = p × q
φ(n) = (p − 1)(q − 1)
d = e⁻¹ mod φ(n)
m = cᵈ mod n
```

The final equation describes raw RSA modular decryption of the encrypted symmetric-key artifact. The recovered integer was converted to a 16-byte hexadecimal value. The recovery interface accepted the decimal private exponent, not the AES hexadecimal value.

See [generic RSA calculation example](scripts/rsa_key_recovery.py) for a toy-number demonstration of the same mathematics, rather than the challenge solution.

## Evidence register

| ID | Screenshot | Observation |
| --- | --- | --- |
| E01 / E03 | [Artifact discovery and RSA recovery](evidence/03-rsa-private-key-recovery.png) | Terminal records artifact discovery, RSA calculations and candidate AES key recovery. |
| E02 | [FactorDB](evidence/02-factordb-prime-factorization.png) | Fully factored status and two factor entries. |
| E04 | [Recovery confirmation](evidence/04-ransomware-decryption-success.png) | Lab application reports successful file decryption. |

### E02 — RSA modulus factorization

![FactorDB fully factored result with challenge-specific values redacted](evidence/02-factordb-prime-factorization.png)

*FactorDB returned FF (fully factored). The modulus, factors and database identifier are redacted.*

### E01 / E03 — Artifact discovery and private exponent reconstruction

![Terminal commands showing temporary artifact discovery and RSA calculations](evidence/03-rsa-private-key-recovery.png)

*Bash and Python commands show the reconstruction workflow. Challenge-specific inputs and outputs are redacted.*

### E04 — Successful ransomware recovery

![Ransomware lab success dialog stating files decrypted successfully](evidence/04-ransomware-decryption-success.png)

*The application reported successful file decryption after submission of the recovered private exponent.*

The three redacted publication copies combine E01 and E03 in one terminal screenshot. Exact challenge secrets and final flag are excluded from the public report. File-by-file hash comparison, final flag submission and malware source-code review are not documented by the supplied evidence.

## Incident-response relevance

In a real incident, isolate impacted hosts, preserve volatile evidence where appropriate, collect ransom notes and encrypted artifacts, record hashes and timestamps, and investigate initial access and persistence. Evaluate known decryptors or cryptographic flaws on copies of affected files before recovery. Restore from trusted backups when possible and validate recovered data. Do not assume successful decryption proves eradication.

## Defensive recommendations

- Use vetted cryptographic libraries, adequately sized RSA keys and secure random prime generation when RSA is appropriate.
- Use established authenticated encryption and secure key-wrapping schemes; avoid custom raw RSA encryption.
- Prevent unnecessary debug output and restrict sensitive temporary artifacts.
- Maintain tested offline or immutable backups, endpoint monitoring, and a documented ransomware response plan.

## Tools and skills

Ubuntu · Bash · Python 3 · FactorDB · xxd · RSA fundamentals · modular arithmetic · cryptographic weakness analysis · incident recovery · evidence documentation

## Conclusion

The lab demonstrates that a failure in asymmetric key generation can compromise an otherwise strong hybrid-encryption design. The application confirmed successful decryption after the recovered RSA private exponent was supplied. No ransom payment was needed in the exercise.
