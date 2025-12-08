"""
MVP日志系统 - 简单但功能完整
"""
import sys
from pathlib import Path
from loguru import logger
import json
from datetime import datetime

class MVPLogger:
    """MVP日志记录器"""
    
    @classmethod
    def setup(cls, log_dir: Path, level: str = "INFO"):
        """配置日志系统"""
        
        # 确保日志目录存在
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # 移除默认handler
        logger.remove()
        
        # 控制台输出（彩色，适合开发）
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                   "<level>{level: <8}</level> | "
                   "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                   "<level>{message}</level>",
            level=level,
            colorize=True
        )
        
        # 文件输出（JSON格式，适合生产）
        log_file = log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        logger.add(
            log_file,
            format=cls._json_formatter,
            level="DEBUG",
            rotation="00:00",  # 每天轮转
            retention="30 days",
            compression="zip",
            serialize=True
        )
        
        return logger
    
    @staticmethod
    def _json_formatter(record: dict) -> str:
        """JSON格式化器"""
        log_entry = {
            "timestamp": record["time"].isoformat(),
            "level": record["level"].name,
            "message": record["message"],
            "module": record["name"],
            "function": record["function"],
            "line": record["line"],
            "process": record["process"].id,
            "thread": record["thread"].id,
        }
        
        # 添加extra字段
        if record.get("extra"):
            log_entry["extra"] = record["extra"]
        
        return json.dumps(log_entry)