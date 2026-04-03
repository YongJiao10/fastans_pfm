#!/bin/bash

# Base directories
BASE_DIR="/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_surf"
TEMPLATE_DIR="/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_wk/fmriprep_tools/TemplateFlow/tpl-fsLR"

# Check if base directory exists
if [ ! -d "$BASE_DIR" ]; then
    echo "Error: Base directory not found: $BASE_DIR"
    exit 1
fi

echo "Starting surface resampling for all subjects..."
echo "Base Directory: $BASE_DIR"

# Loop through each subject directory
for subj_dir in "$BASE_DIR"/sub-*; do
    # Extract subject ID (e.g., sub-1030)
    subj_id=$(basename "$subj_dir")
    
    # Check if it's a directory
    if [ ! -d "$subj_dir" ]; then
        continue
    fi
    
    echo "--------------------------------------------------------"
    echo "Processing Subject: $subj_id"
    
    anat_dir="${subj_dir}/anat"
    
    # Check if anat directory exists
    if [ ! -d "$anat_dir" ]; then
        echo "  Warning: 'anat' directory not found for $subj_id. Skipping."
        continue
    fi

    # Loop through hemispheres
    for hemi in L R; do
        echo "  > Hemisphere: $hemi"
        
        # Define file paths
        input_surf="${anat_dir}/${subj_id}_hemi-${hemi}_midthickness.surf.gii"
        current_sphere="${anat_dir}/${subj_id}_hemi-${hemi}_space-fsLR_desc-reg_sphere.surf.gii"
        target_sphere="${TEMPLATE_DIR}/tpl-fsLR_hemi-${hemi}_den-32k_sphere.surf.gii"
        output_surf="${anat_dir}/${subj_id}_hemi-${hemi}_space-fsLR_den-32k_midthickness.surf.gii"
        
        # 1. Check if output already exists
        if [ -f "$output_surf" ]; then
            echo "    [SKIP] Output already exists: $(basename "$output_surf")"
            continue
        fi
        
        # 2. Verify input files exist
        missing_input=false
        if [ ! -f "$input_surf" ]; then
            echo "    [ERROR] Missing input surface: $(basename "$input_surf")"
            missing_input=true
        fi
        if [ ! -f "$current_sphere" ]; then
            echo "    [ERROR] Missing registration sphere: $(basename "$current_sphere")"
            missing_input=true
        fi
        if [ ! -f "$target_sphere" ]; then
            echo "    [ERROR] Missing template sphere: $(basename "$target_sphere")"
            missing_input=true
        fi
        
        if [ "$missing_input" = true ]; then
            echo "    Skipping hemisphere $hemi for $subj_id due to missing inputs."
            continue
        fi
        
        # 3. Execute wb_command
        echo "    Resampling..."
        wb_command -surface-resample \
            "$input_surf" \
            "$current_sphere" \
            "$target_sphere" \
            BARYCENTRIC \
            "$output_surf"
            
        # 4. Check result
        if [ $? -eq 0 ]; then
            echo "    [SUCCESS] Created $(basename "$output_surf")"
        else
            echo "    [FAIL] wb_command failed for $subj_id hemisphere $hemi"
        fi
        
    done
done

echo "--------------------------------------------------------"
echo "Batch processing complete."
