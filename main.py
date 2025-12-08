"""
主程序入口
支持多种运行方式：CLI、Web界面、直接运行
"""
import sys
import click
from pathlib import Path

# 添加src到Python路径
sys.path.insert(0, str(Path(__file__).parent))

def run_cli():
    """运行命令行接口"""
    from src.cli import cli
    cli()

def run_web():
    """运行Web界面"""
    try:
        from src.web.app import app
        import uvicorn
        
        print("🌐 启动Web界面...")
        print("📊 访问 http://localhost:8000")
        print("📚 API文档: http://localhost:8000/docs")
        
        uvicorn.run(app, host="0.0.0.0", port=8000)
    except ImportError:
        print("❌ 未安装Web依赖，请安装: pip install fastapi uvicorn")
        print("   或运行: pip install -e .[web]")
        sys.exit(1)

def run_sample_analysis():
    """运行示例分析"""
    print("🔍 运行示例分析...")
    
    from src.data_ingestion.mvp_loader import create_sample_data
    from src.analysis.mvp_analyzer import MVPAnalyzer
    from src.reporting.mvp_reporter import HTMLReportGenerator
    
    # 创建示例数据
    df = create_sample_data()
    print(f"📊 示例数据创建完成，形状: {df.shape}")
    
    # 分析数据
    analyzer = MVPAnalyzer(df, "示例数据")
    result = analyzer.run_full_analysis()
    
    # 生成可视化
    analyzer.create_visualizations("reports/visualizations")
    
    # 生成报告
    reporter = HTMLReportGenerator()
    report_path = "reports/sample_analysis.html"
    reporter.generate_report(result, report_path)
    
    print(f"✅ 分析完成!")
    print(f"📄 报告已生成: {report_path}")
    print(f"📊 可视化图表: reports/visualizations/")
    print(f"💡 发现 {len(result.insights)} 个洞察")
    print(f"✅ 生成 {len(result.recommendations)} 个建议")

def show_help():
    """显示帮助信息"""
    print("""
    Smart Data Platform - 企业级数据分析平台
    
    使用方式:
    
    1. 命令行接口:
       python main.py cli [命令] [选项]
    
    2. Web界面:
       python main.py web
    
    3. 示例分析:
       python main.py sample
    
    4. 帮助:
       python main.py help
    
    示例:
       python main.py cli analyze --sample
       python main.py cli info data/sample.csv
       python main.py web
    """)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "cli":
        # 移除'main.py cli'，只保留CLI命令
        sys.argv = sys.argv[1:]
        run_cli()
    elif command == "web":
        run_web()
    elif command == "sample":
        run_sample_analysis()
    elif command in ["help", "--help", "-h"]:
        show_help()
    else:
        print(f"❌ 未知命令: {command}")
        show_help()
        sys.exit(1)