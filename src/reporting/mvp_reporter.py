"""
MVP报告生成器 - 生成美观的HTML报告
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import base64
import json

from src.utils.mvp_logger import MVPLogger

logger = MVPLogger.setup(Path("logs"))

class HTMLReportGenerator:
    """HTML报告生成器"""
    
    def __init__(self, template_path: str = None):
        self.template = self._get_default_template()
        
    def generate_report(self, analysis_result: Any, output_path: str = None) -> str:
        """
        生成HTML报告
        
        Args:
            analysis_result: AnalysisResult 对象
            output_path: 输出路径
            
        Returns:
            生成的HTML内容
        """
        logger.info(f"生成HTML报告: {analysis_result.dataset_name}")
        
        # 准备数据
        report_data = self._prepare_report_data(analysis_result)
        
        # 渲染模板
        html_content = self._render_template(report_data)
        
        # 保存文件
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"报告已保存到: {output_path}")
            return str(output_path)
        
        return html_content
    
    def _prepare_report_data(self, analysis_result: Any) -> Dict[str, Any]:
        """准备报告数据"""
        # 转换分析结果为字典
        if hasattr(analysis_result, 'to_dict'):
            result_dict = analysis_result.to_dict()
        else:
            result_dict = dict(analysis_result)
        
        # 格式化数字
        result_dict = self._format_numbers(result_dict)
        
        # 添加报告元数据
        result_dict.update({
            "report_generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "report_version": "1.0.0",
            "total_insights": len(result_dict.get("insights", [])),
            "total_recommendations": len(result_dict.get("recommendations", [])),
        })
        
        return result_dict
    
    def _format_numbers(self, data: Any) -> Any:
        """递归格式化数字"""
        if isinstance(data, dict):
            return {k: self._format_numbers(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._format_numbers(item) for item in data]
        elif isinstance(data, float):
            return round(data, 4)
        else:
            return data
    
    def _render_template(self, data: Dict) -> str:
        """渲染HTML模板"""
        # 动态生成HTML
        html = f"""
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>数据分析报告 - {data.get('dataset_name', '数据集')}</title>
            <style>
                {self._get_css_styles()}
            </style>
        </head>
        <body>
            {self._generate_header(data)}
            {self._generate_summary(data)}
            {self._generate_insights(data)}
            {self._generate_statistics(data)}
            {self._generate_quality_analysis(data)}
            {self._generate_recommendations(data)}
            {self._generate_footer(data)}
        </body>
        </html>
        """
        
        return html
    
    def _get_css_styles(self) -> str:
        """获取CSS样式"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .report-card {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
            border-left: 5px solid #4a6fa5;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        
        .report-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.12);
        }
        
        .report-header {
            text-align: center;
            margin-bottom: 40px;
            padding: 40px;
            background: linear-gradient(135deg, #2c3e50, #4a6fa5);
            color: white;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
        }
        
        .report-header h1 {
            font-size: 2.5rem;
            margin-bottom: 15px;
            font-weight: 600;
        }
        
        .report-header .subtitle {
            font-size: 1.2rem;
            opacity: 0.9;
        }
        
        .section-title {
            color: #2c3e50;
            border-bottom: 2px solid #4a6fa5;
            padding-bottom: 10px;
            margin-bottom: 25px;
            font-size: 1.8rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .section-title::before {
            content: "▶";
            color: #4a6fa5;
        }
        
        .insight-item {
            background: linear-gradient(to right, #f8f9fa, #e9ecef);
            border-left: 4px solid #4a6fa5;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
            display: flex;
            align-items: flex-start;
            gap: 15px;
        }
        
        .insight-item::before {
            content: "💡";
            font-size: 1.2rem;
        }
        
        .recommendation-item {
            background: linear-gradient(to right, #fff3cd, #ffeaa7);
            border-left: 4px solid #f39c12;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 8px;
            display: flex;
            align-items: flex-start;
            gap: 15px;
        }
        
        .recommendation-item::before {
            content: "✅";
            font-size: 1.2rem;
        }
        
        .metric-card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            border: 1px solid #dee2e6;
            transition: all 0.3s ease;
        }
        
        .metric-card:hover {
            background: #e9ecef;
            transform: scale(1.02);
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #2c3e50;
            margin: 10px 0;
        }
        
        .metric-label {
            color: #6c757d;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            font-size: 0.95rem;
        }
        
        table th {
            background: #2c3e50;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }
        
        table td {
            padding: 12px 15px;
            border-bottom: 1px solid #dee2e6;
        }
        
        table tr:hover {
            background: #f8f9fa;
        }
        
        .quality-badge {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            margin-left: 10px;
        }
        
        .quality-excellent {
            background: #d4edda;
            color: #155724;
        }
        
        .quality-good {
            background: #cce5ff;
            color: #004085;
        }
        
        .quality-fair {
            background: #fff3cd;
            color: #856404;
        }
        
        .quality-poor {
            background: #f8d7da;
            color: #721c24;
        }
        
        .stat-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        
        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #6c757d;
            font-size: 0.9rem;
            border-top: 1px solid #dee2e6;
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .report-header h1 {
                font-size: 2rem;
            }
            
            .stat-grid {
                grid-template-columns: 1fr;
            }
        }
        """
    
    def _generate_header(self, data: Dict) -> str:
        """生成报告头部"""
        quality_score = data.get('metrics', {}).get('data_quality', {}).get('overall_score', 0)
        
        if quality_score >= 0.9:
            quality_class = "quality-excellent"
            quality_text = "优秀"
        elif quality_score >= 0.7:
            quality_class = "quality-good"
            quality_text = "良好"
        elif quality_score >= 0.5:
            quality_class = "quality-fair"
            quality_text = "一般"
        else:
            quality_class = "quality-poor"
            quality_text = "需改进"
        
        return f"""
        <div class="report-header">
            <h1>📊 数据分析报告</h1>
            <p class="subtitle">数据集: {data.get('dataset_name', '未命名')}</p>
            <p class="subtitle">生成时间: {data.get('report_generated_at', '未知')}</p>
            <p class="subtitle">
                数据质量: 
                <span class="quality-badge {quality_class}">
                    {quality_text} ({quality_score:.2f})
                </span>
            </p>
        </div>
        """
    
    def _generate_summary(self, data: Dict) -> str:
        """生成摘要部分"""
        metrics = data.get('metrics', {})
        dataset_shape = metrics.get('descriptive_statistics', {}).get('dataset_shape', (0, 0))
        
        return f"""
        <div class="report-card">
            <h2 class="section-title">📋 执行摘要</h2>
            <div class="stat-grid">
                <div class="metric-card">
                    <div class="metric-label">总行数</div>
                    <div class="metric-value">{dataset_shape[0] if dataset_shape else 0}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">总列数</div>
                    <div class="metric-value">{dataset_shape[1] if dataset_shape else 0}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">数据质量</div>
                    <div class="metric-value">
                        {metrics.get('data_quality', {}).get('overall_score', 0):.2f}
                    </div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">关键洞察</div>
                    <div class="metric-value">{data.get('total_insights', 0)}</div>
                </div>
            </div>
        </div>
        """
    
    def _generate_insights(self, data: Dict) -> str:
        """生成洞察部分"""
        insights = data.get('insights', [])
        
        if not insights:
            return ""
        
        insights_html = "".join([
            f'<div class="insight-item">{insight}</div>'
            for insight in insights[:5]  # 显示前5个洞察
        ])
        
        return f"""
        <div class="report-card">
            <h2 class="section-title">💡 关键洞察</h2>
            {insights_html}
        </div>
        """
    
    def _generate_statistics(self, data: Dict) -> str:
        """生成统计部分"""
        metrics = data.get('metrics', {})
        stats = metrics.get('descriptive_statistics', {})
        numeric_stats = stats.get('numeric_columns', {})
        
        if not numeric_stats:
            return ""
        
        # 创建表格
        table_rows = []
        for col, col_stats in list(numeric_stats.items())[:5]:  # 显示前5个数值列
            table_rows.append(f"""
                <tr>
                    <td><strong>{col}</strong></td>
                    <td>{col_stats.get('count', '')}</td>
                    <td>{col_stats.get('mean', '')}</td>
                    <td>{col_stats.get('std', '')}</td>
                    <td>{col_stats.get('min', '')}</td>
                    <td>{col_stats.get('median', '')}</td>
                    <td>{col_stats.get('max', '')}</td>
                </tr>
            """)
        
        table_html = "".join(table_rows)
        
        return f"""
        <div class="report-card">
            <h2 class="section-title">📈 描述性统计</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>列名</th>
                            <th>样本数</th>
                            <th>平均值</th>
                            <th>标准差</th>
                            <th>最小值</th>
                            <th>中位数</th>
                            <th>最大值</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_html}
                    </tbody>
                </table>
            </div>
        </div>
        """
    
    def _generate_quality_analysis(self, data: Dict) -> str:
        """生成质量分析部分"""
        metrics = data.get('metrics', {})
        quality = metrics.get('data_quality', {})
        completeness = quality.get('completeness', {})
        
        if not completeness:
            return ""
        
        total_missing = completeness.get('total_missing', 0)
        missing_percentage = completeness.get('missing_percentage', 0)
        missing_by_column = completeness.get('missing_by_column', {})
        
        # 创建缺失值表格
        missing_rows = []
        for col, info in list(missing_by_column.items())[:5]:  # 显示前5个
            missing_rows.append(f"""
                <tr>
                    <td><strong>{col}</strong></td>
                    <td>{info.get('count', 0)}</td>
                    <td>{info.get('percentage', 0):.1%}</td>
                </tr>
            """)
        
        missing_table = "".join(missing_rows)
        
        return f"""
        <div class="report-card">
            <h2 class="section-title">🔍 数据质量分析</h2>
            <div class="stat-grid">
                <div class="metric-card">
                    <div class="metric-label">总缺失值</div>
                    <div class="metric-value">{total_missing}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">缺失率</div>
                    <div class="metric-value">{missing_percentage:.1%}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">质量得分</div>
                    <div class="metric-value">{quality.get('overall_score', 0):.2f}</div>
                </div>
            </div>
            
            <h3 style="margin-top: 25px; margin-bottom: 15px; color: #495057;">缺失值详情</h3>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>列名</th>
                            <th>缺失数量</th>
                            <th>缺失比例</th>
                        </tr>
                    </thead>
                    <tbody>
                        {missing_table}
                    </tbody>
                </table>
            </div>
        </div>
        """
    
    def _generate_recommendations(self, data: Dict) -> str:
        """生成建议部分"""
        recommendations = data.get('recommendations', [])
        
        if not recommendations:
            return ""
        
        recommendations_html = "".join([
            f'<div class="recommendation-item">{rec}</div>'
            for rec in recommendations
        ])
        
        return f"""
        <div class="report-card">
            <h2 class="section-title">✅ 改进建议</h2>
            {recommendations_html}
        </div>
        """
    
    def _generate_footer(self, data: Dict) -> str:
        """生成页脚"""
        return f"""
        <div class="footer">
            <p>本报告由 Smart Data Platform MVP 自动生成</p>
            <p>版本: {data.get('report_version', '1.0.0')} | 报告ID: {data.get('timestamp', '').replace(':', '-')}</p>
            <p>© {datetime.now().year} Smart Data Platform. 保留所有权利.</p>
        </div>
        """
    
    def _get_default_template(self) -> str:
        """获取默认模板"""
        return """
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>数据分析报告</title>
            <style>
                /* CSS样式将在运行时插入 */
            </style>
        </head>
        <body>
            <div class="container">
                <!-- 内容将在运行时生成 -->
            </div>
        </body>
        </html>
        """