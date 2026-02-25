# Time-Synced Visual Validation System

Prototype for high-throughput batch validation (Nashik Kumbh 2027).

## Problem

Design a system that:

- Validates 1M+ users
- Requires no QR scanning
- Works offline
- Tolerates ±60s clock drift
- Prevents screenshot / replay attacks
- Allows <1 second visual verification per batch

---

## Core Idea

Each device generates the same visual signal every second using a deterministic function:

frame = HMAC(secret_seed, slot_id || corrected_time)

Where:

- slot_id → Assigned dip slot (e.g., 04:40–05:05)
- corrected_time → device_time + time_offset
- secret_seed → Shared daily/venue secret

The hash output determines:
- Full-screen background color
- 3×3 pattern grid

All synced devices in the same slot show identical visuals at the same second.

---

## Clock Drift Handling

corrected_time = device_time + time_offset

- Drift up to ±60 seconds is tolerated.
- If drift exceeds threshold → UNSYNCED state.
- In production, time_offset would come from a local signed time beacon.

No real-time server validation is required.

---

## Replay Protection

- Signal changes every second.
- Old screenshots become invalid immediately.
- Videos fail because only the current second is valid.

---

## Why It Scales

- Stateless per device
- No per-user verification
- O(1) computation
- Fully offline operation

Designed for 1M+ concurrent users.

---

## Run Locally

Install dependencies:

pip install streamlit

Run:

streamlit run app.py

---

## Scope

This prototype demonstrates:

- Deterministic visual signal logic
- Drift tolerance
- Batch visual validation

It does not include production infrastructure (slot backend, key rotation, beacon hardware).
