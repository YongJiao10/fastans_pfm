import os
import sys
import glob
from nilearn import plotting
import matplotlib.pyplot as plt

# ================= 配置区域 =================
# 1. 输入文件路径 (修改为你刚才生成的 dlabel 文件路径)
dlabel_filepath = '/home/yojiao/FASTANS/PFM/PFM_Lynch2024priors.dlabel.nii'

# 2. 表面文件路径 (你需要用于绘图的表面)
# 注意: 虽然你计算用了 midthickness，但画图推荐用 'inflated' 或 'very_inflated' 表面，
# 这样能看清沟回深处的标签。如果没有，就先用 midthickness。
surf_L = '/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_surf/sub-1030/anat/sub-1030_hemi-L_space-fsLR_den-32k_midthickness.surf.gii'
surf_R = '/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_surf/sub-1030/anat/sub-1030_hemi-R_space-fsLR_den-32k_midthickness.surf.gii'

# 3. 输出图片路径
output_png = dlabel_filepath.replace('.dlabel.nii', '_snapshot.png')
# ===========================================

def visualize_cifti_dlabel(dlabel_path, surf_L_path, surf_R_path, output_path):
    """
    使用 wb_command 拆分 CIFTI，并用 nilearn 绘图
    """
    print(f"正在处理: {os.path.basename(dlabel_path)}")
    
    # 定义临时文件路径
    temp_dir = os.path.dirname(output_path)
    temp_label_L = os.path.join(temp_dir, 'temp_L.label.gii')
    temp_label_R = os.path.join(temp_dir, 'temp_R.label.gii')

    # Step 1: 使用 wb_command 将 dlabel.nii 拆分为左右脑的 label.gii
    #这是必不可少的一步，因为大多数 Python 绘图库不能直接把 CIFTI 映射到 Mesh 上
    print("Step 1: 调用 wb_command 拆分左右脑数据...")
    cmd = f'wb_command -cifti-separate {dlabel_path} COLUMN -label CORTEX_LEFT {temp_label_L} -label CORTEX_RIGHT {temp_label_R}'
    exit_code = os.system(cmd)
    
    if exit_code != 0:
        print("Error: wb_command 执行失败。请确保服务器已安装 Connectome Workbench 并添加到环境变量。")
        return

    # Step 2: 使用 Nilearn 绘图
    print("Step 2: 生成可视化图像...")
    
    # 创建画布：1行2列（左脑，右脑）
    fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(12, 5), subplot_kw={'projection': '3d'})
    
    # 绘制左脑 (Lateral view)
    # view='lateral' 表示看外侧面，也可以设为 'medial', 'dorsal' 等
    plotting.plot_surf_roi(
        surf_mesh=surf_L_path, 
        roi_map=temp_label_L,
        hemi='left',
        view='lateral',
        bg_map=None, # 如果有 sulc 文件可以放这里增加立体感
        bg_on_data=True,
        darkness=None,
        axes=axes[0],
        title='Left Hemisphere'
    )

    # 绘制右脑 (Lateral view)
    plotting.plot_surf_roi(
        surf_mesh=surf_R_path, 
        roi_map=temp_label_R,
        hemi='right',
        view='lateral',
        bg_map=None,
        bg_on_data=True,
        darkness=None,
        axes=axes[1],
        title='Right Hemisphere'
    )

    # 保存图片
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"成功! 图片已保存至: {output_path}")

    # Step 3: 清理临时文件
    if os.path.exists(temp_label_L): os.remove(temp_label_L)
    if os.path.exists(temp_label_R): os.remove(temp_label_R)

if __name__ == "__main__":
    visualize_cifti_dlabel(dlabel_filepath, surf_L, surf_R, output_png)