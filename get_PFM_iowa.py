import sys, os
import numpy as np
import pickle
import nibabel as nib
import glob
from multiprocessing import Pool
from functools import partial

# ==========================================
# 1. 路径与配置 (Configuration)
# ==========================================

ROOT_DIR = '/home/yojiao/FASTANS'
FASTANS_installation_folderpath = f'{ROOT_DIR}/FASTANS'
resources_folderpath = os.path.join(FASTANS_installation_folderpath, 'resources')
subjects_derivatives = '/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_surf/'

# 输出主文件夹
output_folderpath = f'{FASTANS_installation_folderpath}/PFM_Iowa'
os.makedirs(output_folderpath, exist_ok=True)

# 缺失名单保存路径 (会在其中注明具体缺了什么)
missing_log_path = os.path.join(os.getcwd(), 'missing_data_subjects_iowa.txt')

# ==========================================
# 2. 辅助函数 (Helper Functions) - 保持不变
# ==========================================

def load_cifti_values(cifti_filepath):
    """读取CIFTI文件并处理为标准长度向量"""
    cifti_template_cortex_filepath = os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii')
    cifti_template_cortex = nib.load(cifti_template_cortex_filepath)
    cifti_template_cortex_values = cifti_template_cortex.get_fdata()[0]

    cifti = nib.load(cifti_filepath)
    cifti_brainmodelaxis = cifti.header.get_axis(1)
    cifti_values = cifti.get_fdata()
    cifti_values = cifti_values[:, cifti_brainmodelaxis.surface_mask]

    if cifti_values.shape[0] == 1:
        cifti_values = cifti_values[0]
        if len(cifti_values) == 59412:
            cifti_values_tmp = np.zeros(64984)
            cifti_values_tmp[cifti_template_cortex_values == 1] = cifti_values
            cifti_values = cifti_values_tmp
    elif cifti_values.shape[0] > 1:
        if cifti_values.shape[1] == 59412:
            cifti_values_tmp = np.zeros([cifti_values.shape[0], 64984])
            for i in np.arange(cifti_values.shape[0]):
                cifti_values_tmp[i, cifti_template_cortex_values == 1] = cifti_values[i, :]
            cifti_values = cifti_values_tmp
    return cifti_values

def array_to_cifti_dscalar(array, cifti_template_filepath, output_filepath):
    """保存dscalar文件"""
    output_path, output_filename = os.path.split(output_filepath)
    clean_filename = output_filename.replace('.dscalar.nii', '')
    os.makedirs(output_path, exist_ok=True)
    
    txt_path = os.path.join(output_path, clean_filename + '.txt')
    np.savetxt(txt_path, array)
    
    os.system(f'wb_command -cifti-convert -from-text {txt_path} {cifti_template_filepath} {output_filepath}')
    os.system(f'rm {txt_path}')

# ==========================================
# 3. 核心处理函数 (Core Function) - 保持不变
# ==========================================

