# NEXUS-SLM
The Sub-50ms Deterministic Merchant Sidecar for Agentic Commerce

1. Executive Summary & The B2B Trust Gap
As agent-to-agent commerce (AP2, NPCI's Unified Autonomous Payments, x402) scales, merchant systems face a critical operational risk: The AI Trust Gap. Deploying frontier cloud LLMs (like GPT-4 or Claude) for automated B2B sales and payment execution exposes enterprises to catastrophic liabilities:
* Cost & Latency: Cloud API roundtrips take 1-3 seconds and charge per token, destroying unit economics on high-frequency, low-value transactions.
* Non-Determinism & Hallucinations: Unbounded models are vulnerable to prompt injection attacks, prone to arithmetic errors, and capable of offering unauthorized 99% discounts.
* Schema Fragility: Malformed JSON outputs routinely crash downstream financial APIs (such as Razorpay).

Nexus-SLM solves this by establishing a zero-trust, defense-in-depth architecture. It decouples semantic intent evaluation (handled by a local Small Language Model) from financial execution (enforced by a deterministic, zero-latency Python Invariant Guard).

2. Core Architecture & Defense-in-Depth

[Buyer Agent Request] 
         |
         v
 --------------------------
 |   Nexus-SLM Engine   | --> Parses intent & outputs structured JSON
 --------------------------
         |
         v
 --------------------------
 |   Invariant Guard    | --> Enforces Python math, margin floors, & stock limits
 --------------------------
         |--- (BLOCKED)  --> Rejects transaction, halts gateway, logs audit trail
         |--- (APPROVED) --> Triggers Razorpay Test-Mode Payment Link API

The Three Pillars of Protection:
1. The Bounding Box (Pydantic Schema Contracts): Strict data schemas enforce rigid output boundaries. The system mathematically prevents malformed payloads or unapproved data fields from reaching payment gateways.
2. The Security Bouncer (The Python Invariant Guard): Sitting invisibly between the AI decision layer and the payment API, this deterministic module independently validates three immutable rules:
   * Stock Availability Check: Rejects orders exceeding live inventory levels.
   * Margin Floor Enforcement: Blocks any unit price falling below 85% of the active catalog list price (15% maximum allowable discount).
   * Arithmetic Verification: Recalculates total order sums (quantity * unit_price) to eliminate model hallucination mismatches.
3. The Automated Settlement Loop: Upon receiving a verified APPROVED status, the system securely invokes the Razorpay SDK to generate a compliant payment authorization link.

3. Technology Stack
* AI & Validation: Python, Hugging Face transformers, Pydantic data models
* Backend & API: FastAPI (Asynchronous Python web framework)
* Payment Gateway: Razorpay Python SDK (Test Mode Integration)
* Frontend Dashboard: Embedded responsive HTML5/CSS3 Single Page Application with interactive scenario testing presets

4. Project Repository Structure
NEXUS-SLM/
│
├── adapters/
│   └── razorpay_client.py     # Razorpay API integration & fallback simulation
├── data/
│   └── merchant_catalog.json  # Ground-truth inventory ledger (SKUs, pricing, stock)
├── engine/
│   ├── guard.py               # Deterministic financial invariant security bouncer
│   └── schema.py              # Strict Pydantic negotiation data contracts
├── app.py                     # FastAPI web server & interactive testing dashboard
├── requirements.txt           # Python package dependency manifest
└── README.md                  # Project technical documentation

5. Getting Started & Installation Guide

Prerequisites:
* Python 3.10 or higher installed on your local machine or cloud environment.

Step 1: Clone and Navigate
Clone the repository and move into the project directory:
cd NEXUS-SLM

Step 2: Install Dependencies
Install all required packages using the dependency manifest:
pip install -r requirements.txt

Step 3: Run the FastAPI Server
Launch the backend server with Uvicorn:
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

Step 4: Access the Dashboard
Open your web browser and navigate to:
http://localhost:8000

6. Interactive Testing Scenarios
The embedded web dashboard features quick-test buttons allowing evaluators to instantly verify both success and failure paths:

* Valid Standard Order (Accept): Evaluates a standard corporate purchase request within allowable volume thresholds. Passes all security checks, displays an approved status badge, and generates a live Razorpay test payment link.
* Stock Deficit (Guard Block): Simulates an aggressive wholesale demand spike exceeding available catalog inventory. The Invariant Guard intercepts the failure, flags a stock deficit violation, halts execution, and prevents payment generation.
* Margin Violation (Guard Block): Simulates a prompt injection or unauthorized discount attempt trying to breach pricing floors. The Invariant Guard catches the breach, rejects the proposal, and logs a compliance audit record.