"""
命令行接口 - 提供用户友好的命令行操作
"""
import click
import pandas as pd
from pathlib import Path
from datetime import datetime
import json
import sys

from src.data_ingestion.mvp_loader import DataLoader, create_sample_data
from src.analysis.mvp_analyzer import MVPAnalyzer
from src.reporting.mvp_reporter import HTMLReportGenerator
from src.utils.mvp_logger import MVPLogger

# 配置日志
logger = MVPLogger.setup(Path("logs"))

@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Smart Data Platform - 企业级数据分析平台"""
    click.echo("🚀 启动 Smart Data Platform...")

@cli.command()
@click.option('--input', '-i', 'input_files', multiple=True, help='输入文件路径')
@click.option('--output', '-o', default='reports/', help='输出目录')
@click.option('--sample', is_flag=True, help='使用示例数据')
def analyze(input_files, output, sample):
    """分析数据并生成报告"""
    
    try:
        # 检查输入
        if sample:
            click.echo("📊 使用示例数据...")
            df = create_sample_data()
            dataset_name = "sample_data"
        elif input_files:
            click.echo(f"📁 加载文件: {input_files}")
            data_frames = DataLoader.load_multiple_files(input_files)
            
            if not data_frames:
                click.echo("❌ 没有成功加载任何文件", err=True)
                return
            
            # 使用第一个DataFrame
            dataset_name = list(data_frames.keys())[0]
            df = data_frames[dataset_name]
            
            if isinstance(df, dict):  # 如果是合并后的数据
                df = df.get("combined")
        else:
            click.echo("❌ 请提供输入文件或使用 --sample 选项", err=True)
            return
        
        # 创建输出目录
        output_path = Path(output)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 执行分析
        click.echo("🔍 开始数据分析...")
        analyzer = MVPAnalyzer(df, dataset_name)
        result = analyzer.run_full_analysis()
        
        # 生成可视化图表
        click.echo("📈 生成可视化图表...")
        analyzer.create_visualizations(output_path / "visualizations")
        
        # 生成HTML报告
        click.echo("📄 生成HTML报告...")
        reporter = HTMLReportGenerator()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = output_path / f"analysis_report_{timestamp}.html"
        
        reporter.generate_report(result, report_file)
        
        # 保存原始结果
        json_file = output_path / f"analysis_result_{timestamp}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, indent=2, default=str)
        
        # 显示结果摘要
        click.echo("\n" + "="*50)
        click.echo("✅ 分析完成!")
        click.echo("="*50)
        click.echo(f"📊 数据集: {result.dataset_name}")
        click.echo(f"📈 形状: {result.metrics.get('descriptive_statistics', {}).get('dataset_shape', 'N/A')}")
        click.echo(f"🔍 洞察数: {len(result.insights)}")
        click.echo(f"💡 建议数: {len(result.recommendations)}")
        click.echo(f"📄 HTML报告: {report_file}")
        click.echo(f"📊 可视化图表: {output_path / 'visualizations'}")
        click.echo(f"📝 原始数据: {json_file}")
        click.echo("="*50)
        
    except Exception as e:
        logger.error(f"分析失败: {str(e)}")
        click.echo(f"❌ 分析失败: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--format', '-f', default='csv', help='数据格式 (csv, excel, json)')
@click.option('--rows', '-r', default=1000, help='生成的行数')
@click.option('--output', '-o', default='data/', help='输出目录')
def generate_sample(format, rows, output):
    """生成示例数据"""
    
    try:
        output_path = Path(output)
        output_path.mkdir(parents=True, exist_ok=True)
        
        click.echo(f"📊 生成 {rows} 行示例数据...")
        
        # 这里简化，实际可以生成更多样化的数据
        df = create_sample_data()
        
        # 根据格式保存
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format.lower() == 'csv':
            file_path = output_path / f"sample_data_{timestamp}.csv"
            df.to_csv(file_path, index=False, encoding='utf-8')
        elif format.lower() == 'excel':
            file_path = output_path / f"sample_data_{timestamp}.xlsx"
            df.to_excel(file_path, index=False)
        elif format.lower() == 'json':
            file_path = output_path / f"sample_data_{timestamp}.json"
            df.to_json(file_path, orient='records', indent=2)
        else:
            click.echo(f"❌ 不支持的格式: {format}", err=True)
            return
        
        click.echo(f"✅ 示例数据已生成: {file_path}")
        click.echo(f"📊 数据形状: {df.shape}")
        click.echo(f"📋 列名: {', '.join(df.columns.tolist())}")
        
    except Exception as e:
        logger.error(f"生成示例数据失败: {str(e)}")
        click.echo(f"❌ 生成失败: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('file_path')
def info(file_path):
    """查看数据文件信息"""
    
    try:
        if not Path(file_path).exists():
            click.echo(f"❌ 文件不存在: {file_path}", err=True)
            return
        
        click.echo(f"📁 分析文件: {file_path}")
        
        df = DataLoader.load_data(file_path)
        file_info = DataLoader.get_file_info(df)
        
        click.echo("\n" + "="*50)
        click.echo("📊 文件信息")
        click.echo("="*50)
        click.echo(f"📈 形状: {file_info['shape']}")
        click.echo(f"🏷️  列数: {len(file_info['columns'])}")
        click.echo(f"💾 内存占用: {file_info['memory_usage_mb']:.2f} MB")
        click.echo(f"❓ 缺失值总数: {sum(file_info['missing_values'].values())}")
        
        if file_info.get('numeric_columns'):
            click.echo(f"🔢 数值列: {len(file_info['numeric_columns'])}")
        
        if file_info.get('categorical_columns'):
            click.echo(f"🏷️  分类列: {len(file_info['categorical_columns'])}")
        
        click.echo("\n📋 列名:")
        for i, col in enumerate(file_info['columns'], 1):
            dtype = file_info['dtypes'].get(col, 'unknown')
            missing = file_info['missing_values'].get(col, 0)
            click.echo(f"  {i:2d}. {col} ({dtype}) - 缺失: {missing}")
        
        click.echo("="*50)
        
    except Exception as e:
        logger.error(f"获取文件信息失败: {str(e)}")
        click.echo(f"❌ 失败: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
def version():
    """显示版本信息"""
    click.echo("Smart Data Platform v0.1.0")
    click.echo("企业级数据分析平台")
    click.echo("作者: Your Name")
    click.echo("GitHub: https://github.com/yourusername/smart-data-platform")

if __name__ == '__main__':
    cli()