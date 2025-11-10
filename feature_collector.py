import time
import pandas as pd
from web3 import Web3
from tqdm import tqdm # Import the progress bar library

# --- Connection ---
INFURA_URL = "https://mainnet.infura.io/v3/4ac21238bec34995a7962b7954f8ff74" 
w3 = Web3(Web3.HTTPProvider(INFURA_URL))

if not w3.is_connected():
    print("❌ Connection failed")
    exit()

print("✅ Connected to Ethereum Mainnet")

# --- (The extract_eth_features function is the same, no changes needed) ---
def extract_eth_features(tx_hash, w3_instance):
    try:
        tx = w3_instance.eth.get_transaction(tx_hash)
        receipt = w3_instance.eth.get_transaction_receipt(tx_hash)
        value_ether = w3.from_wei(tx['value'], 'ether')
        gas_price_gwei = w3.from_wei(tx['gasPrice'], 'gwei')
        gas_used = receipt['gasUsed']
        gas_limit = tx['gas']
        fee_ether = w3.from_wei(gas_used * tx['gasPrice'], 'ether')
        sender = tx['from']
        receiver = tx['to']
        sender_tx_count = w3_instance.eth.get_transaction_count(sender)
        is_receiver_contract = 0
        if receiver:
             code = w3_instance.eth.get_code(receiver)
             if code != b'':
                 is_receiver_contract = 1
        is_contract_deployment = 1 if tx['to'] is None else 0
        input_data_len = len(tx['input'])
        features = {
            'tx_hash': tx_hash, 'value_ether': float(value_ether), 'gas_price_gwei': float(gas_price_gwei),
            'gas_used': gas_used, 'gas_limit': gas_limit, 'fee_ether': float(fee_ether),
            'sender_tx_count': sender_tx_count, 'is_receiver_contract': is_receiver_contract,
            'is_contract_deployment': is_contract_deployment, 'input_data_len': input_data_len
        }
        return features
    except Exception:
        return None

def main():
    print("📡 Starting feature collection...")
    all_features = []
    
    # --- CHANGE: Let's define exactly how many blocks to get ---
    BLOCKS_TO_COLLECT = 3 # Let's start with just 3 blocks
    
    try:
        latest_block_num = w3.eth.block_number
        start_block = latest_block_num - BLOCKS_TO_COLLECT

        for block_num in range(start_block, latest_block_num + 1):
            block = w3.eth.get_block(block_num, full_transactions=False)
            
            # --- CHANGE: Wrap the transaction list with tqdm for a progress bar ---
            transactions_with_progress = tqdm(block.transactions, desc=f"Processing Block #{block_num}")
            
            for tx_hash in transactions_with_progress:
                features = extract_eth_features(tx_hash.hex(), w3)
                if features:
                    all_features.append(features)
            
            # --- CHANGE: Removed the print statement from inside the loop ---
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping collector.")
    
    finally:
        if all_features:
            df = pd.DataFrame(all_features)
            # Let's give the file a new name
            df.to_csv("ethereum_features_v2.csv", index=False)
            print(f"\n✅ Collection complete! Saved {len(all_features)} transactions to ethereum_features_v2.csv")

if __name__ == "__main__":
    main()