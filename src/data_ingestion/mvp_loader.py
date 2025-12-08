"""
MVP数据加载器 - 支持CSV/Excel/JSON
"""
import pandas as pd
from pathlib import Path
from typing import Union, Dict, Any, Optional
import json

from src.utils.mvp_logger import MVPLogger

# 初始化日志
logger = MVPLogger.setup(Path("logs"))

class DataLoader:
    """MVP数据加载器"""
    
    SUPPORTED_FORMATS = {'.csv', '.xlsx', '.xls', '.json', '.parquet'}
    
    @classmethod
    def load_data(cls, file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
        """
        加载数据文件
        
        Args:
            file_path: 文件路径
            **kwargs: 传递给pandas读取函数的参数
            
        Returns:
            pandas.DataFrame
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"文件不存在: {file_path}")
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 检查文件格式
        suffix = file_path.suffix.lower()
        if suffix not in cls.SUPPORTED_FORMATS:
            logger.error(f"不支持的文件格式: {suffix}")
            raise ValueError(f"不支持的文件格式: {suffix}")
        
        try:
            logger.info(f"开始加载文件: {file_path.name}")
            
            # 根据文件格式选择加载方法
            if suffix == '.csv':
                df = pd.read_csv(file_path, **kwargs)
            elif suffix in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path, **kwargs)
            elif suffix == '.json':
                df = pd.read_json(file_path, **kwargs)
            elif suffix == '.parquet':
                df = pd.read_parquet(file_path, **kwargs)
            else:
                raise ValueError(f"未处理的文件格式: {suffix}")
            
            logger.info(f"成功加载文件: {file_path.name}，形状: {df.shape}")
            logger.debug(f"列名: {list(df.columns)}")
            
            return df
            
        except Exception as e:
            logger.error(f"加载文件失败: {file_path}，错误: {str(e)}")
            raise
    
    @classmethod
    def load_multiple_files(cls, file_paths: list, merge_method: str = 'concat') -> Dict[str, pd.DataFrame]:
        """
        加载多个文件
        
        Args:
            file_paths: 文件路径列表
            merge_method: 合并方法 ('concat', 'dict')
            
        Returns:
            字典 {文件名: DataFrame} 或合并后的DataFrame
        """
        data_frames = {}
        
        for file_path in file_paths:
            try:
                df = cls.load_data(file_path)
                data_frames[Path(file_path).stem] = df
            except Exception as e:
                logger.warning(f"跳过文件 {file_path}: {str(e)}")
                continue
        
        if merge_method == 'concat' and data_frames:
            # 尝试合并所有DataFrame
            try:
                combined = pd.concat(data_frames.values(), ignore_index=True)
                logger.info(f"合并了 {len(data_frames)} 个文件，总形状: {combined.shape}")
                return {"combined": combined}
            except Exception as e:
                logger.warning(f"无法合并DataFrame: {str(e)}")
        
        return data_frames
    
    @classmethod
    def get_file_info(cls, df: pd.DataFrame) -> Dict[str, Any]:
        """
        获取文件基本信息
        
        Args:
            df: pandas DataFrame
            
        Returns:
            文件信息字典
        """
        info = {
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2,
        }
        
        # 数值列统计
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            info["numeric_columns"] = list(numeric_cols)
            info["numeric_stats"] = df[numeric_cols].describe().to_dict()
        
        # 分类列统计
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(categorical_cols) > 0:
            info["categorical_columns"] = list(categorical_cols)
            info["unique_counts"] = {col: df[col].nunique() for col in categorical_cols}
        
        return info


# 实用函数
def create_sample_data() -> pd.DataFrame:
    """
    创建示例数据（用于测试和演示）
    """
    import numpy as np
    from datetime import datetime, timedelta
    
    logger.info("创建示例数据...")
    
    np.random.seed(42)
    dates = [datetime.now() - timedelta(days=i) for i in range(100)]
    
    data = {
        'date': dates,
        'product_id': np.random.choice(['A001', 'A002', 'A003', 'B001', 'B002'], 100),
        'category': np.random.choice(['Electronics', 'Clothing', 'Books', 'Home'], 100),
        'sales': np.random.randint(100, 10000, 100),
        'quantity': np.random.randint(1, 50, 100),
        'price': np.random.uniform(10, 500, 100),
        'customer_id': np.random.randint(1000, 9999, 100),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 100),
        'rating': np.random.uniform(1, 5, 100),
    }
    
    # 添加一些缺失值
    for _ in range(10):
        col = np.random.choice(list(data.keys()))
        idx = np.random.randint(0, 100)
        if isinstance(data[col][idx], (int, float)):
            data[col] = list(data[col])
            data[col][idx] = np.nan
    
    df = pd.DataFrame(data)
    df['revenue'] = df['sales'] * df['price']
    
    logger.info(f"示例数据创建完成，形状: {df.shape}")
    return df