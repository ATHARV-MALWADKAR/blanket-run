# Blanket Run 🧣

**Turning donated blankets and jackets into coordinated, race-condition-proof winter deliveries.**

Built by **Team Prompters** for **Winter Hacks 2026 (Bharat Builds Tour)** using **AWS Amplify, API Gateway, Python Lambda, and Amazon DynamoDB**.

## The Problem
During winter cold waves, donation drives often lose track of what's available where—resulting in flooded shelters, missed night shelters, and volunteers accidentally claiming the same pickup twice.

## What Blanket Run Does
- **Collection Points:** Live inventory tracking for donated blankets and jackets at local drop-off depots.
- **Shelters:** Real-time need counts and urgency levels (`LOW` / `MEDIUM` / `HIGH`).
- **Atomic Volunteer Claiming:** Uses **DynamoDB Conditional Updates (`ConditionExpression`)** so that if two volunteers click "Claim" on the same bundle at the exact same second, only one succeeds (`200 OK`) and the other gets a clean `409 Conflict`—keeping stock accurate without duplicate trips.
- **Mid-Route Updates:** Reflects shelter need changes dynamically so volunteers stay aligned with the highest-urgency needs.
