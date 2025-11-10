import joblib
import time
from web3 import Web3
import pandas as pd

# --- SETUP ---
ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/hzkeNen9RG9Rmgzh8QJqJ"
CONFIDENCE_THRESHOLD = 0.90 

try:
    model = joblib.load("realistic_fraud_model.pkl")
except FileNotFoundError:
    print("Error: 'realistic_fraud_model.pkl' not found. Please run the final training script.")
    exit()

w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))
if not w3.is_connected():
    print("❌ Error: Could not connect to Ethereum node.")
    exit()

print("✅ Realistic model loaded successfully.")
print(f"✅ Confidence threshold set to {CONFIDENCE_THRESHOLD*100}%.")
print("✅ Connected to Ethereum node.")

def extract_features(tx_hash, w3_instance):
    """ Extracts the necessary features from a live transaction for our realistic model. """
    try:
        tx = w3_instance.eth.get_transaction(tx_hash)
        receipt = w3_instance.eth.get_transaction_receipt(tx_hash)
        
        value_ether = w3.from_wei(tx['value'], 'ether')
        gas_used = receipt['gasUsed']
        gas_price = receipt['effectiveGasPrice']
        fee_ether = w3.from_wei(gas_used * gas_price, 'ether')
        
        features = pd.DataFrame([{
            'value_ether': float(value_ether),
            'fee_ether': float(fee_ether)
        }])
        return features
        
    except Exception:
        return None

def main():
    """ Main loop to listen for new blocks and classify their transactions. """
    print("\n📡 Starting FINAL tuned monitor (verbose)...")
    print("----------------------------------------------------------------")
    last_processed_block = w3.eth.block_number

    while True:
        try:
            latest_block = w3.eth.block_number
            if latest_block > last_processed_block:
                block = w3.eth.get_block(latest_block)
                for tx_hash in block.transactions:
                    tx_hash_hex = tx_hash.hex()
                    
                    features = extract_features(tx_hash_hex, w3)
                    
                    if features is not None:
                        prediction = model.predict(features)[0]
                        proba = model.predict_proba(features)[0]
                        confidence = proba[1]
                        
                        # --- THIS IS THE MODIFIED LOGIC ---
                        if prediction == 1 and confidence > CONFIDENCE_THRESHOLD:
                            print(f"🚨 POTENTIALLY ILLICIT | Tx: {tx_hash_hex} | Confidence: {confidence*100:.2f}%")
                        else:
                            print(f"✅ Licit | Tx: {tx_hash_hex}")

                last_processed_block = latest_block
            
            time.sleep(10)

        except KeyboardInterrupt:
            print("\n🛑 Stopping monitor.")
            break
        except Exception:
            time.sleep(15)

if __name__ == "__main__":
    main()