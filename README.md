#  Idempotency Gateway API (Pay-Once Protocol)

##  Overview

This project implements an Idempotency Layer for a payment processing system to prevent double-charging caused by network retries.

It ensures that:
- A payment request is processed exactly once
- Duplicate requests return the same stored response
- Conflicting requests with the same idempotency key are rejected
- Concurrent requests are handled safely (in-flight protection)

---

#  Architecture Diagram

Client → API (/process-payment) → Check Idempotency-Key  
│  
├── If key NOT exists → Process Payment → Store Response → Return  
├── If key exists + same body → Return cached response (X-Cache-Hit: true)  
├── If key exists + different body → 409 Conflict  
└── If processing in progress → Wait for result (in-flight handling)

---

#  Tech Stack

- Python 3.11.1
- FastAPI
- Uvicorn
- In-memory dictionary
- Threading (for concurrency control)

---

#  Setup Instructions

## 1. Clone repository
git clone <your-repo-link>
cd idempotency-gateway

## 2. Create virtual environment
python -m venv venv

### Activate (Windows)
venv\Scripts\activate

### Activate (Mac/Linux)
source venv/bin/activate

---

## 3. Install dependencies
pip install fastapi uvicorn

---

## 4. Run server
uvicorn main:app --reload

Server runs at:
http://127.0.0.1:8000

---

## 5. Swagger Docs
http://127.0.0.1:8000/docs

---

#  API Endpoints

##  POST /process-payment

### Headers
Idempotency-Key: unique-string  
Content-Type: application/json  

---

### Request Body
{
  "amount": 100,
  "currency": "GHS"
}

---

### Success Response (First Request)
{
  "message": "Charged 100 GHS",
  "timestamp": 1710000000
}

---

### Duplicate Request Response
- Returns same response instantly
- Header added:
X-Cache-Hit: true

---

### Conflict Response (Same Key, Different Body)
Status: 409 Conflict

{
  "detail": "Idempotency key already used for a different request body."
}

---

### Missing Header Response
Status: 400 Bad Request

{
  "detail": "Missing Idempotency-Key header"
}

---

#  System Behavior

## 1. First Request
- Processes payment (2 seconds delay)
- Stores response in memory

## 2. Duplicate Request
- Returns cached response instantly
- No reprocessing

## 3. Same Key + Different Body
- Rejects request with 409 Conflict

## 4. In-Flight Requests
- Second request waits for first to complete
- Both return same result
- Prevents race conditions

---

#  Design Decisions

## 1. In-Memory Store
Used Python dictionary for simplicity.
(In production: Redis or database should be used)

## 2. Request Hashing
Used SHA256 to detect different payloads under same key.

## 3. Thread Safety
Used locks/events to avoid race conditions.

---

#  Developer’s Choice Feature

##  TTL (Time-To-Live)

Each idempotency key expires after a fixed time.

### Why?
- Prevents memory leaks
- Improves scalability
- Mimics real fintech systems like Stripe

---

#  Testing Guide

## Step 1: First Request
- Takes ~2 seconds
- Processes payment

## Step 2: Duplicate Request
- Instant response
- Header: X-Cache-Hit: true

## Step 3: Conflict Test
- Same key + different body
- Returns 409 Conflict

---

#  Example curl

## First Request
curl -X POST http://127.0.0.1:8000/process-payment \
-H "Content-Type: application/json" \
-H "Idempotency-Key: abc123" \
-d '{"amount":100,"currency":"GHS"}'

---

## Duplicate Request
Run same command again

---

# 🧹 Notes

- This is a simulation only
- No real payment processing
- In production use Redis + authentication + logging

---

#  Conclusion

This project demonstrates:
- REST API design
- Idempotency handling
- Concurrency safety
- Error handling
- Backend system thinking