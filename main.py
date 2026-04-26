from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel
import hashlib
import time
import threading
from typing import Optional

app = FastAPI()

store = {}
lock = threading.Lock()


class PaymentRequest(BaseModel):
    amount: int
    currency: str


def hash_request(data: dict):
    return hashlib.sha256(str(data).encode()).hexdigest()


@app.post("/process-payment")
def process_payment(
    payment: PaymentRequest,
    response: Response,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key")
):

    if not idempotency_key:
        raise HTTPException(status_code=400, detail="Missing Idempotency-Key header")

    request_hash = hash_request(payment.dict())

    with lock:
        if idempotency_key in store:
            record = store[idempotency_key]

            if record["hash"] != request_hash:
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key already used for a different request body."
                )

            # If still processing → wait
            if record["status"] == "PROCESSING":
                event = record["event"]
            else:
                response.headers["X-Cache-Hit"] = "true"
                return record["response"]
        else:
            # First request
            event = threading.Event()

            store[idempotency_key] = {
                "status": "PROCESSING",
                "hash": request_hash,
                "response": None,
                "event": event
            }

            is_first = True

    # If not first → wait
    if "is_first" not in locals():
        event.wait()
        response.headers["X-Cache-Hit"] = "true"
        return store[idempotency_key]["response"]

    # Process payment
    time.sleep(2)

    result = {
        "message": f"Charged {payment.amount} {payment.currency}",
        "timestamp": time.time()
    }

    with lock:
        record = store[idempotency_key]
        record["status"] = "COMPLETED"
        record["response"] = result
        record["event"].set()

    return result