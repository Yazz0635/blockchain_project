import numpy as np
import pickle
from web3 import Web3

# Load model
with open("fraud_model.pkl", "rb") as f:
    model = pickle.load(f)

# Connect to Ethereum (Sepolia / Mainnet via Infura)
infura_url = "https://mainnet.infura.io/v3/4ac21238bec34995a7962b7954f8ff74"
w3 = Web3(Web3.HTTPProvider(infura_url))

if w3.is_connected():
    print("✅ Connected to Ethereum")
else:
    print("❌ Connection failed")
    exit()

# Number of features model was trained on (from Elliptic dataset)
N_FEATURES = 166  

latest = w3.eth.get_block("latest", full_transactions=True)
print(f"🔎 Checking block: {latest.number}, with {len(latest.transactions)} transactions")

for tx in latest.transactions[:5]:  # just check first 5 transactions
    # Extract some basic Ethereum stats
    val = float(tx["value"])
    gas = float(tx["gas"])
    gas_price = float(tx["gasPrice"])
    nonce = float(tx["nonce"])
    input_len = len(tx["input"])

    # Align to training format → fill vector with zeros
    features = np.zeros((1, N_FEATURES))

    # Insert our 5 ETH-specific features into first slots
    features[0, 0:5] = [val, gas, gas_price, nonce, input_len]

    # Predict
    pred = model.predict(features)[0]
    label = "🚨 FRAUD" if pred == 1 else "✅ Legit"
    print(f"Tx {tx['hash'].hex()} -> {label}")

