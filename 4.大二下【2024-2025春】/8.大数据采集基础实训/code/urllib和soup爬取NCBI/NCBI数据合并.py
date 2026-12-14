import os
import glob
import pandas as pd
import scanpy as sc
import anndata
from scipy import sparse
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
CHUNK_SIZE = 50  # 分块大小
os.makedirs(OUTPUT_DIR, exist_ok=True)


def read_gene_tpm_file(file_path):
    """
    读取单个基因表达文件（基因×细胞格式）
    格式示例：
    0610005C13Rik	0	0.00
    0610007P14Rik	0	0.00
    """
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


def create_adata_from_file(file_path):
    """从单个文件创建AnnData对象"""
    try:
        sample_id = os.path.basename(file_path).split('_')[0]
        logger.info(f"处理样本: {sample_id}")

        # 读取表达矩阵
        df = read_gene_tpm_file(file_path)
        if df is None or df.empty:
            return None

        # 处理基因名 (去除版本号如.1, .2等)
        df.index = df.index.astype(str).str.replace(r'\..*$', '', regex=True)
        df = df[~df.index.duplicated()]  # 去除重复基因名

        # 创建细胞ID (使用文件名前缀+细胞序号)
        cell_ids = [f"{sample_id}_cell{i}" for i in range(df.shape[1])]

        # 转换为稀疏矩阵 (细胞×基因)
        sparse_matrix = sparse.csr_matrix(df.values.T.astype(np.float32))

        # 确保var的索引是字符串类型
        var_df = pd.DataFrame(index=df.index.astype(str))

        # 创建AnnData对象
        adata = sc.AnnData(
            X=sparse_matrix,
            obs=pd.DataFrame(index=cell_ids),
            var=var_df
        )

        # 添加元数据
        adata.obs['sample'] = sample_id
        adata.obs['data_type'] = 'RNA' if 'RNA' in file_path else 'DNA'

        return adata

    except Exception as e:
        logger.error(f"创建AnnData对象失败 {file_path}: {str(e)}")
        return None


def process_chunk(files, chunk_id):
    """处理文件块并保存中间结果"""
    chunk_adatas = []

    for file in tqdm(files, desc=f'处理分块 {chunk_id}'):
        try:
            adata = create_adata_from_file(file)
            if adata is not None:
                chunk_adatas.append(adata)
        except Exception as e:
            logger.error(f"处理文件 {file} 失败: {str(e)}")
            continue

    if not chunk_adatas:
        return None

    # 合并当前chunk
    try:
        chunk_combined = anndata.concat(
            chunk_adatas,
            axis=0,
            join='outer',
            merge='unique',
            fill_value=0,
            index_unique='-'
        )
    except Exception as e:
        logger.error(f"合并分块 {chunk_id} 失败: {str(e)}")
        return None

    # 保存中间结果
    output_path = os.path.join(OUTPUT_DIR, f"combined_chunk_{chunk_id}.h5ad")
    try:
        chunk_combined.write(output_path, compression='gzip')
        logger.info(f"保存分块 {chunk_id} 包含 {chunk_combined.n_obs} 细胞和 {chunk_combined.n_vars} 基因")
        return output_path
    except Exception as e:
        logger.error(f"保存分块 {chunk_id} 失败: {str(e)}")
        return None


def merge_all_chunks(chunk_files):
    """合并所有分块结果（内存优化版）"""
    final_adata = None

    for i, chunk_file in enumerate(tqdm(chunk_files, desc='合并分块')):
        if not os.path.exists(chunk_file):
            continue

        try:
            chunk = sc.read_h5ad(chunk_file)

            if final_adata is None:
                final_adata = chunk
            else:
                # 使用磁盘辅助合并减少内存压力
                temp_file = os.path.join(OUTPUT_DIR, f"temp_merge_{i}.h5ad")
                final_adata = anndata.concat(
                    [final_adata, chunk],
                    axis=0,
                    join='outer',
                    merge='unique',
                    index_unique='-'
                )
                final_adata.write(temp_file, compression='gzip')
                final_adata = sc.read_h5ad(temp_file)
                os.remove(temp_file)

        except Exception as e:
            logger.error(f"合并分块 {i} 失败: {str(e)}")
            continue

    return final_adata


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
    logger.info("开始单细胞数据处理流程")

    # 获取所有文件
    all_files = sorted(glob.glob(os.path.join(RAW_DATA_DIR, "*.txt")))
    logger.info(f"找到 {len(all_files)} 个待处理文件")

    # 分块处理
    chunks = [all_files[i:i + CHUNK_SIZE] for i in range(0, len(all_files), CHUNK_SIZE)]
    chunk_outputs = []

    for i, chunk_files in enumerate(chunks):
        logger.info(f"处理分块 {i} 包含 {len(chunk_files)} 文件")
        chunk_path = process_chunk(chunk_files, i)
        if chunk_path:
            chunk_outputs.append(chunk_path)

    # 合并分块
    logger.info("合并所有分块...")
    final_combined = merge_all_chunks(chunk_outputs)

    if final_combined is None:
        logger.error("合并失败 - 没有有效的分块")
    else:
        # 保存最终结果
        final_output_path = os.path.join(OUTPUT_DIR, "GSE158435_combined.h5ad")
        try:
            final_combined.write(final_output_path, compression='gzip')

            # 清理中间文件
            cleanup_intermediate_files(chunk_outputs)

            logger.info(f"成功合并数据保存至: {final_output_path}")
            logger.info(f"最终维度: {final_combined.n_obs} 细胞 × {final_combined.n_vars} 基因")

            # 打印摘要信息
            print("\n处理摘要:")
            print(f"• 输入文件: {len(all_files)}")
            print(f"• 处理分块: {len(chunk_outputs)}")
            print(f"• 最终细胞数: {final_combined.n_obs:,}")
            print(f"• 最终基因数: {final_combined.n_vars:,}")
            print(f"• 输出文件: {final_output_path}")
        except Exception as e:
            logger.error(f"保存最终结果失败: {str(e)}")
            print(f"保存最终结果失败: {str(e)}")
