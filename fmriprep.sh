#!/bin/bash

# ===============================================================
#  IDAS 最终自动化版 - 1030 专用
#  特性：内置环境加载 (无需手动 conda activate)
# ===============================================================

# 1. 【核心修正】自动加载你刚才建的 Conda Apptainer 环境
# 只要脚本一运行，它就会优先用这个目录下的命令，无需手动 activate
export PATH="/home/yojiao/hpchome/my_apptainer/bin:$PATH"

# 2. 基础资源配置
OMP_NUM_THREADS=8  
MAX_MEM_MB=100000

# 3. 列表路径
subj_list="/home/yojiao/hpchome/subj_list.txt"

# ===============================================================
#  4. 循环逻辑
# ===============================================================

for subject in 1030; do

    echo "========================================================"
    echo "Processing Subject: ${subject}"
    echo "Mode: Auto-Environment | Resume Supported | hpchome Storage"
    echo "Start Time: $(date)"
    echo "========================================================"

    # 路径定义
    BASE_DIR="/home/yojiao/hpchome"
    
    # 固定路径，支持续传
    scratch_root="${BASE_DIR}/work_idas/run_${subject}_Fixed_Work"
    
    final_dest="/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS/derivatives_surf"
    detailed_log="${scratch_root}/detailed_log/${subject}_fmriprep.log"
    singularityDir="/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_wk/fmriprep_tools"

    # 准备目录 (保留所有 mkdir)
    echo "Creating directories..."
    mkdir -p "${scratch_root}/work"
    mkdir -p "${scratch_root}/output"
    mkdir -p "${scratch_root}/fake_home"
    mkdir -p "${final_dest}"
    mkdir -p "${scratch_root}/detailed_log"

    # 环境变量
    export TEMPLATEFLOW_HOME=${singularityDir}/TemplateFlow
    export SINGULARITYENV_TEMPLATEFLOW_HOME="/templateflow"
    export APPTAINERENV_TEMPLATEFLOW_HOME="/templateflow"

    # 【核心修复】针对非特权环境和 NFS 挂载问题的环境变量
    export APPTAINER_NOSUID=1
    export APPTAINER_TMPDIR="/tmp/apptainer_tmp_${subject}_${USER}"
    export APPTAINER_CACHEDIR="/tmp/apptainer_cache_${subject}_${USER}"
    mkdir -p "${APPTAINER_TMPDIR}" "${APPTAINER_CACHEDIR}"
    chmod 700 "${APPTAINER_TMPDIR}" "${APPTAINER_CACHEDIR}"

    echo "Logging to: ${detailed_log}"

    # 运行 fMRIPrep
    # 【修正】直接使用 apptainer 命令 (因为 Conda 装的是 apptainer)
    # 使用 --userns, --contain, --ignore-fakeroot-command 绕过权限限制
    echo "Starting Apptainer..."
    
    time apptainer run --cleanenv \
        --userns \
        --contain \
        --ignore-fakeroot-command \
        -W "/tmp/apptainer_work_${subject}_${USER}" \
        -H "${scratch_root}/fake_home:/home/yojiao/hpchome" \
        -B /home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_JJ_TMS:/data \
        -B ${TEMPLATEFLOW_HOME:-$HOME/.cache/templateflow}:/templateflow \
        -B "${scratch_root}/work:/work" \
        -B "${scratch_root}/output:/output_private" \
        ${singularityDir}/fmriprep_v2314_kw.sif \
        /data/raw/ \
        /output_private \
        participant --participant-label ${subject} \
        --skip_bids_validation \
        --nprocs ${OMP_NUM_THREADS} --omp-nthreads ${OMP_NUM_THREADS} --mem ${MAX_MEM_MB} \
        --ignore fieldmaps slicetiming \
        --output-spaces fsLR \
        --fs-license-file ${singularityDir}/license.txt \
        --output-layout bids \
        --resource-monitor \
        --notrack \
        --cifti-output 91k \
        --fd-spike-threshold 0.5 \
        --dvars-spike-threshold 1.5 \
        --stop-on-first-crash \
        --force-bbr \
        -w /work > "${detailed_log}" 2>&1

    ret_code=$?
    
    # 清理本地临时目录
    rm -rf "${APPTAINER_TMPDIR}" "${APPTAINER_CACHEDIR}" "/tmp/apptainer_work_${subject}_${USER}"

    
    echo "End Time: $(date)"

    # 搬运 & 提示
    if [ $ret_code -eq 0 ]; then
        echo "SUCCESS: Subject ${subject} 完成。"
        echo "正在搬运数据到 LSS..."
        rsync -av "${scratch_root}/output/" "${final_dest}/"
        
        echo "--------------------------------------------------------"
        echo "【重要提示】"
        echo "临时工作目录未删除，以备检查。"
        echo "位置: ${scratch_root}"
        echo "--------------------------------------------------------"
    else
        echo "ERROR: Subject ${subject} 失败 (Exit Code: ${ret_code})"
        echo "请检查日志: ${detailed_log}"
    fi

    # 9. 性能报告 (直接打在屏幕上)
    # 【修改说明】调整 grep 关键词以匹配系统自带 time 的输出格式 (real/user/sys)
    echo ""
    echo "========== 性能统计报告 (简易版) =========="
    grep "user" "${detailed_log}"
    grep "sys" "${detailed_log}"
    grep "real" "${detailed_log}"
    echo "================================================="

done