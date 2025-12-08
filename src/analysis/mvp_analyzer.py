"""
MVP数据分析器 - 核心分析功能
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, asdict
import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

from src.utils.mvp_logger import MVPLogger

logger = MVPLogger.setup(Path("logs"))

@dataclass
class AnalysisResult:
    """分析结果数据类"""
    dataset_name: str
    analysis_type: str
    timestamp: str
    metrics: Dict[str, Any]
    insights: List[str]
    recommendations: List[str]
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)

class MVPAnalyzer:
    """MVP数据分析器"""
    
    def __init__(self, df: pd.DataFrame, dataset_name: str = "dataset"):
        self.df = df
        self.dataset_name = dataset_name
        self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        logger.info(f"初始化分析器，数据集: {dataset_name}")
        logger.info(f"数值列: {len(self.numeric_cols)}，分类列: {len(self.categorical_cols)}")
    
    def run_full_analysis(self) -> AnalysisResult:
        """
        运行完整分析流程
        
        Returns:
            AnalysisResult 对象
        """
        logger.info(f"开始完整分析: {self.dataset_name}")
        
        # 收集所有分析结果
        all_metrics = {}
        all_insights = []
        
        # 1. 描述性统计
        desc_stats = self.descriptive_statistics()
        all_metrics.update({"descriptive_statistics": desc_stats})
        all_insights.extend(self._extract_insights_from_stats(desc_stats))
        
        # 2. 相关性分析
        if len(self.numeric_cols) >= 2:
            correlation = self.correlation_analysis()
            all_metrics.update({"correlation_analysis": correlation})
            all_insights.extend(self._extract_insights_from_correlation(correlation))
        
        # 3. 数据质量分析
        quality = self.data_quality_analysis()
        all_metrics.update({"data_quality": quality})
        all_insights.extend(self._extract_insights_from_quality(quality))
        
        # 4. 异常值检测
        outliers = self.outlier_detection()
        all_metrics.update({"outlier_analysis": outliers})
        
        # 5. 分布分析
        distributions = self.distribution_analysis()
        all_metrics.update({"distributions": distributions})
        
        # 生成建议
        recommendations = self.generate_recommendations(all_metrics)
        
        result = AnalysisResult(
            dataset_name=self.dataset_name,
            analysis_type="full_analysis",
            timestamp=datetime.now().isoformat(),
            metrics=all_metrics,
            insights=all_insights[:10],  # 限制为前10个洞察
            recommendations=recommendations
        )
        
        logger.info(f"分析完成，生成 {len(all_insights)} 个洞察")
        return result
    
    def descriptive_statistics(self) -> Dict:
        """描述性统计"""
        logger.debug("计算描述性统计")
        
        stats = {}
        
        # 整体统计
        stats["dataset_shape"] = self.df.shape
        stats["total_missing"] = int(self.df.isnull().sum().sum())
        stats["memory_usage_mb"] = float(self.df.memory_usage(deep=True).sum() / 1024**2)
        
        # 数值列统计
        numeric_stats = {}
        for col in self.numeric_cols:
            series = self.df[col].dropna()
            if len(series) > 0:
                numeric_stats[col] = {
                    "count": int(series.count()),
                    "mean": float(series.mean()),
                    "std": float(series.std()),
                    "min": float(series.min()),
                    "25%": float(series.quantile(0.25)),
                    "median": float(series.median()),
                    "75%": float(series.quantile(0.75)),
                    "max": float(series.max()),
                    "skewness": float(series.skew()),
                    "kurtosis": float(series.kurtosis()),
                    "missing": int(self.df[col].isnull().sum()),
                    "missing_percentage": float(self.df[col].isnull().sum() / len(self.df))
                }
        
        stats["numeric_columns"] = numeric_stats
        
        # 分类列统计
        categorical_stats = {}
        for col in self.categorical_cols:
            series = self.df[col].dropna()
            if len(series) > 0:
                categorical_stats[col] = {
                    "unique_count": int(series.nunique()),
                    "top_value": str(series.mode().iloc[0]) if not series.mode().empty else None,
                    "top_frequency": int(series.value_counts().iloc[0]) if len(series) > 0 else 0,
                    "missing": int(self.df[col].isnull().sum()),
                    "missing_percentage": float(self.df[col].isnull().sum() / len(self.df))
                }
        
        stats["categorical_columns"] = categorical_stats
        
        return stats
    
    def correlation_analysis(self, method: str = 'pearson') -> Dict:
        """相关性分析"""
        logger.debug("进行相关性分析")
        
        if len(self.numeric_cols) < 2:
            return {"error": "需要至少2个数值列进行相关性分析"}
        
        # 计算相关系数矩阵
        corr_matrix = self.df[self.numeric_cols].corr(method=method)
        
        # 找出强相关关系
        strong_correlations = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i + 1, len(corr_matrix.columns)):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                corr_value = corr_matrix.iloc[i, j]
                
                if abs(corr_value) > 0.7:
                    strong_correlations.append({
                        "variable1": col1,
                        "variable2": col2,
                        "correlation": float(corr_value),
                        "strength": "strong" if abs(corr_value) > 0.8 else "moderate"
                    })
        
        return {
            "correlation_matrix": corr_matrix.to_dict(),
            "strong_correlations": strong_correlations,
            "method": method
        }
    
    def data_quality_analysis(self) -> Dict:
        """数据质量分析"""
        logger.debug("进行数据质量分析")
        
        quality_metrics = {}
        
        # 完整性分析
        missing_by_column = {}
        total_cells = self.df.size
        total_missing = 0
        
        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()
            if missing_count > 0:
                missing_by_column[col] = {
                    "count": int(missing_count),
                    "percentage": float(missing_count / len(self.df))
                }
                total_missing += missing_count
        
        quality_metrics["completeness"] = {
            "total_missing": int(total_missing),
            "missing_percentage": float(total_missing / total_cells),
            "missing_by_column": missing_by_column
        }
        
        # 唯一性分析
        duplicate_rows = self.df.duplicated().sum()
        quality_metrics["uniqueness"] = {
            "duplicate_rows": int(duplicate_rows),
            "duplicate_percentage": float(duplicate_rows / len(self.df))
        }
        
        # 一致性检查
        consistency_issues = []
        
        # 检查数据类型
        for col in self.df.columns:
            unique_types = self.df[col].apply(type).nunique()
            if unique_types > 1:
                consistency_issues.append({
                    "column": col,
                    "issue": "mixed_data_types",
                    "unique_types": int(unique_types)
                })
        
        quality_metrics["consistency"] = {
            "issues": consistency_issues,
            "issue_count": len(consistency_issues)
        }
        
        # 计算综合质量分数
        completeness_score = 1 - quality_metrics["completeness"]["missing_percentage"]
        uniqueness_score = 1 - quality_metrics["uniqueness"]["duplicate_percentage"]
        consistency_score = 1 - (len(consistency_issues) / len(self.df.columns))
        
        quality_metrics["overall_score"] = float(
            (completeness_score * 0.5 + uniqueness_score * 0.3 + consistency_score * 0.2)
        )
        
        return quality_metrics
    
    def outlier_detection(self, method: str = 'iqr') -> Dict:
        """异常值检测"""
        logger.debug("检测异常值")
        
        outliers = {}
        
        for col in self.numeric_cols:
            series = self.df[col].dropna()
            if len(series) < 10:  # 样本太少不检测
                continue
            
            if method == 'iqr':
                Q1 = series.quantile(0.25)
                Q3 = series.quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outlier_mask = (self.df[col] < lower_bound) | (self.df[col] > upper_bound)
                outlier_count = outlier_mask.sum()
                
                if outlier_count > 0:
                    outliers[col] = {
                        "method": "iqr",
                        "outlier_count": int(outlier_count),
                        "outlier_percentage": float(outlier_count / len(self.df)),
                        "lower_bound": float(lower_bound),
                        "upper_bound": float(upper_bound)
                    }
        
        return {"outliers": outliers, "method": method}
    
    def distribution_analysis(self) -> Dict:
        """分布分析"""
        logger.debug("分析数据分布")
        
        distributions = {}
        
        for col in self.numeric_cols[:5]:  # 限制分析列数
            series = self.df[col].dropna()
            
            if len(series) >= 10:
                # 基本分布统计
                distributions[col] = {
                    "skewness": float(series.skew()),
                    "kurtosis": float(series.kurtosis()),
                    "is_normal": abs(series.skew()) < 1 and abs(series.kurtosis()) < 1,
                    "range": float(series.max() - series.min()),
                    "cv": float(series.std() / series.mean() if series.mean() != 0 else 0)  # 变异系数
                }
        
        return distributions
    
    def generate_recommendations(self, metrics: Dict) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        # 基于数据质量的建议
        quality = metrics.get("data_quality", {})
        if quality.get("overall_score", 0) < 0.7:
            recommendations.append("数据质量较低，建议进行数据清洗")
        
        # 基于缺失值的建议
        completeness = quality.get("completeness", {})
        missing_by_column = completeness.get("missing_by_column", {})
        
        for col, info in missing_by_column.items():
            if info["percentage"] > 0.2:
                recommendations.append(f"列 '{col}' 缺失值较多 ({info['percentage']:.1%})，建议检查数据源或使用填充策略")
            elif info["percentage"] > 0.05:
                recommendations.append(f"列 '{col}' 有少量缺失值，可以使用均值/中位数填充")
        
        # 基于异常值的建议
        outliers = metrics.get("outlier_analysis", {}).get("outliers", {})
        for col, info in outliers.items():
            if info["outlier_percentage"] > 0.1:
                recommendations.append(f"列 '{col}' 异常值较多 ({info['outlier_percentage']:.1%})，建议进行异常值处理")
        
        # 基于相关性的建议
        correlation = metrics.get("correlation_analysis", {})
        strong_correlations = correlation.get("strong_correlations", [])
        if len(strong_correlations) > 0:
            recommendations.append("发现强相关关系，可用于特征工程或降维")
        
        return recommendations[:5]  # 返回前5个建议
    
    def _extract_insights_from_stats(self, stats: Dict) -> List[str]:
        """从统计信息中提取洞察"""
        insights = []
        
        numeric_stats = stats.get("numeric_columns", {})
        
        for col, col_stats in numeric_stats.items():
            # 偏度洞察
            skewness = col_stats.get("skewness", 0)
            if abs(skewness) > 1:
                direction = "右偏" if skewness > 0 else "左偏"
                insights.append(f"列 '{col}' 分布{direction} (偏度: {skewness:.2f})")
            
            # 异常值洞察
            if col_stats.get("max", 0) / max(col_stats.get("mean", 1), 1) > 10:
                insights.append(f"列 '{col}' 最大值远大于平均值，可能存在异常值")
        
        return insights
    
    def _extract_insights_from_correlation(self, correlation: Dict) -> List[str]:
        """从相关性分析中提取洞察"""
        insights = []
        
        strong_correlations = correlation.get("strong_correlations", [])
        
        for corr in strong_correlations:
            var1 = corr["variable1"]
            var2 = corr["variable2"]
            corr_value = corr["correlation"]
            strength = corr["strength"]
            
            insights.append(f"'{var1}' 和 '{var2}' 有{strength}相关性 ({corr_value:.2f})")
        
        return insights
    
    def _extract_insights_from_quality(self, quality: Dict) -> List[str]:
        """从质量分析中提取洞察"""
        insights = []
        
        overall_score = quality.get("overall_score", 0)
        if overall_score < 0.7:
            insights.append(f"数据质量需要改进 (得分: {overall_score:.2f})")
        
        completeness = quality.get("completeness", {})
        missing_by_column = completeness.get("missing_by_column", {})
        
        for col, info in missing_by_column.items():
            if info["percentage"] > 0.3:
                insights.append(f"列 '{col}' 缺失严重 ({info['percentage']:.1%})")
        
        uniqueness = quality.get("uniqueness", {})
        duplicate_percentage = uniqueness.get("duplicate_percentage", 0)
        if duplicate_percentage > 0.1:
            insights.append(f"数据中存在 {duplicate_percentage:.1%} 的重复行")
        
        return insights
    
    def create_visualizations(self, output_dir: str = "reports/visualizations"):
        """创建可视化图表"""
        import matplotlib.pyplot as plt
        import seaborn as sns
        
        from pathlib import Path
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"创建可视化图表到: {output_path}")
        
        # 设置中文字体（如果需要）
        try:
            plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
            plt.rcParams['axes.unicode_minus'] = False
        except:
            pass
        
        # 1. 相关性热图
        if len(self.numeric_cols) >= 2:
            plt.figure(figsize=(10, 8))
            corr_matrix = self.df[self.numeric_cols].corr()
            sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap='coolwarm', center=0)
            plt.title('Correlation Matrix')
            plt.tight_layout()
            plt.savefig(output_path / 'correlation_heatmap.png', dpi=300)
            plt.close()
        
        # 2. 数值列分布图（前4个）
        numeric_to_plot = self.numeric_cols[:4]
        if numeric_to_plot:
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            axes = axes.flatten()
            
            for idx, col in enumerate(numeric_to_plot):
                if idx < len(axes):
                    axes[idx].hist(self.df[col].dropna(), bins=30, alpha=0.7, edgecolor='black')
                    axes[idx].set_title(f'Distribution of {col}')
                    axes[idx].set_xlabel(col)
                    axes[idx].set_ylabel('Frequency')
            
            plt.tight_layout()
            plt.savefig(output_path / 'distributions.png', dpi=300)
            plt.close()
        
        # 3. 箱线图（异常值检测）
        if len(self.numeric_cols) > 0:
            plt.figure(figsize=(12, 6))
            self.df[self.numeric_cols[:5]].boxplot()
            plt.title('Box Plots - Outlier Detection')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig(output_path / 'box_plots.png', dpi=300)
            plt.close()
        
        # 4. 缺失值热图
        if self.df.isnull().sum().sum() > 0:
            plt.figure(figsize=(10, 6))
            sns.heatmap(self.df.isnull(), cbar=False, cmap='viridis')
            plt.title('Missing Values Heatmap')
            plt.tight_layout()
            plt.savefig(output_path / 'missing_values_heatmap.png', dpi=300)
            plt.close()
        
        logger.info("可视化图表创建完成")