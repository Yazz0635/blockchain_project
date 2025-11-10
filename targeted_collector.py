import requests
import pandas as pd
from tqdm import tqdm
import time
import json

# --- SETUP: Paste your NEWEST Alchemy HTTPS URL here ---
ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/hzkeNen9RG9Rmgzh8QJqJ"

# --- (Other functions are the same) ---
def extract_features_from_transfer(transfer, tx_receipt):
    try:
        value = int(transfer['rawContract']['value'], 16) / 1e18 if transfer.get('rawContract', {}).get('value') else 0
        gas_used = int(tx_receipt['gasUsed'], 16)
        gas_price = int(tx_receipt['effectiveGasPrice'], 16)
        fee = (gas_used * gas_price) / 1e18
        return {
            'blockNum': int(transfer['blockNum'], 16),'from_address': transfer['from'],'to_address': transfer['to'],
            'value_ether': value,'asset': transfer['asset'],'fee_ether': fee,
        }
    except (TypeError, KeyError, ValueError, AttributeError):
        return None

def get_transaction_receipt(tx_hash):
    payload = {
        "jsonrpc": "2.0", "id": 1, "method": "eth_getTransactionReceipt", "params": [tx_hash]
    }
    headers = {"accept": "application/json", "content-type": "application/json"}
    try:
        response = requests.post(ALCHEMY_URL, json=payload, headers=headers)
        response.raise_for_status()
        try:
            data = response.json()
            return data.get('result')
        except json.JSONDecodeError:
            return None
    except requests.exceptions.RequestException:
        return None

# --- Main function with the DEBUGGING CHANGE ---
def fetch_history(addresses, label):
    all_tx_features = []
    
    for address in tqdm(addresses, desc=f"Processing {label} addresses"):
        payload = {
            "jsonrpc": "2.0", "id": 1, "method": "alchemy_getAssetTransfers",
            "params": [{
                "fromAddress": address,
                "category": ["external", "internal", "erc20"],
                "withMetadata": False,
                "maxCount": "0x64"
            }]
        }
        headers = {"accept": "application/json", "content-type": "application/json"}

        try:
            response = requests.post(ALCHEMY_URL, json=payload, headers=headers)
            response.raise_for_status()
            
            try:
                data = response.json()
            except json.JSONDecodeError:
                continue 

            if 'result' in data and data['result']['transfers']:
                for tx in data['result']['transfers']:
                    time.sleep(0.1) 
                    receipt = get_transaction_receipt(tx['hash'])
                    if receipt:
                        features = extract_features_from_transfer(tx, receipt)
                        if features:
                            features['class'] = 1 if label == "ILLICIT" else 0
                            all_tx_features.append(features)
            time.sleep(0.2) 
        except Exception as e:
            # ***************************************************************
            # THIS IS THE NEW LINE THAT WILL TELL US THE PROBLEM
            print(f"\n!!! An error occurred while processing address {address}: {e}\n")
            # ***************************************************************
            pass
            
    return all_tx_features

def main():
    print("🚀 Starting targeted data collection (DEBUGGER VERSION)...")
    
    with open("illicit_addresses.txt") as f:
        illicit_addresses = [line.strip() for line in f if line.strip()]
    with open("licit_addresses.txt") as f:
        licit_addresses = [line.strip() for line in f if line.strip()]
        
    illicit_txs = fetch_history(illicit_addresses, "ILLICIT")
    licit_txs = fetch_history(licit_addresses, "LICIT")
    
    all_transactions = licit_txs + illicit_txs
    if all_transactions:
        df = pd.DataFrame(all_transactions)
        df.to_csv("labeled_ethereum_data.csv", index=False)
        print(f"\n✅ Success! Saved {len(all_transactions)} labeled transactions to 'labeled_ethereum_data.csv'")
        print(f"   ({len(illicit_txs)} illicit, {len(licit_txs)} licit)")
    else:
        print("\n❌ No transactions were collected. Please check the error messages above.")

if __name__ == "__main__":
    main()