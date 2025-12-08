"""
MVP测试用例
"""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile
import json

from src.data_ingestion.mvp_loader import DataLoader, create_sample_data
from src.analysis.mvp_analyzer import MVPAnalyzer, AnalysisResult
from src.reporting.mvp_reporter import HTMLReportGenerator

@pytest.fixture
def sample_dataframe():
    """创建测试用的DataFrame"""
    return create_sample_data()

@pytest.fixture
def temp_csv():
    """创建临时的CSV文件"""
    df = create_sample_data()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        df.to_csv(f.name, index=False)
        yield f.name
    
    Path(f.name).unlink()

class TestDataLoader:
    """测试数据加载器"""
    
    def test_load_data_from_dataframe(self, sample_dataframe):
        """测试从DataFrame获取信息"""
        info = DataLoader.get_file_info(sample_dataframe)
        
        assert 'shape' in info
        assert 'columns' in info
        assert 'dtypes' in info
        assert isinstance(info['shape'], tuple)
        assert len(info['shape']) == 2
    
    def test_create_sample_data(self):
        """测试创建示例数据"""
        df = create_sample_data()
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert 'sales' in df.columns
        assert 'category' in df.columns
    
    def test_load_csv(self, temp_csv):
        """测试加载CSV文件"""
        df = DataLoader.load_data(temp_csv)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

class TestMVPAnalyzer:
    """测试数据分析器"""
    
    def test_initialization(self, sample_dataframe):
        """测试初始化"""
        analyzer = MVPAnalyzer(sample_dataframe, "test_dataset")
        
        assert analyzer.dataset_name == "test_dataset"
        assert len(analyzer.numeric_cols) > 0
        assert len(analyzer.categorical_cols) > 0
    
    def test_descriptive_statistics(self, sample_dataframe):
        """测试描述性统计"""
        analyzer = MVPAnalyzer(sample_dataframe)
        stats = analyzer.descriptive_statistics()
        
        assert 'dataset_shape' in stats
        assert 'numeric_columns' in stats
        assert 'categorical_columns' in stats
        
        # 检查数值列统计
        if stats['numeric_columns']:
            col = list(stats['numeric_columns'].keys())[0]
            col_stats = stats['numeric_columns'][col]
            
            assert 'mean' in col_stats
            assert 'std' in col_stats
            assert 'median' in col_stats
    
    def test_correlation_analysis(self, sample_dataframe):
        """测试相关性分析"""
        analyzer = MVPAnalyzer(sample_dataframe)
        
        # 添加更多数值列以确保相关性分析可以工作
        sample_dataframe['extra_numeric'] = np.random.randn(len(sample_dataframe))
        
        correlation = analyzer.correlation_analysis()
        
        assert 'correlation_matrix' in correlation
        assert 'method' in correlation
        
        if len(analyzer.numeric_cols) >= 2:
            assert 'strong_correlations' in correlation
    
    def test_data_quality_analysis(self, sample_dataframe):
        """测试数据质量分析"""
        analyzer = MVPAnalyzer(sample_dataframe)
        quality = analyzer.data_quality_analysis()
        
        assert 'completeness' in quality
        assert 'uniqueness' in quality
        assert 'consistency' in quality
        assert 'overall_score' in quality
        
        assert 0 <= quality['overall_score'] <= 1
    
    def test_run_full_analysis(self, sample_dataframe):
        """测试完整分析流程"""
        analyzer = MVPAnalyzer(sample_dataframe, "test_dataset")
        result = analyzer.run_full_analysis()
        
        assert isinstance(result, AnalysisResult)
        assert result.dataset_name == "test_dataset"
        assert result.analysis_type == "full_analysis"
        assert isinstance(result.metrics, dict)
        assert isinstance(result.insights, list)
        assert isinstance(result.recommendations, list)
        
        # 测试序列化
        result_dict = result.to_dict()
        assert isinstance(result_dict, dict)
        
        result_json = result.to_json()
        assert isinstance(result_json, str)
        
        # 解析JSON确保有效
        parsed = json.loads(result_json)
        assert parsed['dataset_name'] == "test_dataset"

class TestHTMLReportGenerator:
    """测试HTML报告生成器"""
    
    def test_report_generation(self, sample_dataframe):
        """测试报告生成"""
        # 创建分析结果
        analyzer = MVPAnalyzer(sample_dataframe, "test_report")
        result = analyzer.run_full_analysis()
        
        # 生成报告
        reporter = HTMLReportGenerator()
        html_content = reporter.generate_report(result)
        
        assert isinstance(html_content, str)
        assert len(html_content) > 0
        
        # 检查是否包含关键元素
        assert '<!DOCTYPE html>' in html_content
        assert '<html' in html_content
        assert '</html>' in html_content
        assert '数据分析报告' in html_content
    
    def test_report_with_output(self, sample_dataframe, tmp_path):
        """测试保存报告到文件"""
        analyzer = MVPAnalyzer(sample_dataframe, "test_report")
        result = analyzer.run_full_analysis()
        
        reporter = HTMLReportGenerator()
        output_file = tmp_path / "test_report.html"
        
        saved_path = reporter.generate_report(result, output_file)
        
        assert saved_path == str(output_file)
        assert output_file.exists()
        assert output_file.stat().st_size > 0
        
        # 读取并验证内容
        content = output_file.read_text(encoding='utf-8')
        assert '数据分析报告' in content

@pytest.mark.integration
class TestIntegration:
    """集成测试"""
    
    def test_end_to_end_analysis(self, tmp_path):
        """端到端测试：从数据到报告"""
        # 1. 创建示例数据
        df = create_sample_data()
        
        # 2. 保存为CSV
        csv_file = tmp_path / "test_data.csv"
        df.to_csv(csv_file, index=False)
        
        # 3. 加载数据
        loaded_df = DataLoader.load_data(csv_file)
        assert loaded_df.shape == df.shape
        
        # 4. 分析数据
        analyzer = MVPAnalyzer(loaded_df, "integration_test")
        result = analyzer.run_full_analysis()
        
        # 5. 生成报告
        reporter = HTMLReportGenerator()
        report_file = tmp_path / "integration_report.html"
        reporter.generate_report(result, report_file)
        
        # 验证结果
        assert report_file.exists()
        assert result.metrics['data_quality']['overall_score'] > 0
        
        print(f"✅ 集成测试通过!")
        print(f"📊 数据集: {result.dataset_name}")
        print(f"📈 质量得分: {result.metrics['data_quality']['overall_score']:.2f}")
        print(f"📄 报告: {report_file}")

if __name__ == '__main__':
    # 运行测试
    pytest.main([__file__, '-v'])