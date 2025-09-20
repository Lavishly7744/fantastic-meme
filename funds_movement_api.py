from flask import Flask, request, jsonify
import json
import os
import datetime
import uuid
from decimal import Decimal, ROUND_HALF_UP
import fcntl
from flask_cors import CORS

app = Flask(__name__)
# Restrict CORS to dashboard origin only for security
CORS(app, origins=["http://localhost:5000", "https://*.replit.dev"])

API_SECRET = os.environ.get('FUNDS_API_SECRET', 'dev-secret-key-change-in-production')

def require_auth(f):
    """Decorator to require API authentication"""
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if auth_header != f'Bearer {API_SECRET}':
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

def load_cards():
    """Load card data for fund transfers with file locking"""
    if os.path.exists("amex_cards.json"):
        with open("amex_cards.json", "r") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_SH)  # Shared lock for reading
            return json.load(f)
    return []

def save_cards(cards):
    """Save updated card data with atomic write and file locking"""
    temp_file = "amex_cards.json.tmp"
    with open(temp_file, "w") as f:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)  # Exclusive lock for writing
        json.dump(cards, f, indent=2)
    os.rename(temp_file, "amex_cards.json")  # Atomic rename

def load_transfers():
    """Load transfer history"""
    if os.path.exists("fund_transfers.json"):
        with open("fund_transfers.json", "r") as f:
            return json.load(f)
    return []

def save_transfer(transfer_record):
    """Save transfer record"""
    transfers = load_transfers()
    transfers.append(transfer_record)
    with open("fund_transfers.json", "w") as f:
        json.dump(transfers, f, indent=2)

def find_card_by_pan(cards, pan):
    """Find card by PAN (ensure uniqueness)"""
    matches = [(i, card) for i, card in enumerate(cards) if card.get("pan") == pan]
    if not matches:
        return None, None
    if len(matches) > 1:
        raise ValueError(f"Duplicate PAN found: {pan}. Data integrity violation.")
    return matches[0]

def get_numeric_balance(balance):
    """Convert balance to numeric value, handling 'Unlimited' case"""
    if balance == "Unlimited":
        return Decimal('inf')
    return Decimal(str(balance))

