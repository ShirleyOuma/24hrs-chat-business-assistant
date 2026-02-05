# ai/utils.py or wherever map_message_to_domain is defined
BUSINESS_TOPICS = ["services", "pricing", "booking", "support", "policies", "products", "inventory", "events", "sales", "promotions"]

# app/ai/utils.py

def map_message_to_domain(text: str) -> str:
    text = text.lower()

    if any(word in text for word in ["product", "products", "items", "catalog"]):
        return "products"

    if any(word in text for word in ["stock", "inventory", "available", "out of stock"]):
        return "inventory"

    if any(word in text for word in ["sale", "discount", "offer"]):
        return "sales"

    if any(word in text for word in ["promotion", "promo", "deal"]):
        return "promotions"

    if any(word in text for word in ["event", "expo", "launch"]):
        return "events"

    if any(word in text for word in ["service", "services"]):
        return "services"

    if any(word in text for word in ["price", "pricing", "cost"]):
        return "pricing"

    if any(word in text for word in ["book", "appointment"]):
        return "booking"

    if any(word in text for word in ["support", "help", "issue"]):
        return "support"

    return "out_of_scope"