def fast_pfm(subject_id, timeseries_filepath, parcellation, output_folderpath, surface_midthickness_left_filepath, surface_midthickness_right_filepath):
    print(f"Processing {subject_id} with {parcellation}...")

    if parcellation == 'Lynch2024':
        priors_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Lynch2024', 'Lynch2024_priors.pickle')
        labels_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Lynch2024', 'Lynch2024_LabelList.txt')
    elif parcellation == 'Hermosillo2024':
        priors_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Hermosillo2024', 'Hermosillo2024_priors.pickle')
        labels_filepath = os.path.join(FASTANS_installation_folderpath, 'resources', 'PFM', 'priors', 'Hermosillo2024', 'Hermosillo2024_LabelList.txt')

    cifti_template_cortex = load_cifti_values(os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'))

    with open(priors_filepath, 'rb') as read_obj:
        priors = pickle.load(read_obj)

    # Load and Normalize Data
    timeseries = load_cifti_values(timeseries_filepath)
    timeseries_means = timeseries.mean(axis=0, keepdims=True)
    timeseries_stds = timeseries.std(axis=0, keepdims=True)
    timeseries_stds[timeseries_stds == 0] = 1 
    timeseries_standardized = (timeseries - timeseries_means) / timeseries_stds

    prior_timeseries = np.matmul(priors, np.transpose(timeseries))
    prior_timeseries_means = prior_timeseries.mean(axis=1, keepdims=True)
    prior_timeseries_stds = prior_timeseries.std(axis=1, keepdims=True)
    prior_timeseries_stds[prior_timeseries_stds == 0] = 1
    prior_timeseries_standardized = (prior_timeseries - prior_timeseries_means) / prior_timeseries_stds

    network_weights = np.matmul(prior_timeseries_standardized, timeseries_standardized) / (len(timeseries_standardized) - 1)
    network_labels = np.argmax(network_weights, axis=0) + 1

    # Define base filename with Subject ID
    base_filename = f"{subject_id}_PFM_{parcellation}priors"

    temp_dscalar = os.path.join(output_folderpath, base_filename + '.dscalar.nii')
    temp_dlabel = os.path.join(output_folderpath, base_filename + '.dlabel.nii')
    
    array_to_cifti_dscalar(network_labels,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           temp_dscalar)

    os.system(f'wb_command -cifti-label-import {temp_dscalar} {labels_filepath} {temp_dlabel}')

    # Cluster Cleaning Loop
    pfm_data = load_cifti_values(temp_dlabel)
    pfm_labels = np.unique(pfm_data)
    pfm_data_new = np.zeros(len(pfm_data))

    for i in pfm_labels:
        if i == 0: continue 
        
        pfm_data_tmp = pfm_data.copy()
        pfm_data_tmp[pfm_data != i] = 0
        
        network_fname = f"{base_filename}_network{int(i)}.dscalar.nii"
        network_path = os.path.join(output_folderpath, network_fname)

        array_to_cifti_dscalar(pfm_data_tmp,
                               os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                               network_path)

        os.system(f'wb_command -cifti-find-clusters {network_path} 0 50 0 50 COLUMN {network_path} -left-surface {surface_midthickness_left_filepath} -right-surface {surface_midthickness_right_filepath} -merged-volume')

        network_data = load_cifti_values(network_path)
        network_data[network_data != 0] = i
        pfm_data_new = pfm_data_new + network_data

        os.system(f'rm {network_path}')

    array_to_cifti_dscalar(pfm_data_new,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           temp_dscalar)

    os.system(f'wb_command -cifti-label-import {temp_dscalar} {labels_filepath} {temp_dlabel}')

    os.system(f'wb_command -cifti-dilate {temp_dlabel} COLUMN 50 50 -left-surface {surface_midthickness_left_filepath} -right-surface {surface_midthickness_right_filepath} {temp_dlabel} -nearest')

    pfm_data_new = load_cifti_values(temp_dlabel)
    pfm_data_new[cifti_template_cortex == 0] = 0

    array_to_cifti_dscalar(pfm_data_new,
                           os.path.join(resources_folderpath, 'templates', 'CORTEX.32k_fs_LR.dscalar.nii'),
                           temp_dscalar)

    os.system(f'wb_command -cifti-label-import {temp_dscalar} {labels_filepath} {temp_dlabel}')
    os.system(f'rm {temp_dscalar}')
    
    print(f"Finished {subject_id}")


# ==========================================
# 4. 主程序：详细检查缺失文件 (UPDATED: Detail Check)
# ==========================================


# 找到所有 sub- 开头的文件夹
all_subjects = [d for d in os.listdir(subjects_derivatives) if d.startswith('sub-') and os.path.isdir(os.path.join(subjects_derivatives, d))]
all_subjects.sort()

valid_subjects = []
missing_logs = []   # 存储缺失的具体信息
complete_logs = []  # 存储完整的主体 ID

# 文件保存路径
missing_log_path = os.path.join(os.getcwd(), 'missing_data_subjects_iowa.txt')
complete_log_path = os.path.join(os.getcwd(), 'complete_data_subjects_iowa.txt')

print(f"Checking data integrity for {len(all_subjects)} subjects...")

for sub_id in all_subjects:
    # 构造该 subjects 应该存在的文件路径
    func_path = os.path.join(subjects_derivatives, sub_id, 'func', f'{sub_id}_task-rest_run-01_space-fsLR_den-91k_bold.dtseries.nii')
    surf_L_path = os.path.join(subjects_derivatives, sub_id, 'anat', f'{sub_id}_hemi-L_space-fsLR_den-32k_midthickness.surf.gii')
    surf_R_path = os.path.join(subjects_derivatives, sub_id, 'anat', f'{sub_id}_hemi-R_space-fsLR_den-32k_midthickness.surf.gii')

    # 检查具体缺失了哪些文件
    missing_items = []
    if not os.path.exists(func_path):
        missing_items.append("Func (dtseries)")
    if not os.path.exists(surf_L_path):
        missing_items.append("Surf Left (hemi-L)")
    if not os.path.exists(surf_R_path):
        missing_items.append("Surf Right (hemi-R)")
    
    # 逻辑判断
    if len(missing_items) == 0:
        # 数据齐全
        valid_subjects.append({
            'id': sub_id,
            'func': func_path,
            'surf_L': surf_L_path,
            'surf_R': surf_R_path
        })
        complete_logs.append(sub_id)
    else:
        # 有缺失
        log_entry = f"{sub_id} MISSING: {', '.join(missing_items)}"
        missing_logs.append(log_entry)

# --- 保存详细缺失名单 ---
with open(missing_log_path, 'w') as f:
    f.write("--- MISSING DATA REPORT ---\n")
    if not missing_logs:
        f.write("No missing data found.\n")
    else:
        for log in missing_logs:
            f.write(f"{log}\n")

# --- 保存完整数据名单 ---
with open(complete_log_path, 'w') as f:
    f.write("--- COMPLETE DATA REPORT (Valid for PFM) ---\n")
    if not complete_logs:
        f.write("No complete subjects found.\n")
    else:
        for sub in complete_logs:
            f.write(f"{sub}\n")

print(f"Check Complete.")
print(f"Valid subjects: {len(valid_subjects)}")
print(f"Subjects with missing data: {len(missing_logs)}")
print(f"Missing report: {missing_log_path}")
print(f"Complete report: {complete_log_path}")

# ==========================================
# 5. 执行循环 (Execution Loop)
# ==========================================

# !!! 确认 txt 没问题后，将下方的 False 改为 True 即可开始跑数据 !!!
RUN_ANALYSIS = False

def process_subject(sub_data, output_folderpath):
    try:
        fast_pfm(
            subject_id=sub_data['id'],
            timeseries_filepath=sub_data['func'],
            parcellation='Lynch2024',
            output_folderpath=output_folderpath,
            surface_midthickness_left_filepath=sub_data['surf_L'],
            surface_midthickness_right_filepath=sub_data['surf_R']
        )
    except Exception as e:
        print(f"Error processing {sub_data['id']}: {e}")

if RUN_ANALYSIS:
    print("\nStarting PFM Analysis Loop...")
    import multiprocessing
    num_cores = min(multiprocessing.cpu_count(), 16)
    pool = multiprocessing.Pool(processes=num_cores)
    func = partial(process_subject, output_folderpath=output_folderpath)
    pool.map(func, valid_subjects)
    pool.close()
    pool.join()
    print("All subjects processed.")