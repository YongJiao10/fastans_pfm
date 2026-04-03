import pickle
import numpy as np
import os

filepath = '/home/yojiao/FASTANS/FASTANS/resources/PFM/priors/Lynch2024/Lynch2024_priors.pickle'
with open(filepath, 'rb') as f:
    priors = pickle.load(f)

print(f"Shape: {priors.shape}")
print(f"Min value: {np.min(priors)}")
print(f"Max value: {np.max(priors)}")
print(f"Sum of specific column (e.g. vertex 100): {np.sum(priors[:, 100])}")
print(f"Sum of specific column (e.g. vertex 1000): {np.sum(priors[:, 1000])}")

# Check unique values to see if they are multiples of some fraction (like 1/45)
nonzero_vals = priors[priors > 0]
unique_vals = np.unique(nonzero_vals)

print(f"\nNumber of unique non-zero values: {len(unique_vals)}")
print(f"First 20 unique values: {unique_vals[:20]}")

# Test the 1/45 hypothesis
possible_denominator = 45
multiplied_vals = unique_vals * possible_denominator
# Check how close these are to integers
distances_to_int = np.abs(multiplied_vals - np.round(multiplied_vals))
max_dist = np.max(distances_to_int)
print(f"\nMax distance to integer when multiplied by {possible_denominator}: {max_dist}")

# Let's find the true denominator by looking at the smallest non-zero values
# and their ratios, or by multiplying by integers 1-1000
best_denom = 1
min_error = 1.0
for denom in range(1, 1500):
    mult_vals = unique_vals[:100] * denom
    dist = np.max(np.abs(mult_vals - np.round(mult_vals)))
    if dist < min_error:
        min_error = dist
        best_denom = denom
        if min_error < 1e-5:  # Close enough to 0
            break

print(f"\nBest empirical denominator found: {best_denom} with max error {min_error}")

# Let's check some specific values
print(f"Are values like 0.044 present? {'yes' if np.any(np.isclose(unique_vals, 0.044, atol=1e-3)) else 'no'}")
print(f"Smallest non-zero values: {np.sort(unique_vals)[:5]}")

