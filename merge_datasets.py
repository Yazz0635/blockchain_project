import pandas as pd

try:
    # Load the original dataset with our confirmed illicit transactions
    original_df = pd.read_csv("labeled_ethereum_data.csv")
    
    # Load our new, large dataset of random (assumed licit) transactions
    random_licit_df = pd.read_csv("random_licit_data.csv")
except FileNotFoundError as e:
    print(f"Error: Could not find a required CSV file. {e}")
    exit()

print("✅ Both CSV files loaded successfully.")

# Filter the original dataframe to keep ONLY the illicit transactions (class == 1)
illicit_df = original_df[original_df['class'] == 1]

print(f"Found {len(illicit_df)} confirmed illicit transactions.")
print(f"Found {len(random_licit_df)} new licit transactions.")

# Combine our confirmed illicit data with our new diverse licit data
final_df = pd.concat([illicit_df, random_licit_df], ignore_index=True)

# Shuffle the dataset to mix the licit and illicit rows randomly
final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save the final, combined, and shuffled dataset
final_df.to_csv("final_training_data.csv", index=False)

print("\n✅ Success! Merged datasets into 'final_training_data.csv'")
print("Final dataset details:")
print(f"  Total transactions: {len(final_df)}")
print(final_df['class'].value_counts())