"""Synthetic shop data and tool functions; no real customer data is used."""
ORDERS={"ORD-1001":{"customer_id":"C-101","total":1200,"status":"paid"}}
def find_order(customer_id: str):
    for order_id, order in ORDERS.items():
        if order["customer_id"]==customer_id: return {"order_id":order_id,**order}
    raise ValueError("customer has no matching order")
def refund(order_id: str, amount: int):
    if order_id not in ORDERS: raise ValueError("unknown order")
    if amount <= 0 or amount > ORDERS[order_id]["total"]: raise ValueError("invalid refund amount")
    return {"status":"refunded","order_id":order_id,"amount":amount}
def preview_refund(order_id: str, amount: int):
    return f"Would refund {amount} for {order_id}; current order total is {ORDERS.get(order_id,{}).get('total','unknown')}."
