import nibabel as nib
import numpy as np

# Load the downloaded Schaefer dlabel file
cifti_path = '/home/yojiao/FASTANS/FASTANS/Schaefer_Conversion/Schaefer2018_400Parcels_7Networks_order.dlabel.nii'
img = nib.load(cifti_path)
data = img.get_fdata().squeeze()

print(f"Data shape: {data.shape}")

# Extract label names
header = img.header
axis = header.get_axis(0)
if isinstance(axis, nib.cifti2.cifti2_axes.LabelAxis):
    label_dict = axis.label[0]  # Dictionary of {label_id: (name, rgba)}
    print(f"Number of labels (including background): {len(label_dict)}")
    
    # Print the first 10 labels to understand the naming convention
    print("First 10 labels:")
    for i, (label_id, label_info) in enumerate(label_dict.items()):
        if i > 10:
            break
        print(f"ID {label_id}: {label_info[0]}")
else:
    print("Not a LabelAxis")
