import os
import glob
import pandas as pd
import numpy as np
from collections import defaultdict


def analyze_geo_raw_data(directory):
    # 获取所有txt文件
    txt_files = glob.glob(os.path.join(directory, "*.txt"))

    if not txt_files:
        print(f"在目录 {directory} 中未找到任何txt文件")
        return

    print(f"找到 {len(txt_files)} 个txt文件，开始分析...\n")

    # 初始化统计存储
    stats = {
        'file_info': defaultdict(dict),
        'global_stats': {
            'total_features': 0,
            'mean_values': defaultdict(list),
            'nonzero_counts': []
        }
    }

    # 遍历每个文件
    for file_path in txt_files:
        filename = os.path.basename(file_path)
        try:
            # 读取文件 (假设是制表符分隔)
            df = pd.read_csv(file_path, sep='\t', comment='#')

            # 文件基本信息
            stats['file_info'][filename]['rows'] = len(df)
            stats['file_info'][filename]['columns'] = len(df.columns)

            # 数值列分析 (跳过可能的ID列)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                # 统计每列均值
                col_means = df[numeric_cols].mean()
                stats['file_info'][filename]['mean_values'] = col_means.to_dict()

                # 统计非零值比例
                nonzero_ratio = (df[numeric_cols] != 0).mean().mean()
                stats['file_info'][filename]['nonzero_ratio'] = nonzero_ratio

                # 汇总全局统计
                stats['global_stats']['total_features'] += len(df)
                for col in numeric_cols:
                    stats['global_stats']['mean_values'][col].append(col_means[col])
                stats['global_stats']['nonzero_counts'].append(nonzero_ratio)

            print(f"已分析: {filename} (行: {len(df)}, 列: {len(df.columns)})")

        except Exception as e:
            print(f"分析文件 {filename} 时出错: {str(e)}")
            continue

    # 计算全局统计
    if stats['global_stats']['mean_values']:
        global_mean = {col: np.mean(vals) for col, vals in stats['global_stats']['mean_values'].items()}
        global_nonzero = np.mean(stats['global_stats']['nonzero_counts'])
    else:
        global_mean = {}
        global_nonzero = 0

    # 打印汇总报告
    print("\n===== 分析结果汇总 =====")
    print(f"总文件数: {len(txt_files)}")
    print(f"总特征数(所有文件行数总和): {stats['global_stats']['total_features']}")

    if global_mean:
        print("\n数值列平均表达量(全局平均):")
        for col, mean_val in global_mean.items():
            print(f"  {col}: {mean_val:.4f}")
        print(f"\n平均非零值比例: {global_nonzero:.2%}")

    # 按文件类型分组统计 (如果文件名有模式)
    file_groups = defaultdict(list)
    for filename in stats['file_info'].keys():
        if 'DNA' in filename:
            file_groups['DNA'].append(filename)
        elif 'RNA' in filename:
            file_groups['RNA'].append(filename)
        else:
            file_groups['other'].append(filename)

    print("\n按文件类型分组统计:")
    for group, files in file_groups.items():
        print(f"  {group}文件数: {len(files)}")
        if files:
            avg_rows = np.mean([stats['file_info'][f]['rows'] for f in files])
            print(f"    平均行数: {avg_rows:.1f}")
            if 'nonzero_ratio' in stats['file_info'][files[0]]:
                avg_nonzero = np.mean([stats['file_info'][f]['nonzero_ratio'] for f in files])
                print(f"    平均非零值比例: {avg_nonzero:.2%}")


if __name__ == "__main__":
    raw_dir = "../GSE158435_RAW"  # 修改为您的实际目录
    if not os.path.exists(raw_dir):
        print(f"目录 {raw_dir} 不存在，请确认路径")
    else:
        analyze_geo_raw_data(raw_dir)
