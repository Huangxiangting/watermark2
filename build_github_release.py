#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub发布构建脚本
用于生成1.0版本的发布包，包含可执行文件和相关文档
"""
import os
import sys
import shutil
import zipfile
from datetime import datetime

# 版本号
VERSION = "1.0"

# 确保中文显示正常
sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

def build_github_release():
    """创建GitHub发布包"""
    # 定义路径
    release_dir = 'release'
    github_release_dir = f'github_release_v{VERSION}'
    zip_file_name = f'watermark_app_v{VERSION}_release.zip'
    
    # 清理旧的发布文件
    if os.path.exists(github_release_dir):
        shutil.rmtree(github_release_dir)
        print(f'清理旧的GitHub发布目录: {github_release_dir}')
    
    if os.path.exists(zip_file_name):
        os.remove(zip_file_name)
        print(f'清理旧的发布压缩包: {zip_file_name}')
    
    # 检查release目录是否存在
    if not os.path.exists(release_dir):
        print(f'错误: 未找到release目录，请先运行build_exe.py')
        sys.exit(1)
    
    # 创建GitHub发布目录
    os.makedirs(github_release_dir)
    
    # 复制必要的文件到GitHub发布目录
    files_to_copy = [
        f'{release_dir}/watermark_app_v{VERSION}.exe',
        f'{release_dir}/README.md',
        'LICENSE',
        'GITHUB_SETUP.md'
    ]
    
    for file_path in files_to_copy:
        if os.path.exists(file_path):
            file_name = os.path.basename(file_path)
            shutil.copy2(file_path, os.path.join(github_release_dir, file_name))
            print(f'已复制 {file_path} 到 {github_release_dir}')
        else:
            print(f'警告: 未找到文件 {file_path}，跳过复制')
    
    # 创建发布说明文件
    create_release_notes(github_release_dir)
    
    # 创建ZIP压缩包
    create_zip_file(github_release_dir, zip_file_name)
    
    print(f'\nGitHub发布包创建完成！')
    print(f'1. 发布目录: {github_release_dir}')
    print(f'2. 压缩包: {zip_file_name}')
    print('\n请按照GITHUB_SETUP.md中的说明在GitHub上创建发布并上传这些文件。')

def create_release_notes(release_dir):
    """创建发布说明文件"""
    release_notes_path = os.path.join(release_dir, 'RELEASE_NOTES.md')
    
    with open(release_notes_path, 'w', encoding='utf-8') as f:
        f.write(f"""# 水印工具 v{VERSION} 发布说明

## 发布日期
{datetime.now().strftime('%Y-%m-%d')}

## 功能介绍

这是一个图片水印工具，支持：

- 文本水印：可自定义文本内容、字体、大小、颜色、透明度、位置和旋转角度
- 图片水印：可加载自定义水印图片，支持调整大小、透明度和位置
- 批量处理：支持多张图片同时添加水印

## 修复的问题

- 修复了setWatermarkPosition方法中x变量未定义导致的UnboundLocalError
- 改进了字体加载逻辑，解决了字体无法加载导致水印不显示的问题
  - 扩展了字体尝试列表
  - 添加了常见中文字体文件
  - 实现了去重处理
  - 增强了错误处理机制

## 使用方法

1. 双击`watermark_app_v{VERSION}.exe`运行程序
2. 点击"添加图片"按钮选择要添加水印的图片
3. 在左侧列表中选择图片
4. 在右侧选择水印类型（文本或图片）并设置相关参数
5. 点击"应用水印"按钮应用水印效果
6. 点击"保存图片"按钮保存添加水印后的图片

## 系统要求

- Windows 7/8/10/11
- 至少1GB内存
- 足够的磁盘空间用于存储图片文件

""")
    
    print(f'已创建发布说明文件: {release_notes_path}')

def create_zip_file(source_dir, zip_file_name):
    """创建ZIP压缩包"""
    with zipfile.ZipFile(zip_file_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, source_dir)
                zipf.write(file_path, arcname)
                print(f'已添加 {file_path} 到压缩包')
    
    print(f'已创建压缩包: {zip_file_name}')

if __name__ == '__main__':
    print(f'=== 水印工具 GitHub发布构建脚本 (v{VERSION}) ===')
    build_github_release()