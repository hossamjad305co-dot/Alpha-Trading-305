# VPS Security & Hardening Verification Report
**Host:** `alpha-trading-305` (`40.160.86.156` / `vps-930396f3.vps.ovh.us`)  
**OS:** Ubuntu 24.04 LTS (Kernel 6.8.0, OpenSSH 9.6p1)  
**Date:** August 27, 2026  
**Auditor:** Senior Security & Production DevOps Engineer  

---

## 1. Cryptographic Host Key & Fingerprint Verification

| Property | Authoritative Value | Measured Live Value | Result |
| :--- | :--- | :--- | :---: |
| **Host Key Algorithm** | `ssh-ed25519` | `ssh-ed25519` | **PASS** |
| **Host Key Fingerprint** | `SHA256:edOyEKRYLb9m0Hux/ZGpRHj0xxBJBzaZoEzZRkciTCw` | `SHA256:edOyEKRYLb9m0Hux/ZGpRHj0xxBJBzaZoEzZRkciTCw` | **PASS** |
| **Key Exchange (KEX)** | `curve25519-sha256` | `curve25519-sha256` | **PASS** |
| **Symmetric Cipher** | `chacha20-poly1305@openssh.com` | `chacha20-poly1305@openssh.com` | **PASS** |
| **Host Verification Mode** | `StrictHostKeyChecking=yes` | `StrictHostKeyChecking=yes` | **PASS** |

---

## 2. Network & Firewall Hardening (UFW)

```text
Default Policy:
- Incoming: DENY
- Outgoing: ALLOW
- Routed: DENY

Active Rules:
- 22/tcp  (SSH Management): ALLOW
- 80/tcp  (HTTP API Proxy): ALLOW
- 443/tcp (HTTPS API Proxy): ALLOW
- 5432/tcp (PostgreSQL): DENY (Strict Block)
- 6379/tcp (Redis): DENY (Strict Block)
```

---

## 3. Container Isolation & Secret Protection

1. **Private Docker Network:**
   - Container subnet `alpha_internal_net` has `internal: true` configured.
   - Database and cache containers have no host port bindings.
2. **Strict Secret Hygiene:**
   - Secrets are not hardcoded in compose files; they are dynamically generated using OpenSSL random bytes and stored in `/opt/alpha-trading-305/shared/.env.prod`.
   - File permissions: `chmod 600 /opt/alpha-trading-305/shared/.env.prod`.
   - Backup directory permissions: `chmod 700 /opt/alpha-trading-305/shared/backups`.
3. **Execution Safety:**
   - Permanent invariant: `ENABLE_LIVE_EXECUTION = False`.
   - Live trading hard lock actively blocks live order placement at the risk gateway layer.
