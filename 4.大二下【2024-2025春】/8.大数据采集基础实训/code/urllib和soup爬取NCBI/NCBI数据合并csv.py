import os
import glob
import pandas as pd
import numpy as np
import logging
from tqdm import tqdm

# 配置日志系统
logging.basicConfig(
    filename='../sc_data_processing.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 配置参数
RAW_DATA_DIR = "../GSE158435_RAW"
OUTPUT_DIR = "../NCBI-data"
CHUNK_SIZE = 100  # 分块大小
os.makedirs(OUTPUT_DIR, exist_ok=True)


def read_gene_tpm_file(file_path):
    """读取单个基因表达文件（基因×细胞格式）"""
    try:
        # 读取文件，第一列为基因名，其余列为细胞表达值
        df = pd.read_csv(file_path, sep='\t', header=None, index_col=0)

        # 检查数据格式
        if df.shape[1] < 1:
            logger.error(f"文件 {file_path} 没有足够的数据列")
            return None

        # 转换数值类型
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

        return df

    except Exception as e:
        logger.error(f"读取文件 {file_path} 失败: {str(e)}")
        return None


def process_chunk_to_csv(files, chunk_id):
    """处理文件块并保存为CSV"""
    chunk_dfs = []
    metadata = []

    for file in tqdm(files, desc=f'处理分块 {chunk_id}'):
        try:
            sample_id = os.path.basename(file).split('_')[0]
            df = read_gene_tpm_file(file)
            if df is None or df.empty:
                continue

            # 处理基因名
            df.index = df.index.astype(str).str.replace(r'\..*$', '', regex=True)
            df = df[~df.index.duplicated()]

            # 创建细胞ID
            cell_ids = [f"{sample_id}_cell{i}" for i in range(df.shape[1])]
            df.columns = cell_ids

            # 转置为细胞×基因
            df = df.T

            # 添加元数据
            df['sample'] = sample_id
            df['data_type'] = 'RNA' if 'RNA' in file else 'DNA'

            chunk_dfs.append(df)

        except Exception as e:
            logger.error(f"处理文件 {file} 失败: {str(e)}")
            continue

    if not chunk_dfs:
        return None

    # 合并当前chunk
    try:
        combined_df = pd.concat(chunk_dfs, axis=0)

        # 保存CSV
        output_path = os.path.join(OUTPUT_DIR, f"combined_chunk_{chunk_id}.csv")
        combined_df.to_csv(output_path, index_label="cell_id")

        logger.info(f"保存分块 {chunk_id} 包含 {combined_df.shape[0]} 细胞和 {combined_df.shape[1] - 2} 基因")
        return output_path

    except Exception as e:
        logger.error(f"合并分块 {chunk_id} 失败: {str(e)}")
        return None


def merge_all_chunks_to_csv(chunk_files):
    """合并所有CSV分块"""
    final_df = None

    for i, chunk_file in enumerate(tqdm(chunk_files, desc='合并CSV分块')):
        if not os.path.exists(chunk_file):
            continue

        try:
            chunk_df = pd.read_csv(chunk_file, index_col="cell_id")

            if final_df is None:
                final_df = chunk_df
            else:
                # 按列名对齐合并
                final_df = pd.concat([final_df, chunk_df], axis=0)

        except Exception as e:
            logger.error(f"读取分块 {i} 失败: {str(e)}")
            continue

    return final_df


def cleanup_intermediate_files(chunk_files):
    """清理中间文件"""
    for f in chunk_files:
        if os.path.exists(f):
            try:
                os.remove(f)
            except Exception as e:
                logger.error(f"删除文件 {f} 失败: {str(e)}")
    logger.info("清理中间文件完成")


if __name__ == "__main__":
    logger.info("开始单细胞数据处理流程（CSV输出）")

    # 获取所有文件
    all_files = sorted(glob.glob(os.path.join(RAW_DATA_DIR, "*.txt")))
    logger.info(f"找到 {len(all_files)} 个待处理文件")

    # 分块处理为CSV
    chunks = [all_files[i:i + CHUNK_SIZE] for i in range(0, len(all_files), CHUNK_SIZE)]
    chunk_outputs = []

    for i, chunk_files in enumerate(chunks):
        logger.info(f"处理分块 {i} 包含 {len(chunk_files)} 文件")
        chunk_path = process_chunk_to_csv(chunk_files, i)
        if chunk_path:
            chunk_outputs.append(chunk_path)

    # 合并所有CSV
    logger.info("合并所有CSV分块...")
    final_combined = merge_all_chunks_to_csv(chunk_outputs)

    if final_combined is None:
        logger.error("合并失败 - 没有有效的分块")
    else:
        # 保存最终CSV
        final_output_path = os.path.join(OUTPUT_DIR, "GSE158435_combined.csv")
        try:
            # 分离表达矩阵和元数据
            expr_matrix = final_combined.drop(['sample', 'data_type'], axis=1)
            metadata = final_combined[['sample', 'data_type']]

            # 保存表达矩阵
            expr_matrix.to_csv(final_output_path, index_label="cell_id")

            # 保存元数据
            metadata_path = os.path.join(OUTPUT_DIR, "GSE158435_metadata.csv")
            metadata.to_csv(metadata_path, index_label="cell_id")

            # 清理中间文件
            cleanup_intermediate_files(chunk_outputs)

            logger.info(f"成功合并数据保存至: {final_output_path}")
            logger.info(f"最终维度: {final_combined.shape[0]} 细胞 × {final_combined.shape[1] - 2} 基因")

            # 打印摘要信息
            print("\n处理摘要:")
            print(f"• 输入文件: {len(all_files)}")
            print(f"• 处理分块: {len(chunk_outputs)}")
            print(f"• 最终细胞数: {final_combined.shape[0]:,}")
            print(f"• 最终基因数: {final_combined.shape[1] - 2:,}")
            print(f"• 表达矩阵: {final_output_path}")
            print(f"• 元数据: {metadata_path}")

        except Exception as e:
            logger.error(f"保存最终结果失败: {str(e)}")
            print(f"保存最终结果失败: {str(e)}")
