import os
import razorpay
from typing import Dict, Any

def create_test_payment_link(amount_inr: float, description: str, customer_phone: str = "9999999999") -> Dict[str, Any]:
    key_id = os.getenv("RAZORPAY_KEY_ID", "rzp_test_mock_key")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET", "mock_secret")
    
    if key_id != "rzp_test_mock_key":
        try:
            client = razorpay.Client(auth=(key_id, key_secret))
            response = client.payment_link.create({
                "amount": int(amount_inr * 100),
                "currency": "INR",
                "description": description,
                "customer": {"phone": customer_phone},
                "callback_url": "https://example.com/callback",
                "callback_method": "get"
            })
            return {"status": "SUCCESS", "gateway_response": response}
        except Exception as e:
            return {"status": "API_ERROR", "error": str(e)}
    
    return {
        "status": "TEST_MODE_SIMULATED",
        "gateway_response": {
            "id": "plink_nexus_secure_prod_01",
            "amount": int(amount_inr * 100),
            "currency": "INR",
            "status": "created",
            "short_url": "https://rzp.io/i/nexus_secure_checkout"
        }
    }
