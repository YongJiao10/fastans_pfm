import os

# ================= 配置路径 =================
# 1. 原始数据路径 (Raw)
raw_dir = "/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_wk/rest_fmriprep/BIDS"

# 2. 已处理数据路径 (Done)
# 注意：根据之前的报错，derivatives_surf 可能不在 raw 里面，而是在上一级
# 我这里假设它和 raw 是并列关系，如果不对，请修改这里
done_dir = "/home/yojiao/LSS/jianglab/3_Data_Working/fmriprep_processed_wk/rest_fmriprep/derivatives_surf"

# 3. 输出文件路径
output_file = "/home/yojiao/hpchome/subj_list_stanford.txt"

# ================= 主程序 =================

def get_sub_ids(folder_path):
    """获取指定文件夹下所有以 'sub-' 开头的文件夹，并去掉前缀返回 ID 集合"""
    if not os.path.exists(folder_path):
        print(f"❌ 错误: 找不到路径: {folder_path}")
        # 如果是 done_dir 找不到，尝试列出父目录帮助定位
        parent = os.path.dirname(folder_path)
        if os.path.exists(parent):
            print(f"   父目录 {parent} 下的内容有: {os.listdir(parent)}")
        return None
    
    subs = set()
    for item in os.listdir(folder_path):
        # 确保是文件夹且以 sub- 开头
        full_path = os.path.join(folder_path, item)
        if os.path.isdir(full_path) and item.startswith("sub-"):
            # 去掉 'sub-' 前缀
            sub_id = item.replace("sub-", "")
            subs.add(sub_id)
    return subs

def main():
    print(f"正在读取 Raw 目录: {raw_dir}")
    raw_subjects = get_sub_ids(raw_dir)
    
    print(f"正在读取 Done 目录: {done_dir}")
    done_subjects = get_sub_ids(done_dir)

    if raw_subjects is None or done_subjects is None:
        print("程序终止：请先修正上面的路径错误。")
        return

    # 计算差集 (Raw - Done)
    todo_subjects = sorted(list(raw_subjects - done_subjects))

    print("-" * 30)
    print(f"总人数 (Raw): {len(raw_subjects)}")
    print(f"已完成 (Done): {len(done_subjects)}")
    print(f"需处理 (Todo): {len(todo_subjects)}")
    print("-" * 30)

    # 写入文件
    if todo_subjects:
        with open(output_file, 'w') as f:
            for sub in todo_subjects:
                f.write(f"{sub}\n")
        print(f"✅ 文件已生成: {output_file}")
        print(f"前 5 个待处理 ID: {todo_subjects[:5]}")
    else:
        print("🎉 所有 Subject 都已处理完毕！不需要生成列表。")

if __name__ == "__main__":
    main()