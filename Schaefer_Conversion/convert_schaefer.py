import nibabel as nib
import numpy as np
import pickle
import os

# Load the downloaded Schaefer dlabel file
cifti_path = '/home/yojiao/FASTANS/FASTANS/Schaefer_Conversion/Schaefer2018_400Parcels_7Networks_order.dlabel.nii'
img = nib.load(cifti_path)
data = img.get_fdata().squeeze()

header = img.header
axis = header.get_axis(0)
label_dict = axis.label[0]

# Network definitions for Schaefer 7
networks = ['Vis', 'SomMot', 'DorsAttn', 'SalVentAttn', 'Limbic', 'Cont', 'Default']

# Initialize prior matrix
priors = np.zeros((len(networks), data.shape[0]))

print(f"Creating prior matrix of shape {priors.shape}...")

network_indices = {net: i for i, net in enumerate(networks)}

# Iterate over all 400 labels and map them to the 7 networks
for label_id, label_info in label_dict.items():
    name = label_info[0]
    if name == '???':
        continue
    
    # Example name: '7Networks_LH_Vis_1'
    parts = name.split('_')
    if len(parts) >= 3:
        net_name = parts[2]
        if net_name in network_indices:
            net_idx = network_indices[net_name]
            mask = (data == label_id)
            priors[net_idx, mask] = 1.0

# Normalize each row (network) by its sum so the weights sum to 1
for i in range(len(networks)):
    net_sum = np.sum(priors[i, :])
    if net_sum > 0:
        priors[i, :] /= net_sum

# Save the prior matrix
prior_output_dir = '/home/yojiao/FASTANS/FASTANS/resources/PFM/priors/Schaefer2018_7'
os.makedirs(prior_output_dir, exist_ok=True)
prior_filepath = os.path.join(prior_output_dir, 'Schaefer2018_7_priors.pickle')

with open(prior_filepath, 'wb') as f:
    pickle.dump(priors, f)

# Save the label list
labels_filepath = os.path.join(prior_output_dir, 'Schaefer2018_7_LabelList.txt')
with open(labels_filepath, 'w') as f:
    for i, net in enumerate(networks):
        # 1-based indexing for the text file
        f.write(f"{i+1}\t{net}\n")

print("Successfully created Schaefer2018_7 priors and label list.")
