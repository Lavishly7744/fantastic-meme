from flask import Flask, request, jsonify
import random
import string
import time
import json
import os

app = Flask(__name__)

def load_cards():
    """Load card data for authorization"""
    if os.path.exists("amex_cards.json"):
        with open("amex_cards.json", "r") as f:
            return json.load(f)
    return []

def save_cards(cards):
    """Save updated card data"""
    with open("amex_cards.json", "w") as f:
        json.dump(cards, f, indent=2)

def generate_auth_code():
    return ''.join(random.choices(string.digits, k=6))

def generate_rrn():
    return ''.join(random.choices(string.digits, k=12))

def find_card(cards, pan, cvv, expiry):
    """Find and validate card"""
    for card in cards:
        if card.get("pan") == pan and card.get("cvv") == cvv and card.get("expiry") == expiry:
            return card
    return None

@app.route("/charge", methods=["POST"])
def charge():
    data = request.get_json()

    pan = data.get("pan")
    expiry = data.get("expiry")
    cvv = data.get("cvv")
    address = data.get("address", {})
    amount = float(data.get("amount", 0.0))

    # Basic validation
    if not (pan and expiry and cvv and address):
        return jsonify({"error": "Invalid card details."}), 400

    # Load card database and find card
    cards = load_cards()
    card = find_card(cards, pan, cvv, expiry)
    
    if not card:
        return jsonify({
            "approved": False,
            "response_code": "05",  # Do not honor
            "message": "Card not found or invalid details"
        }), 200

    # Check card status
    if card.get("status") != "ACTIVE":
        return jsonify({
            "approved": False,
            "response_code": "04",  # Pick up card
            "message": "Card not active"
        }), 200

    # Check balance
    balance = card.get("balance")
    if balance != "Unlimited":
        if float(balance) < amount:
            return jsonify({
                "approved": False,
                "response_code": "51",  # Insufficient funds
                "message": "Insufficient funds"
            }), 200
        
        # Deduct amount from balance
        card["balance"] = float(balance) - amount
        save_cards(cards)

    # Simulate AVS match
    avs_result = "Y"  # Full address + zip match

    response = {
        "approved": True,
        "auth_code": generate_auth_code(),
        "acquirer_id": "40000001",
        "issuer_id": "30000001",
        "merchant_category_code": "5311",  # Retail stores
        "retrieval_reference_number": generate_rrn(),
        "response_code": "00",  # Approved
        "avs_result": avs_result,
        "cvv_result": "M",  # CVV Match
        "amount_authorized": amount,
        "currency": "USD",
        "card_type": "AMEX",
        "eci": "05",  # Frictionless 3DS
        "timestamp": int(time.time()),
        "message": "Approved"
    }

    return jsonify(response), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5100)


