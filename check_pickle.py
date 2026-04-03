import pickle
import numpy as np
import os

FASTANS_installation_folderpath = os.getcwd()

# Try Lynch2024
lynch_path = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Lynch2024', 'Lynch2024_priors.pickle')
try:
    with open(lynch_path, 'rb') as f:
        lynch_priors = pickle.load(f)
    print(f"Lynch2024 pickle shape: {lynch_priors.shape}, type: {type(lynch_priors)}")
except Exception as e:
    print(f"Failed to load Lynch2024: {e}")

# Try Hermosillo2024
hermosillo_path = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Hermosillo2024', 'Hermosillo2024_priors.pickle')
try:
    with open(hermosillo_path, 'rb') as f:
        hermosillo_priors = pickle.load(f)
    print(f"Hermosillo2024 pickle shape: {hermosillo_priors.shape}, type: {type(hermosillo_priors)}")
except Exception as e:
    print(f"Failed to load Hermosillo2024: {e}")
