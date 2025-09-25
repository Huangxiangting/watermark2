import os
import sys
import shutil
from PyInstaller.__main__ import run as run_pyinstaller

# 确保中文显示正常
sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

def build_exe():
    # 版本号定义
    version = "1.0"
    
    # 清理旧的构建文件
    for folder in ['build', 'dist', '__pycache__']:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f'清理文件夹: {folder}')
    
    # 清理旧的spec文件
    if os.path.exists('main.spec'):
        os.remove('main.spec')
        print('清理旧的spec文件')
    
    # 构建参数
    args = [
        'main.py',  # 主程序文件
        '--onefile',  # 生成单个可执行文件
        '--windowed',  # 不显示控制台窗口
        f'--name=watermark_app_v{version}',  # 输出文件名，包含版本号
        '--icon=icon.ico',  # 图标文件（如果有的话）
        '--add-data=requirements.txt;.',  # 包含依赖文件
        '--clean',  # 清理临时文件
    ]
    
    # 检查是否有icon.ico文件
    if not os.path.exists('icon.ico'):
        # 如果没有图标文件，移除该参数
        args.remove('--icon=icon.ico')
        print('警告: 未找到图标文件icon.ico，将使用默认图标')
    
    print('开始构建EXE文件...')
    print(f'PyInstaller参数: {args}')
    
    try:
        # 运行PyInstaller
        run_pyinstaller(args)
        
        # 检查构建是否成功
        exe_path = f'dist/watermark_app_v{version}.exe'
        if os.path.exists(exe_path):
            print(f'\n构建成功！可执行文件位于: {exe_path}')
            
            # 创建发布目录
            if not os.path.exists('release'):
                os.makedirs('release')
            
            # 复制可执行文件到release目录
            shutil.copy2(exe_path, 'release/')
            print(f'已将{exe_path}复制到release目录')
            
            # 复制README.md到release目录
            if os.path.exists('README.md'):
                shutil.copy2('README.md', 'release/')
                print('已将README.md复制到release目录')
            
            print('\n发布准备完成！release目录包含了所有需要的文件。')
        else:
            print('构建失败！未找到生成的可执行文件。')
    except Exception as e:
        print(f'构建过程中出错: {str(e)}')
        sys.exit(1)

if __name__ == '__main__':
    print('=== 图片水印工具打包脚本 ===')
    
    # 检查是否已安装PyInstaller
    try:
        import PyInstaller
        print(f'PyInstaller版本: {PyInstaller.__version__}')
    except ImportError:
        print('未安装PyInstaller，尝试安装...')
        try:
            import subprocess
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
            print('PyInstaller安装成功')
        except Exception as e:
            print(f'PyInstaller安装失败: {str(e)}')
            print('请手动安装PyInstaller: pip install pyinstaller')
            sys.exit(1)
    
    # 开始构建
    build_exe()