def format_balance(balance):
    """Format balance for storage (keep 'Unlimited' as string, numbers as Decimal)"""
    if balance == Decimal('inf'):
        return "Unlimited"
    return float(balance.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

@app.route('/transfer', methods=['POST'])
@require_auth
def transfer_funds():
    """Transfer funds between accounts"""
    data = request.get_json()
    
    from_pan = data.get("from_pan")
    to_pan = data.get("to_pan")
    try:
        amount = Decimal(str(data.get("amount", 0)))
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid amount format"}), 400
    
    if amount <= 0:
        return jsonify({"error": "Amount must be greater than 0"}), 400
    description = data.get("description", "Internal fund transfer")
    
    # Validation
    if not from_pan or not to_pan or amount <= 0:
        return jsonify({"error": "Invalid transfer parameters"}), 400
    
    if from_pan == to_pan:
        return jsonify({"error": "Cannot transfer to the same account"}), 400
    
    # Load cards
    cards = load_cards()
    
    # Find source and destination cards
    from_index, from_card = find_card_by_pan(cards, from_pan)
    to_index, to_card = find_card_by_pan(cards, to_pan)
    
    if not from_card:
        return jsonify({"error": "Source account not found"}), 404
    
    if not to_card:
        return jsonify({"error": "Destination account not found"}), 404
    
    # Check source account status
    if from_card.get("status") != "ACTIVE":
        return jsonify({"error": "Source account is not active"}), 400
    
    if to_card.get("status") != "ACTIVE":
        return jsonify({"error": "Destination account is not active"}), 400
    
    # Get balances
    from_balance = get_numeric_balance(from_card.get("balance"))
    to_balance = get_numeric_balance(to_card.get("balance"))
    
    # Check if source has sufficient funds (unless unlimited)
    if from_balance != float('inf') and from_balance < amount:
        return jsonify({
            "error": "Insufficient funds in source account",
            "available_balance": from_balance
        }), 400
    
    # Perform transfer
    transfer_id = str(uuid.uuid4())
    
    # Update source balance (only if not unlimited)
    if from_balance != float('inf'):
        cards[from_index]["balance"] = format_balance(from_balance - amount)
    
    # Update destination balance (only if not unlimited)
    if to_balance != float('inf'):
        cards[to_index]["balance"] = format_balance(to_balance + amount)
    
    # Save updated cards
    save_cards(cards)
    
    # Create transfer record
    transfer_record = {
        "transfer_id": transfer_id,
        "from_pan": from_pan[-4:].rjust(len(from_pan), '*'),  # Mask PAN for logging
        "to_pan": to_pan[-4:].rjust(len(to_pan), '*'),
        "from_cardholder": from_card.get("cardholder"),
        "to_cardholder": to_card.get("cardholder"),
        "amount": float(amount),  # Convert Decimal to float for JSON
        "description": description,
        "timestamp": datetime.datetime.now().isoformat(),
        "status": "COMPLETED"
    }
    
    # Save transfer record
    save_transfer(transfer_record)
    
    return jsonify({
        "transfer_id": transfer_id,
        "status": "COMPLETED",
        "message": "Transfer completed successfully",
        "from_balance": format_balance(get_numeric_balance(cards[from_index]["balance"])),
        "to_balance": format_balance(get_numeric_balance(cards[to_index]["balance"]))
    })

@app.route('/add_funds', methods=['POST'])
@require_auth
def add_funds():
    """Add funds to an account (system credit)"""
    data = request.get_json()
    
    pan = data.get("pan")
    try:
        amount = Decimal(str(data.get("amount", 0)))
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid amount format"}), 400
    
    if amount <= 0:
        return jsonify({"error": "Amount must be greater than 0"}), 400
    description = data.get("description", "System fund addition")
    
    if not pan or amount <= 0:
        return jsonify({"error": "Invalid parameters"}), 400
    
    cards = load_cards()
    card_index, card = find_card_by_pan(cards, pan)
    
    if not card:
        return jsonify({"error": "Account not found"}), 404
    
    if card.get("status") != "ACTIVE":
        return jsonify({"error": "Account is not active"}), 400
    
    current_balance = get_numeric_balance(card.get("balance"))
    
    # Add funds (only if not unlimited)
    if current_balance != float('inf'):
        cards[card_index]["balance"] = format_balance(current_balance + amount)
        save_cards(cards)
    
    # Create transfer record
    transfer_id = str(uuid.uuid4())
    transfer_record = {
        "transfer_id": transfer_id,
        "from_pan": "SYSTEM",
        "to_pan": pan[-4:].rjust(len(pan), '*'),
        "from_cardholder": "System",
        "to_cardholder": card.get("cardholder"),
        "amount": float(amount),  # Convert Decimal to float for JSON
        "description": description,
        "timestamp": datetime.datetime.now().isoformat(),
        "status": "COMPLETED"
    }
    
    save_transfer(transfer_record)
    
    return jsonify({
        "transfer_id": transfer_id,
        "status": "COMPLETED", 
        "message": "Funds added successfully",
        "new_balance": format_balance(get_numeric_balance(cards[card_index]["balance"]))
    })

@app.route('/transfer_history', methods=['GET'])
def transfer_history():
    """Get transfer history"""
    transfers = load_transfers()
    return jsonify(transfers)

@app.route('/account_balance/<pan>', methods=['GET'])
def get_account_balance(pan):
    """Get account balance by PAN"""
    cards = load_cards()
    _, card = find_card_by_pan(cards, pan)
    
    if not card:
        return jsonify({"error": "Account not found"}), 404
    
    return jsonify({
        "pan": pan[-4:].rjust(len(pan), '*'),
        "cardholder": card.get("cardholder"),
        "balance": card.get("balance"),
        "status": card.get("status")
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)