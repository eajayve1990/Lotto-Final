import pandas as pd
import numpy as np
import math
import random
import matplotlib.pyplot as plt

# Config
FILENAME = r"E:\Ajay-Project\Lotto\15-25.xlsx"  # Full path to your Excel file
SHEET = "Main"            # Sheet name in your Excel file
TARGET_DATE = pd.Timestamp("2025-08-14")
HALFLIFE_YEARS = 2        # Recency decay half-life in years
NUM_CANDIDATES = 150       # Number of candidate tickets to generate

# Load Excel file and sheet
df = pd.read_excel(FILENAME, sheet_name=SHEET)
print(f"Loaded sheet with columns: {list(df.columns)}")

# Set columns based on your data structure
date_col = "DrawDate"
main_cols = ["N1", "N2", "N3", "N4", "N5", "N6", "N7"]
power_col = "Powerball"

# Convert DrawDate column to datetime
df[date_col] = pd.to_datetime(df[date_col], errors='coerce')

# Filter draws from last 10 years up to TARGET_DATE
start_date = TARGET_DATE - pd.DateOffset(years=10)
df10 = df[(df[date_col] >= start_date) & (df[date_col] <= TARGET_DATE)].copy()
if df10.empty:
    raise ValueError(f"No draws found between {start_date.date()} and {TARGET_DATE.date()}")
print(f"Filtered {len(df10)} draws between {start_date.date()} and {TARGET_DATE.date()}")

# Calculate plain frequency counts for main numbers
main_values = df10[main_cols].values.flatten()
main_values = main_values[~pd.isnull(main_values)].astype(int)
main_counts = pd.Series(main_values).value_counts().sort_values(ascending=False)
print("\nTop main numbers (plain counts):")
print(main_counts.head(15))

# Filter Powerball values to only 1-20 valid range before counting
pb_values_all = df10[power_col].dropna()
pb_values = pb_values_all[pb_values_all.between(1, 20)].astype(int)

if pb_values.empty:
    raise ValueError("No valid Powerball numbers found between 1 and 20.")

pb_counts = pb_values.value_counts().sort_values(ascending=False)
print("\nPowerball counts:")
print(pb_counts)

# Recency weighting setup: exponential decay based on days since draw
df10 = df10.sort_values(by=date_col, ascending=False)
df10['DaysSince'] = (TARGET_DATE - df10[date_col]).dt.days.clip(lower=0)
halflife_days = HALFLIFE_YEARS * 365
decay_lambda = math.log(2) / halflife_days

rows = []
for _, row in df10.iterrows():
    weight = math.exp(-decay_lambda * row['DaysSince'])
    for col in main_cols:
        rows.append((int(row[col]), weight))
weighted = pd.DataFrame(rows, columns=['Number', 'Weight'])
weighted_freq = weighted.groupby('Number')['Weight'].sum().sort_values(ascending=False)
print("\nTop main numbers (recency-weighted):")
print(weighted_freq.head(15))

# Function to generate candidate tickets using weighted probabilities
def generate_ticket(weighted_df, pb_counts, top_k=7, pick_top=3):
    pool = list(range(1, 36))
    weight_map = {num: w for num, w in zip(weighted_df.index, weighted_df.values)}
    weights = np.array([weight_map.get(n, 0.01) for n in pool])
    probs = weights / weights.sum()

    # Pick some top hot numbers first
    top_numbers = weighted_df.index[:top_k].tolist()
    chosen = set(random.sample(top_numbers, min(pick_top, len(top_numbers))))

    # Fill remaining numbers by weighted sampling
    while len(chosen) < 7:
        chosen.add(np.random.choice(pool, p=probs))
    main_numbers = sorted(chosen)

    # Pick Powerball number weighted by past frequencies
    pb_probs = pb_counts / pb_counts.sum()
    powerball = int(np.random.choice(pb_counts.index, p=pb_probs))

    # Convert all numbers to native Python int to avoid np.int64 printing
    main_numbers = list(map(int, main_numbers))
    powerball = int(powerball)

    return main_numbers, powerball

# Generate candidate tickets
candidates = []
for _ in range(NUM_CANDIDATES):
    main_nums, pb = generate_ticket(weighted_freq, pb_counts)
    candidates.append({"Main": main_nums, "Powerball": pb})

print("\nGenerated candidate tickets:")
for idx, c in enumerate(candidates, 1):
    main_numbers = c["Main"]
    powerball = c["Powerball"]
    print(f"Ticket {idx}: Main Numbers = {main_numbers}, Powerball = {powerball}")

# Save candidate tickets to CSV
output_csv = f"candidate_powerball_{TARGET_DATE.date()}.csv"
df_out = pd.DataFrame({
    "MainNumbers": [','.join(map(str, c['Main'])) for c in candidates],
    "Powerball": [c['Powerball'] for c in candidates]
})
df_out.to_csv(output_csv, index=False)
print(f"\nCandidate tickets saved to {output_csv}")

# Optional: Plot and save frequency of main numbers
plt.figure(figsize=(10, 5))
main_counts_sorted = main_counts.sort_index()
plt.bar(main_counts_sorted.index, main_counts_sorted.values)
plt.title(f"Main Number Frequencies (Last 10 Years till {TARGET_DATE.date()})")
plt.xlabel("Number")
plt.ylabel("Count")
plt.xticks(range(1, 36))
plt.tight_layout()
plot_file = f"main_number_freq_{TARGET_DATE.date()}.png"
plt.savefig(plot_file)
plt.show()
print(f"Frequency plot saved as {plot_file}")
