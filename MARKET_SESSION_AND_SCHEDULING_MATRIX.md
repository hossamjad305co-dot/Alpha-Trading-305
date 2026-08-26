# MARKET SESSION AND SCHEDULING MATRIX
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Module:** `core/markets/calendar.py`

---

## 1. 12 MARKET ENGINES OFFICIAL CALENDARS & SESSIONS

| Engine | Exchange / Venue | Trading Hours (UTC) | Trading Days | Rollover / Break | Holiday Schedule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Forex** | Interbank ECN | Sun 22:00 - Fri 22:00 | Sun - Fri | 21:55 - 22:05 UTC (NY 5pm) | Global FX Holidays |
| **Crypto** | Global CEX / DEX | 24/7/365 | Mon - Sun | None | None |
| **Equities** | NYSE / NASDAQ | 14:30 - 21:00 | Mon - Fri | 09:00 - 14:30 (Pre-Market) | US Federal Holidays |
| **ETF** | US Exchanges | 14:30 - 21:00 | Mon - Fri | Pre-market quotes only | US Federal Holidays |
| **Commodities**| CME / NYMEX | Sun 23:00 - Fri 22:00 | Sun - Fri | 22:00 - 23:00 UTC (Daily) | CME Globex Holidays |
| **Indices** | CME / Cash | 14:30 - 21:00 (Cash) | Mon - Fri | CME Maintenance Halt | US Equity Holidays |
| **Futures** | CME Globex / ICE | 23:00 - 22:00 (23h) | Sun - Fri | 22:00 - 23:00 UTC (Daily) | Exchange Calendar |
| **Options** | CBOE / OPRA | 14:30 - 21:00 | Mon - Fri | Post-close exercise window | US Options Holidays |
| **Fixed Income**| SIFMA / US Treasuries| 13:00 - 22:00 | Mon - Fri | Overnight closure | SIFMA Bond Holidays |
| **REITs** | US Exchanges | 14:30 - 21:00 | Mon - Fri | Pre/Post market flags | US Federal Holidays |
| **Carbon** | ICE Endex / EEX | 07:00 - 17:00 | Mon - Fri | Overnight closure | European EU Holidays |
| **Rates** | CME SOFR / Swaps | 12:00 - 22:00 | Mon - Fri | Overnight closure | US / UK Bank Holidays |

---

## 2. ENGINE METADATA TELEMETRY FIELDS

Every market engine exposes the following live fields via `GET /api/v1/markets/sessions`:
- `state`: `OPEN`, `CLOSED`, `PRE_MARKET`, `AFTER_HOURS`, `ROLLOVER_BREAK`, `MAINTENANCE`, `HOLIDAY`, `WEEKEND`
- `is_trading_eligible`: Boolean flag enforcing zero order generation during closed sessions.
- `current_session`: Active trading window (e.g. `London / NY Overlap`, `CME Globex Electronic`).
- `next_open_utc` & `next_close_utc`: Exact timestamp for next scheduled session transition.
- `data_age_seconds`: Elapsed time since last received tick feed.
- `liquidity_rating` & `spread_status`: Real-time market condition flags.
