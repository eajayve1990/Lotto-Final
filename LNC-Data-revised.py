import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

# === 1. Load CSV with Date Column ===
csv_path = 'c:/Users/Ajay Verma/data_1.csv'
df = pd.read_csv(csv_path, header=None)

# Check for expected columns
if df.shape[1] != 9:
    raise ValueError(f"Expected 9 columns (1 date + 7 main + 1 powerball), but found {df.shape[1]}")

df.columns = ['DrawDate', 'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'Powerball']

# Convert to numeric and clean
number_cols = ['N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'Powerball']
df[number_cols] = df[number_cols].apply(pd.to_numeric, errors='coerce')
df.dropna(subset=number_cols, inplace=True)
df[number_cols] = df[number_cols].astype(int)

# === 2. Separate and Validate ===
main_numbers = df[number_cols[:7]]
powerballs = df['Powerball']

if not ((main_numbers >= 1) & (main_numbers <= 35)).all().all():
    raise ValueError("Main numbers must be in range 1–35")
if not ((powerballs >= 1) & (powerballs <= 20)).all():
    raise ValueError("Powerball numbers must be in range 1–20")

# === 3. Frequency Analysis ===
main_flat = main_numbers.values.flatten()
main_freq = Counter(main_flat)
power_freq = Counter(powerballs)

# === 4. Display Frequencies ===
print("\n🔢 Top 10 Main Numbers (1–35):")
for num, count in main_freq.most_common(10):
    print(f"Number {num}: {count} times")

print("\n🎯 Top 5 Powerballs (1–20):")
for num, count in power_freq.most_common(5):
    print(f"Powerball {num}: {count} times")

# === 5. Plot with Whole Number Axes ===
plt.figure(figsize=(14, 5))

# Main Numbers
plt.subplot(1, 2, 1)
plt.bar(main_freq.keys(), main_freq.values(), color='steelblue')
plt.title("Main Numbers Frequency (1–35)")
plt.xlabel("Number")
plt.ylabel("Frequency")
plt.gca().xaxis.set_major_locator(MaxNLocator(integer=True))
plt.gca().yaxis.set_major_locator(MaxNLocator(integer=True))

# Powerballs
plt.subplot(1, 2, 2)
plt.bar(power_freq.keys(), power_freq.values(), color='orange')
plt.title("Powerball Frequency (1–20)")
plt.xlabel("Powerball")
plt.ylabel("Frequency")
plt.gca().xaxis.set_major_locator(MaxNLocator(integer=True))
plt.gca().yaxis.set_major_locator(MaxNLocator(integer=True))

plt.tight_layout()
plt.show()

# === 6. Predict Based on Top Frequencies ===
likely_main = [num for num, _ in main_freq.most_common(7)]
likely_powerball = power_freq.most_common(1)[0][0]

print("\n📈 Predicted Next Likely Draw:")
print("Main Numbers:", sorted(likely_main))
print("Powerball:", likely_powerball)

# === 7. Predict Top ~90% Based on Cumulative Frequency ===
def top_n_cumulative(freq_dict, threshold=0.9):
    sorted_items = sorted(freq_dict.items(), key=lambda x: x[1], reverse=True)
    total = sum(freq_dict.values())
    cumulative = 0
    top_numbers = []
    for num, count in sorted_items:
        cumulative += count
        top_numbers.append(num)
        if cumulative / total >= threshold:
            break
    return sorted(top_numbers)

top_main_90 = top_n_cumulative(main_freq, threshold=0.9)
top_power_90 = top_n_cumulative(power_freq, threshold=0.9)

print("\n🎯 Numbers with ~90% Repeat Probability (Based on History):")
print("Main Pool (1–35):", top_main_90)
print("Powerballs (1–20):", top_power_90)
