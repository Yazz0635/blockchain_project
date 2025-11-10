import pandas as pd
from web3 import Web3
from tqdm import tqdm
import time

# --- SETUP ---
# 1. Paste your Alchemy API URL here
ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/hzkeNen9RG9Rmgzh8QJqJ" \
""
# 2. How many blocks do you want to collect data from?
BLOCKS_TO_COLLECT = 25 # A good starting point, will yield ~5,000 transactions

w3 = Web3(Web3.HTTPProvider(ALCHEMY_URL))
if not w3.is_connected():
    print("❌ Error: Could not connect to Ethereum node.")
    exit()

print("✅ Connected to Ethereum node.")

def extract_features(tx_hash, w3_instance):
    """ Extracts the necessary features from a live transaction for our model. """
    try:
        tx = w3_instance.eth.get_transaction(tx_hash)
        receipt = w3_instance.eth.get_transaction_receipt(tx_hash)
        
        blockNum = tx['blockNumber']
        value_ether = w3.from_wei(tx['value'], 'ether')
        gas_used = receipt['gasUsed']
        gas_price = receipt['effectiveGasPrice']
        fee_ether = w3.from_wei(gas_used * gas_price, 'ether')
        
        return {
            'blockNum': blockNum,
            'from_address': tx['from'],
            'to_address': tx['to'],
            'value_ether': float(value_ether),
            'asset': 'ETH', # Assuming ETH for these simple transfers
            'fee_ether': float(fee_ether),
            'class': 0  # We assume these random transactions are Licit (Class 0)
        }
    except Exception:
        return None

def main():
    """ Main loop to collect a diverse sample of licit transactions. """
    print(f"🚀 Starting collection of {BLOCKS_TO_COLLECT} blocks for our new 'licit' dataset...")
    all_features = []
    
    try:
        latest_block_num = w3.eth.block_number
        start_block = latest_block_num - BLOCKS_TO_COLLECT

        for block_num in tqdm(range(start_block, latest_block_num + 1), desc="Processing Blocks"):
            block = w3.eth.get_block(block_num, full_transactions=False)
            
            for tx_hash in block.transactions:
                features = extract_features(tx_hash.hex(), w3)
                if features:
                    all_features.append(features)
            # Small delay to be kind to the API
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n🛑 Stopping collector.")
    
    finally:
        if all_features:
            df = pd.DataFrame(all_features)
            df.to_csv("random_licit_data.csv", index=False)
            print(f"\n✅ Success! Saved {len(all_features)} random licit transactions to 'random_licit_data.csv'")
        else:
            print("\n❌ No transactions were collected. Please check your API key.")

if __name__ == "__main__":
    main()