"""
MVP配置 - 最小化配置，便于快速开始
"""
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseSettings, Field

class MVPConfig(BaseSettings):
    """MVP配置"""
    
    # 项目配置
    project_name: str = "Smart Data Platform MVP"
    environment: str = "development"
    
    # 路径配置
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = base_dir / "data"
    logs_dir: Path = base_dir / "logs"
    reports_dir: Path = base_dir / "reports"
    
    # 数据文件配置
    input_files: List[str] = Field(default=["sample_data.csv"])
    file_encoding: str = "utf-8"
    
    # 分析配置
    analysis_types: List[str] = Field(default=["descriptive", "correlation", "distribution"])
    outlier_method: str = "iqr"
    correlation_threshold: float = 0.7
    
    # 报告配置
    report_format: str = "html"  # html, markdown, json
    include_charts: bool = True
    chart_theme: str = "plotly_white"
    
    # 日志配置
    log_level: str = "INFO"
    log_format: str = "{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# 全局配置实例
config = MVPConfig()