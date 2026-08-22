import json

with open("data/raw_products.json", "r") as f:
    raw_data = json.load(f)

catalog = {}
INR_RATE = 85.0

for p in raw_data.get("products", []):
    category = p.get("category", "")
    if category in ["laptops", "smartphones", "tablets", "mobile-accessories"]:
        prod_id = str(p.get("id", "0"))
        sku_id = p.get("sku", "SKU_" + prod_id)
        list_price_inr = round(p.get("price", 0) * INR_RATE, 2)
        cost_price_inr = round(list_price_inr * 0.75, 2)
        
        catalog[sku_id] = {
            "name": p.get("title", "Unknown"),
            "category": category,
            "brand": p.get("brand", "Generic"),
            "cost_price": cost_price_inr,
            "list_price": list_price_inr,
            "min_margin_pct": 0.15,
            "stock_available": p.get("stock", 50)
        }

with open("data/merchant_catalog.json", "w") as f:
    json.dump(catalog, f, indent=2)

print(f"✅ Success: Processed {len(catalog)} tech SKUs into data/merchant_catalog.json")
