import pickle
import numpy as np
import nibabel as nib
import os

# Load FASTANS CORTEX template
cortex_path = '/home/yojiao/FASTANS/FASTANS/resources/templates/CORTEX.32k_fs_LR.dscalar.nii'
img = nib.load(cortex_path)
cortex_data = img.get_fdata().squeeze()
print(f"Cortex template shape: {cortex_data.shape}")

# Load Lynch2024 priors
prior_path = '/home/yojiao/FASTANS/FASTANS/resources/PFM/priors/Lynch2024/Lynch2024_priors.pickle'
with open(prior_path, 'rb') as f:
    priors = pickle.load(f)
print(f"Lynch2024 priors shape: {priors.shape}")
