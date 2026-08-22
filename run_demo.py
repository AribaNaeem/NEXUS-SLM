import json
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'adapters')))

from slm_inference import load_slm_engine, format_prompt
from schema import NegotiationResponse
from guard import validate_financials
from razorpay_client import create_test_payment_link

if __name__ == "__main__":
    print("Initializing Nexus-SLM Autonomous Merchant Engine...")
    
    model = load_slm_engine()
    
    catalog_path = "data/merchant_catalog.json"
    if not os.path.exists(catalog_path):
        print(f"Error: Catalog not found at {catalog_path}. Run build_catalog.py first.")
        sys.exit(1)
        
    with open(catalog_path, "r") as f:
        catalog = json.load(f)
        
    sample_sku = list(catalog.keys())[0]
    sample_item = catalog[sample_sku]
    
    test_request = f"I want to buy 5 units of {sample_item['name']} ({sample_sku}). My budget is ₹{sample_item['list_price']} per unit."
    print(f"\nIncoming Request: {test_request}")
    
    prompt = format_prompt(test_request, [{"sku": sample_sku, **sample_item}])
    result_str = model(prompt, NegotiationResponse, max_new_tokens=512)
    
    ai_decision = json.loads(result_str)
    print("\n[Stage 1] Raw SLM Proposal:")
    print(json.dumps(ai_decision, indent=2))
    
    print("\n[Stage 2] Financial Invariant Guard Check:")
    audit_log = validate_financials(ai_decision, catalog_path)
    print(json.dumps(audit_log, indent=2))
    
    if audit_log["status"] in ["APPROVED", "PASSED_THROUGH_REJECTION"]:
        if audit_log["action"] == "ACCEPT":
            auth_amount = ai_decision.get("total_amount", sample_item['list_price'] * 5)
            print("\n[Stage 3] Triggering Razorpay Gateway Interface:")
            rzp_res = create_test_payment_link(auth_amount, f"Enterprise fulfillment for {sample_sku}")
            print(json.dumps(rzp_res, indent=2))
        else:
            print("\n[Stage 3] Decision evaluated as REJECT. Execution terminated cleanly.")
    else:
        print("\nSecurity Exception: Invariant violation intercepted. Action suppressed.")
    
    print("\nExecution Complete.")
