import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt

# === 1. Load CSV with Date Column ===
csv_path = 'c:/Users/Ajay Verma/data_1.csv'
df = pd.read_csv(csv_path, header=None)

# Check we have at least 9 columns
if df.shape[1] != 9:
    raise ValueError(f"Expected 9 columns (1 date + 7 main + 1 powerball), but found {df.shape[1]}")

# Optional: Rename columns for clarity
df.columns = ['DrawDate', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'Powerball']

# Convert number columns to numeric
number_cols = ['N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'Powerball']
df[number_cols] = df[number_cols].apply(pd.to_numeric, errors='coerce')

# Drop rows with invalid/missing numbers
df.dropna(subset=number_cols, inplace=True)
df[number_cols] = df[number_cols].astype(int)

# === 2. Separate Columns ===
main_numbers = df[number_cols[:7]]   # N1 to N7
powerballs = df['Powerball']

# === 3. Validate Ranges ===
if not ((main_numbers >= 1) & (main_numbers <= 35)).all().all():
    raise ValueError("Main numbers must be in range 1–35")

if not ((powerballs >= 1) & (powerballs <= 20)).all():
    raise ValueError("Powerball numbers must be in range 1–20")

# === 4. Frequency Analysis ===
main_flat = main_numbers.values.flatten()
main_freq = Counter(main_flat)
power_freq = Counter(powerballs)

# === 5. Display Frequency Summary ===
print("\n🔢 Top 10 Main Numbers (1–35):")
for num, count in main_freq.most_common(10):
    print(f"Number {num}: {count} times")

print("\n🎯 Top 5 Powerballs (1–20):")
for num, count in power_freq.most_common(5):
    print(f"Powerball {num}: {count} times")

# === 6. Plot Charts ===
plt.figure(figsize=(14, 5))

plt.subplot(1, 2, 1)
plt.bar(main_freq.keys(), main_freq.values(), color='steelblue')
plt.title("Main Numbers Frequency (1–35)")
plt.xlabel("Number")
plt.ylabel("Frequency")

plt.subplot(1, 2, 2)
plt.bar(power_freq.keys(), power_freq.values(), color='orange')
plt.title("Powerball Frequency (1–20)")
plt.xlabel("Powerball")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()

# === 7. Predict Next Likely Numbers ===
likely_main = [num for num, _ in main_freq.most_common(7)]
likely_powerball = power_freq.most_common(1)[0][0]

print("\n📈 Predicted Next Likely Draw:")
print("Main Numbers:", sorted(likely_main))
print("Powerball:", likely_powerball)
