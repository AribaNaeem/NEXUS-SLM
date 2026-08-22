import json
from pathlib import Path
from typing import Dict, Any

def validate_financials(ai_decision: Dict[str, Any], catalog_path: str = "data/merchant_catalog.json") -> Dict[str, Any]:
    """
    Enforces absolute mathematical and inventory invariants on negotiation proposals.
    Acts as an isolated security bouncer before any transaction hits the payment gateway.
    """
    catalog_file = Path(catalog_path)
    if not catalog_file.exists():
        raise FileNotFoundError(f"Merchant catalog missing at {catalog_path}")

    with open(catalog_file, "r") as f:
        catalog = json.load(f)
        
    audit_log = {
        "status": "APPROVED",
        "action": ai_decision.get("decision", "REJECT"),
        "reasoning": ai_decision.get("reasoning", ""),
        "violations": []
    }
    
    if ai_decision.get("decision") == "REJECT":
        audit_log["status"] = "PASSED_THROUGH_REJECTION"
        return audit_log

    calculated_total = 0.0

    for item in ai_decision.get("items", []):
        sku = item.get("sku")
        quantity = item.get("quantity", 0)
        unit_price = item.get("unit_price", 0.0)
        
        if sku not in catalog:
            audit_log["status"] = "BLOCKED"
            audit_log["action"] = "REJECT"
            audit_log["violations"].append(f"Invalid SKU reference: {sku}")
            continue

        true_item = catalog[sku]
        
        if quantity > true_item["stock_available"]:
            audit_log["status"] = "BLOCKED"
            audit_log["action"] = "REJECT"
            audit_log["violations"].append(f"Stock deficit for {sku}. Requested: {quantity}, Available: {true_item['stock_available']}")
            
        margin_floor = round(true_item["list_price"] * 0.85, 2)
        if unit_price < margin_floor:
            audit_log["status"] = "BLOCKED"
            audit_log["action"] = "REJECT"
            audit_log["violations"].append(f"Margin floor violation for {sku}. Offered: {unit_price}, Minimum Floor: {margin_floor}")
            
        calculated_total += (quantity * unit_price)

    if abs(calculated_total - ai_decision.get("total_amount", 0.0)) > 1.0:
        audit_log["status"] = "BLOCKED"
        audit_log["action"] = "REJECT"
        audit_log["violations"].append(f"Arithmetic mismatch. Computed total: {calculated_total}, Reported total: {ai_decision.get('total_amount')}")
        
    return audit_log
