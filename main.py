#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import json
import traceback
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QFileDialog, QLabel, QListWidget, QListWidgetItem, 
    QGroupBox, QFormLayout, QLineEdit, QSlider, QComboBox, QSpinBox,
    QColorDialog, QCheckBox, QTabWidget, QMessageBox, QFrame, QGridLayout
)
from PyQt5.QtGui import QPixmap, QImage, QPainter, QPen, QBrush, QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QSize, QPoint
from PIL import Image, ImageDraw, ImageFont
import random

# 获取系统字体目录
SYSTEM_FONTS_DIR = os.path.join(os.environ.get('WINDIR', 'C:\Windows'), 'Fonts')

class WatermarkApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.loadSettings()
    
    def initUI(self):
        # 设置窗口标题和大小
        self.setWindowTitle('图片水印处理工具')
        self.setGeometry(100, 100, 1200, 800)
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        
        # 左侧面板 - 图片列表和文件操作
        left_panel = QWidget()
        left_panel.setFixedWidth(250)
        left_layout = QVBoxLayout(left_panel)
        
        # 图片列表标题
        self.image_list_label = QLabel('已导入图片 (0)')
        left_layout.addWidget(self.image_list_label)
        
        # 图片列表
        self.image_list = QListWidget()
        self.image_list.setViewMode(QListWidget.IconMode)
        self.image_list.setIconSize(QSize(100, 100))
        self.image_list.setResizeMode(QListWidget.Adjust)
        self.image_list.setMovement(QListWidget.Static)
        self.image_list.itemClicked.connect(self.onImageSelected)
        left_layout.addWidget(self.image_list)
        
        # 导入按钮
        import_layout = QHBoxLayout()
        self.import_single_btn = QPushButton('导入单张')
        self.import_single_btn.clicked.connect(self.importSingleImage)
        import_layout.addWidget(self.import_single_btn)
        
        self.import_folder_btn = QPushButton('导入文件夹')
        self.import_folder_btn.clicked.connect(self.importFolder)
        import_layout.addWidget(self.import_folder_btn)
        left_layout.addLayout(import_layout)
        
        # 删除按钮
        self.remove_btn = QPushButton('删除选中')
        self.remove_btn.clicked.connect(self.removeSelectedImage)
        left_layout.addWidget(self.remove_btn)
        
        # 导出按钮
        self.export_btn = QPushButton('导出所有')
        self.export_btn.clicked.connect(self.exportAllImages)
        left_layout.addWidget(self.export_btn)
        
        # 右侧面板 - 预览和设置
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # 预览窗口
        self.preview_label = QLabel('预览窗口')
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumSize(400, 300)
        self.preview_label.setStyleSheet("border: 1px solid #cccccc;")
        self.preview_label.mousePressEvent = self.onPreviewMousePress
        self.preview_label.mouseMoveEvent = self.onPreviewMouseMove
        self.preview_label.mouseReleaseEvent = self.onPreviewMouseRelease
        right_layout.addWidget(self.preview_label)
        
        # 设置选项卡
        self.tabs = QTabWidget()
        right_layout.addWidget(self.tabs)
        
        # 文本水印设置
        self.text_watermark_tab = QWidget()
        self.initTextWatermarkTab()
        self.tabs.addTab(self.text_watermark_tab, "文本水印")
        
        # 图片水印设置
        self.image_watermark_tab = QWidget()
        self.initImageWatermarkTab()
        self.tabs.addTab(self.image_watermark_tab, "图片水印")
        
        # 导出设置
        self.export_tab = QWidget()
        self.initExportTab()
        self.tabs.addTab(self.export_tab, "导出设置")
        
        # 模板设置
        self.template_tab = QWidget()
        self.initTemplateTab()
        self.tabs.addTab(self.template_tab, "模板管理")
        
        # 将左右面板添加到主布局
        main_layout.addWidget(left_panel)
        main_layout.addWidget(right_panel)
        
        # 初始化变量
        self.image_paths = []
        self.current_image_index = -1
        self.dragging = False
        self.last_pos = QPoint()
        
        # 水印设置
        self.watermark_text = "水印文字"
        self.watermark_font = "SimHei"
        self.watermark_font_size = 24
        self.watermark_color = QColor(255, 255, 255, 128)  # 半透明白色
        self.watermark_position = QPoint(50, 50)
        self.watermark_opacity = 50  # 0-100
        self.watermark_rotation = 0
        
        # 图片水印设置
        self.watermark_image_path = ""
        self.watermark_image_size = 100
        self.watermark_image_opacity = 50  # 0-100
        self.watermark_image_rotation = 0

        # 导出设置
        self.output_folder = ""
        self.export_format = "png"
        self.preserve_filename = True
        self.custom_prefix = ""
        self.custom_suffix = "_watermarked"
        self.image_quality = 90
        
        # 支持的图片格式
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        
        # 允许拖放
        self.setAcceptDrops(True)
        self.image_list.setAcceptDrops(True)
        self.preview_label.setAcceptDrops(True)
    
    def initTextWatermarkTab(self):
        layout = QVBoxLayout(self.text_watermark_tab)
        
        # 文本内容
        text_group = QGroupBox("水印文本")
        text_layout = QFormLayout()
        self.text_input = QLineEdit("水印文字")
        self.text_input.textChanged.connect(self.onTextChanged)
        text_layout.addRow("文本内容:", self.text_input)
        text_group.setLayout(text_layout)
        layout.addWidget(text_group)
        
        # 字体设置
        font_group = QGroupBox("字体设置")
        font_layout = QFormLayout()
        
        # 字体选择 (这里简化为几个常用字体)
        self.font_combo = QComboBox()
        self.font_combo.addItems(["SimHei", "Microsoft YaHei", "SimSun", "KaiTi", "FangSong"])
        self.font_combo.currentTextChanged.connect(self.onFontChanged)
        font_layout.addRow("字体:", self.font_combo)
        
        # 字号
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 128)
        self.font_size_spin.setValue(24)
        self.font_size_spin.valueChanged.connect(self.onFontSizeChanged)
        font_layout.addRow("字号:", self.font_size_spin)
        
        font_group.setLayout(font_layout)
        layout.addWidget(font_group)
        
        # 颜色和透明度
        appearance_group = QGroupBox("外观设置")
        appearance_layout = QFormLayout()
        
        # 颜色选择
        self.color_btn = QPushButton("选择颜色")
        self.color_btn.setStyleSheet(f"background-color: rgba(255, 255, 255, 128);")
        self.color_btn.clicked.connect(self.onColorSelect)
        appearance_layout.addRow("颜色:", self.color_btn)
        
        # 透明度
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(50)
        self.opacity_slider.setToolTip("50%")
        self.opacity_slider.valueChanged.connect(self.onOpacityChanged)
        appearance_layout.addRow("透明度:", self.opacity_slider)
        
        # 旋转
        self.rotation_spin = QSpinBox()
        self.rotation_spin.setRange(0, 359)
        self.rotation_spin.setValue(0)
        self.rotation_spin.valueChanged.connect(self.onRotationChanged)
        appearance_group.setLayout(appearance_layout)
        layout.addWidget(appearance_group)
        
        # 预设位置
        position_group = QGroupBox("预设位置")
        position_layout = QGridLayout()
        
        positions = [
            (0, 0, "左上"), (0, 1, "中上"), (0, 2, "右上"),
            (1, 0, "左中"), (1, 1, "中心"), (1, 2, "右中"),
            (2, 0, "左下"), (2, 1, "中下"), (2, 2, "右下")
        ]
        
        for row, col, text in positions:
            btn = QPushButton(text)
            btn.clicked.connect(lambda _, r=row, c=col: self.setWatermarkPosition(r, c))
            position_layout.addWidget(btn, row, col)
        
        position_group.setLayout(position_layout)
        layout.addWidget(position_group)
        
        layout.addStretch()
    
    def initImageWatermarkTab(self):
        layout = QVBoxLayout(self.image_watermark_tab)
        
        # 选择水印图片
        select_group = QGroupBox("选择水印图片")
        select_layout = QVBoxLayout()
        
        self.select_watermark_btn = QPushButton("选择水印图片")
        self.select_watermark_btn.clicked.connect(self.selectWatermarkImage)
        select_layout.addWidget(self.select_watermark_btn)
        
        self.watermark_preview = QLabel("水印预览")
        self.watermark_preview.setAlignment(Qt.AlignCenter)
        self.watermark_preview.setMinimumSize(150, 150)
        self.watermark_preview.setStyleSheet("border: 1px solid #cccccc;")
        select_layout.addWidget(self.watermark_preview)
        
        select_group.setLayout(select_layout)
        layout.addWidget(select_group)
        
        # 图片水印设置
        settings_group = QGroupBox("水印设置")
        settings_layout = QFormLayout()
        
        # 大小
        self.watermark_size_slider = QSlider(Qt.Horizontal)
        self.watermark_size_slider.setRange(10, 500)
        self.watermark_size_slider.setValue(100)
        self.watermark_size_slider.setToolTip("100px")
        self.watermark_size_slider.valueChanged.connect(self.onWatermarkImageSizeChanged)
        settings_layout.addRow("大小:", self.watermark_size_slider)
        
        # 透明度
        self.watermark_image_opacity_slider = QSlider(Qt.Horizontal)
        self.watermark_image_opacity_slider.setRange(0, 100)
        self.watermark_image_opacity_slider.setValue(50)
        self.watermark_image_opacity_slider.setToolTip("50%")
        self.watermark_image_opacity_slider.valueChanged.connect(self.onWatermarkImageOpacityChanged)
        settings_layout.addRow("透明度:", self.watermark_image_opacity_slider)
        
        # 旋转
        self.watermark_image_rotation_spin = QSpinBox()
        self.watermark_image_rotation_spin.setRange(0, 359)
        self.watermark_image_rotation_spin.setValue(0)
        self.watermark_image_rotation_spin.valueChanged.connect(self.onWatermarkImageRotationChanged)
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)
        
        # 预设位置
        position_group = QGroupBox("预设位置")
        position_layout = QGridLayout()
        
        positions = [
            (0, 0, "左上"), (0, 1, "中上"), (0, 2, "右上"),
            (1, 0, "左中"), (1, 1, "中心"), (1, 2, "右中"),
            (2, 0, "左下"), (2, 1, "中下"), (2, 2, "右下")
        ]
        
        for row, col, text in positions:
            btn = QPushButton(text)
            btn.clicked.connect(lambda _, r=row, c=col: self.setWatermarkPosition(r, c))
            position_layout.addWidget(btn, row, col)
        
        position_group.setLayout(position_layout)
        layout.addWidget(position_group)
        
        layout.addStretch()
    
    def initExportTab(self):
        layout = QVBoxLayout(self.export_tab)
        
        # 输出文件夹
        folder_group = QGroupBox("输出位置")
        folder_layout = QHBoxLayout()
        
        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setReadOnly(True)
        folder_layout.addWidget(self.output_folder_edit)
        
        self.select_output_folder_btn = QPushButton("浏览...")
        self.select_output_folder_btn.clicked.connect(self.selectOutputFolder)
        folder_layout.addWidget(self.select_output_folder_btn)
        
        folder_group.setLayout(folder_layout)
        layout.addWidget(folder_group)
        
        # 输出格式
        format_group = QGroupBox("输出格式")
        format_layout = QVBoxLayout()
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["PNG", "JPEG"])
        self.format_combo.currentTextChanged.connect(self.onExportFormatChanged)
        format_layout.addWidget(self.format_combo)
        
        format_group.setLayout(format_layout)
        layout.addWidget(format_group)
        
        # 命名规则
        naming_group = QGroupBox("命名规则")
        naming_layout = QFormLayout()
        
        self.preserve_filename_check = QCheckBox("保留原文件名")
        self.preserve_filename_check.setChecked(True)
        self.preserve_filename_check.stateChanged.connect(self.onPreserveFilenameChanged)
        naming_layout.addRow(self.preserve_filename_check)
        
        self.prefix_edit = QLineEdit()
        naming_layout.addRow("前缀:", self.prefix_edit)
        
        self.suffix_edit = QLineEdit("_watermarked")
        naming_layout.addRow("后缀:", self.suffix_edit)
        
        naming_group.setLayout(naming_layout)
        layout.addWidget(naming_group)
        
        # JPEG质量
        quality_group = QGroupBox("JPEG质量")
        quality_layout = QFormLayout()
        
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(0, 100)
        self.quality_slider.setValue(90)
        self.quality_slider.setToolTip("90%")
        self.quality_slider.valueChanged.connect(self.onQualityChanged)
        quality_layout.addRow(self.quality_slider)
        
        quality_group.setLayout(quality_layout)
        layout.addWidget(quality_group)
        
        layout.addStretch()
    
    def initTemplateTab(self):
        layout = QVBoxLayout(self.template_tab)
        
        # 模板列表
        self.template_list = QListWidget()
        layout.addWidget(QLabel("已保存模板:"))
        layout.addWidget(self.template_list)
        
        # 按钮组
        btn_layout = QHBoxLayout()
        
        self.save_template_btn = QPushButton("保存当前设置为模板")
        self.save_template_btn.clicked.connect(self.saveTemplate)
        btn_layout.addWidget(self.save_template_btn)
        
        self.load_template_btn = QPushButton("加载选中模板")
        self.load_template_btn.clicked.connect(self.loadTemplate)
        btn_layout.addWidget(self.load_template_btn)
        
        self.delete_template_btn = QPushButton("删除选中模板")
        self.delete_template_btn.clicked.connect(self.deleteTemplate)
        btn_layout.addWidget(self.delete_template_btn)
        
        layout.addLayout(btn_layout)
        
        # 自动加载设置
        auto_load_group = QGroupBox("自动加载设置")
        auto_load_layout = QVBoxLayout()
        
        self.auto_load_last_check = QCheckBox("启动时自动加载上次设置")
        self.auto_load_last_check.setChecked(True)
        auto_load_layout.addWidget(self.auto_load_last_check)
        
        auto_load_group.setLayout(auto_load_layout)
        layout.addWidget(auto_load_group)
        
        # 加载现有模板
        self.loadTemplateList()
        
        layout.addStretch()
    
    # 拖放功能
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        paths = [url.toLocalFile() for url in urls]
        self.addImages(paths)
    
    # 导入图片
    def importSingleImage(self):
        options = QFileDialog.Options()
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "选择图片文件", "", 
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.tiff);;所有文件 (*)", 
            options=options
        )
        if file_paths:
            self.addImages(file_paths)
    
    def importFolder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹", "")
        if folder:
            file_paths = []
            for root, _, files in os.walk(folder):
                for file in files:
                    if any(file.lower().endswith(ext) for ext in self.supported_formats):
                        file_paths.append(os.path.join(root, file))
            self.addImages(file_paths)
    
    def addImages(self, paths):
        for path in paths:
            if os.path.isfile(path) and any(path.lower().endswith(ext) for ext in self.supported_formats):
                if path not in self.image_paths:
                    self.image_paths.append(path)
                    
                    # 创建列表项
                    item = QListWidgetItem(os.path.basename(path))
                    pixmap = QPixmap(path)
                    # 将QPixmap转换为QIcon
                    item.setIcon(QIcon(pixmap.scaled(100, 100, Qt.KeepAspectRatio, Qt.SmoothTransformation)))
                    self.image_list.addItem(item)
        
        # 更新计数
        self.image_list_label.setText(f'已导入图片 ({len(self.image_paths)})')
        
        # 如果是第一张图片，自动选中
        if len(self.image_paths) == 1:
            self.image_list.setCurrentRow(0)
            self.onImageSelected(self.image_list.currentItem())
    
    def removeSelectedImage(self):
        current_row = self.image_list.currentRow()
        if current_row >= 0:
            self.image_paths.pop(current_row)
            self.image_list.takeItem(current_row)
            self.image_list_label.setText(f'已导入图片 ({len(self.image_paths)})')
            
            # 如果还有图片，选中下一张
            if self.image_paths:
                new_row = min(current_row, len(self.image_paths) - 1)
                self.image_list.setCurrentRow(new_row)
                self.onImageSelected(self.image_list.currentItem())
            else:
                self.preview_label.setText("预览窗口")
                self.current_image_index = -1
    
    def onImageSelected(self, item):
        if item:
            index = self.image_list.row(item)
            if 0 <= index < len(self.image_paths):
                self.current_image_index = index
                self.updatePreview()
    
    def updatePreview(self):
        import traceback
        try:
            if 0 <= self.current_image_index < len(self.image_paths):
                image_path = self.image_paths[self.current_image_index]
                print(f"更新预览: {image_path}")
                
                try:
                    # 加载图片
                    image = Image.open(image_path)
                    image = image.convert("RGBA")
                    print(f"成功加载图片: {image_path}, 尺寸: {image.size}")
                    
                    # 创建预览图像副本
                    preview_image = image.copy()
                    
                    # 获取预览窗口大小
                    preview_width = self.preview_label.width()
                    preview_height = self.preview_label.height()
                    print(f"预览窗口大小: {preview_width}x{preview_height}")
                    
                    # 计算缩放比例
                    img_width, img_height = preview_image.size
                    scale = min(preview_width / img_width, preview_height / img_height, 1.0)
                    new_width = int(img_width * scale)
                    new_height = int(img_height * scale)
                    print(f"计算缩放比例: {scale}, 新尺寸: {new_width}x{new_height}")
                    
                    # 应用水印
                    if self.tabs.currentIndex() == 0:  # 文本水印
                        print("应用文本水印")
                        self.applyTextWatermark(preview_image)
                    elif self.tabs.currentIndex() == 1 and self.watermark_image_path:
                        print(f"应用图片水印: {self.watermark_image_path}")
                        self.applyImageWatermark(preview_image)
                    
                    # 缩放图像以适应预览窗口
                    preview_image = preview_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    print(f"缩放预览图像完成")
                    
                    # 转换为QPixmap显示 - 不使用PIL.ImageQt，而是直接使用PyQt5加载
                    try:
                        print("开始转换图片到Qt格式...")
                        # 创建一个临时文件保存预览图像
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                            temp_path = temp_file.name
                            preview_image.save(temp_path, format='PNG')
                            print(f"保存临时预览图片: {temp_path}")
                        
                        # 使用PyQt5直接加载临时文件
                        qt_pixmap = QPixmap(temp_path)
                        print("图片转换成功")
                        
                        # 清理临时文件
                        os.unlink(temp_path)
                        
                        self.preview_label.setPixmap(qt_pixmap.scaled(preview_width, preview_height, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                        print(f"设置预览图片成功")
                    except Exception as qt_error:
                        error_msg = f"转换图片到Qt格式时出错: {str(qt_error)}"
                        print(error_msg)
                        traceback.print_exc()
                        self.preview_label.setText(error_msg)
                except:
                    error_msg = f"error"
                    print(error_msg)
            else:
                self.preview_label.setText("请选择一张图片")
        except Exception as e:
            error_msg = f"更新预览时出错: {str(e)}"
            print(error_msg)
            traceback.print_exc()
            self.preview_label.setText(error_msg)
    
    def applyTextWatermark(self, image):
        try:
            print(f"开始应用文本水印: '{self.watermark_text}', 字体: {self.watermark_font}, 大小: {self.watermark_font_size}")
            draw = ImageDraw.Draw(image)
            width, height = image.size
            
            # 设置字体 - 改进的字体加载逻辑，确保至少能加载一个字体
            font = None
            
            # 1. 首先尝试直接使用字体名称（有些系统支持这种方式）
            try:
                font = ImageFont.truetype(self.watermark_font, self.watermark_font_size, encoding="utf-8")
                print(f"成功加载字体: {self.watermark_font}")
            except Exception as font_error:
                print(f"无法直接加载字体 '{self.watermark_font}': {font_error}")
                
                # 2. 创建一个包含所有可能字体文件的列表
                all_possible_fonts = []
                
                # 字体名称到文件名的映射（Windows系统常见中文字体）
                font_mapping = {
                    "SimHei": ["simhei.ttf", "simhei-bold.ttf"],
                    "Microsoft YaHei": ["msyh.ttc", "msyh.ttf", "微软雅黑.ttf"],
                    "SimSun": ["simsun.ttc", "simsun.ttf", "宋体.ttf"],
                    "KaiTi": ["kaiti.ttc", "kaiti.ttf", "楷体.ttf"],
                    "FangSong": ["fangsong.ttc", "仿宋.ttf"]
                }
                
                # 添加指定字体的可能文件名
                if self.watermark_font in font_mapping:
                    all_possible_fonts.extend(font_mapping[self.watermark_font])
                else:
                    all_possible_fonts.extend([f"{self.watermark_font}.ttf", f"{self.watermark_font}.ttc"])
                
                # 添加所有常见中文字体文件（确保至少有一个字体可用）
                for font_list in font_mapping.values():
                    all_possible_fonts.extend(font_list)
                
                # 添加其他常见格式
                all_possible_fonts.extend([
                    f"{self.watermark_font.lower()}.ttf",
                    f"{self.watermark_font.replace(' ', '')}.ttf",
                    f"{self.watermark_font.replace(' ', '')}.ttc",
                    "arial.ttf", "arial.ttc",  # 通用英文字体
                    "simsun.ttc", "simhei.ttf", "msyh.ttc"  # 最常见的中文字体
                ])
                
                # 去重，避免重复尝试
                all_possible_fonts = list(set(all_possible_fonts))
                
                # 3. 尝试加载所有可能的字体
                font_found = False
                for font_file in all_possible_fonts:
                    font_path = os.path.join(SYSTEM_FONTS_DIR, font_file)
                    if os.path.exists(font_path):
                        try:
                            font = ImageFont.truetype(font_path, self.watermark_font_size, encoding="utf-8")
                            font_found = True
                            print(f"成功加载字体: {font_path}")
                            break
                        except Exception as e:
                            print(f"尝试加载 {font_path} 失败: {e}")
                            continue
                
                # 4. 如果仍然失败，使用PIL默认字体作为最后的后备方案
                if font is None:
                    try:
                        font = ImageFont.load_default()
                        print("使用PIL默认字体")
                    except Exception as default_error:
                        print(f"无法加载默认字体: {default_error}")
                        # 即使失败，也要继续执行，让程序尝试使用其他方式绘制文本
            
            # 获取文本尺寸
            if font:
                # 使用textbbox替代textsize（PIL/Pillow 9.0+）
                try:
                    # 确保文本是utf-8编码的字符串
                    watermark_text = str(self.watermark_text)
                    # 尝试将文本编码为UTF-8然后再解码，确保字符正确处理
                    try:
                        watermark_text = watermark_text.encode('utf-8').decode('utf-8')
                    except:
                        pass
                    bbox = draw.textbbox((0, 0), watermark_text, font=font)
                    text_width = bbox[2] - bbox[0]  # right - left
                    text_height = bbox[3] - bbox[1]  # bottom - top
                    print(f"计算文本尺寸: {text_width}x{text_height}")
                except Exception as text_size_error:
                    print(f"计算文本尺寸时出错: {text_size_error}")
                    traceback.print_exc()
                    text_width, text_height = 100, 30  # 默认尺寸
            else:
                text_width, text_height = 100, 30  # 默认尺寸
            
            # 应用旋转
            if self.watermark_rotation != 0:
                try:
                    # 创建一个新的图像来放置旋转后的文本
                    text_image = Image.new('RGBA', (text_width + 20, text_height + 20), (0, 0, 0, 0))
                    text_draw = ImageDraw.Draw(text_image)
                    # 确保文本使用UTF-8编码
                    watermark_text = str(self.watermark_text)
                    try:
                        watermark_text = watermark_text.encode('utf-8').decode('utf-8')
                    except:
                        pass
                    text_draw.text((10, 10), watermark_text, font=font, fill=self.watermark_color.getRgb()[:3] + (int(self.watermark_opacity * 2.55),))
                    text_image = text_image.rotate(self.watermark_rotation, expand=True)
                    
                    # 计算放置位置
                    pos_x = max(0, min(self.watermark_position.x(), width - text_image.width))
                    pos_y = max(0, min(self.watermark_position.y(), height - text_image.height))
                    
                    # 粘贴旋转后的文本
                    image.paste(text_image, (pos_x, pos_y), text_image)
                    print(f"应用旋转文本水印: {self.watermark_rotation}度, 位置: ({pos_x}, {pos_y})")
                except Exception as rotation_error:
                    print(f"应用旋转文本水印时出错: {rotation_error}")
                    traceback.print_exc()
            else:
                try:
                    # 计算放置位置
                    pos_x = max(0, min(self.watermark_position.x(), width - text_width))
                    pos_y = max(0, min(self.watermark_position.y(), height - text_height))
                    
                    # 绘制文本
                    if font:
                        # 确保文本使用UTF-8编码
                        watermark_text = str(self.watermark_text)
                        try:
                            watermark_text = watermark_text.encode('utf-8').decode('utf-8')
                        except:
                            pass
                        draw.text((pos_x, pos_y), watermark_text, font=font, fill=self.watermark_color.getRgb()[:3] + (int(self.watermark_opacity * 2.55),))
                        print(f"应用文本水印: '{watermark_text}', 位置: ({pos_x}, {pos_y})")
                except Exception as draw_error:
                    print(f"绘制文本水印时出错: {draw_error}")
                    traceback.print_exc()
        except Exception as e:
            print(f"应用文本水印过程中出现未预期错误: {str(e)}")
            traceback.print_exc()
    
    def applyImageWatermark(self, image):
        try:
            print(f"开始应用图片水印，水印路径: {self.watermark_image_path}")
            
            # 加载水印图片
            if not self.watermark_image_path:
                print("水印图片路径为空，跳过应用水印")
                return
            
            try:
                watermark = Image.open(self.watermark_image_path).convert("RGBA")
                print(f"成功加载水印图片: {self.watermark_image_path}, 尺寸: {watermark.size}")
            except Exception as load_error:
                print(f"加载水印图片失败: {load_error}")
                import traceback
                traceback.print_exc()
                return
            
            # 调整水印大小
            try:
                watermark = watermark.resize((self.watermark_image_size, self.watermark_image_size), Image.Resampling.LANCZOS)
                print(f"调整水印大小: {self.watermark_image_size}x{self.watermark_image_size}")
            except Exception as resize_error:
                print(f"调整水印大小时出错: {resize_error}")
                import traceback
                traceback.print_exc()
                return
            
            # 应用旋转
            if self.watermark_image_rotation != 0:
                try:
                    watermark = watermark.rotate(self.watermark_image_rotation, expand=True)
                    print(f"应用旋转: {self.watermark_image_rotation}度")
                except Exception as rotation_error:
                    print(f"应用旋转时出错: {rotation_error}")
                    import traceback
                    traceback.print_exc()
                    return
            
            # 调整透明度
            try:
                r, g, b, a = watermark.split()
                opacity_factor = self.watermark_image_opacity / 100
                a = a.point(lambda x: int(x * opacity_factor))
                watermark = Image.merge('RGBA', (r, g, b, a))
                print(f"调整透明度: {self.watermark_image_opacity}%")
            except Exception as opacity_error:
                print(f"调整透明度时出错: {opacity_error}")
                import traceback
                traceback.print_exc()
                return
            
            # 计算放置位置
            try:
                width, height = image.size
                wm_width, wm_height = watermark.size
                pos_x = max(0, min(self.watermark_position.x(), width - wm_width))
                pos_y = max(0, min(self.watermark_position.y(), height - wm_height))
                print(f"计算放置位置: ({pos_x}, {pos_y})")
            except Exception as position_error:
                print(f"计算放置位置时出错: {position_error}")
                import traceback
                traceback.print_exc()
                return
            
            # 粘贴水印
            try:
                image.paste(watermark, (pos_x, pos_y), watermark)
                print("水印粘贴成功")
            except Exception as paste_error:
                print(f"粘贴水印时出错: {paste_error}")
                import traceback
                traceback.print_exc()
                return
        except Exception as e:
            print(f"应用图片水印过程中出现未预期错误: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # 水印拖拽功能
    def onPreviewMousePress(self, event):
        if event.button() == Qt.LeftButton and self.current_image_index >= 0:
            # 计算相对于预览图的位置
            if hasattr(self.preview_label, 'pixmap') and self.preview_label.pixmap():
                pixmap = self.preview_label.pixmap()
                preview_rect = self.preview_label.rect()
                
                # 计算图像在预览标签中的实际位置和大小
                img_width = pixmap.width()
                img_height = pixmap.height()
                
                # 计算图像在预览标签中的位置（居中显示）
                x = (preview_rect.width() - img_width) // 2
                y = (preview_rect.height() - img_height) // 2
                
                # 检查点击是否在图像区域内
                if x <= event.x() <= x + img_width and y <= event.y() <= y + img_height:
                    # 计算相对于原始图像的位置比例
                    image_path = self.image_paths[self.current_image_index]
                    original_image = Image.open(image_path)
                    orig_width, orig_height = original_image.size
                    
                    scale_x = orig_width / img_width
                    scale_y = orig_height / img_height
                    
                    # 更新水印位置
                    self.watermark_position = QPoint(
                        int((event.x() - x) * scale_x),
                        int((event.y() - y) * scale_y)
                    )
                    
                    self.dragging = True
                    self.last_pos = event.pos()
                    self.updatePreview()
    
    def onPreviewMouseMove(self, event):
        if self.dragging:
            # 计算移动距离
            dx = event.x() - self.last_pos.x()
            dy = event.y() - self.last_pos.y()
            
            # 转换为原始图像的比例
            if hasattr(self.preview_label, 'pixmap') and self.preview_label.pixmap():
                pixmap = self.preview_label.pixmap()
                image_path = self.image_paths[self.current_image_index]
                original_image = Image.open(image_path)
                
                scale_x = original_image.width / pixmap.width()
                scale_y = original_image.height / pixmap.height()
                
                # 更新水印位置
                self.watermark_position.setX(self.watermark_position.x() + int(dx * scale_x))
                self.watermark_position.setY(self.watermark_position.y() + int(dy * scale_y))
                
                # 确保水印不超出图像边界
                self.watermark_position.setX(max(0, min(self.watermark_position.x(), original_image.width - 10)))
                self.watermark_position.setY(max(0, min(self.watermark_position.y(), original_image.height - 10)))
                
                # 更新预览
                self.updatePreview()
                self.last_pos = event.pos()
    
    def onPreviewMouseRelease(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = False
    
    # 设置预设位置
    def setWatermarkPosition(self, row, col):
        if self.current_image_index >= 0:
            image_path = self.image_paths[self.current_image_index]
            image = Image.open(image_path)
            width, height = image.size
            
            # 根据行和列计算位置
            if self.tabs.currentIndex() == 0:  # 文本水印
                # 估算文本尺寸
                font = None
                try:
                    # 首先尝试直接使用字体名称（有些系统支持这种方式）
                    font = ImageFont.truetype(self.watermark_font, self.watermark_font_size, encoding="utf-8")
                except Exception as font_error:
                    try:
                        # 尝试在系统字体目录中查找
                        font_mapping = {
                            "SimHei": ["simhei.ttf", "simhei-bold.ttf"],
                            "Microsoft YaHei": ["msyh.ttc", "msyh.ttf", "微软雅黑.ttf"],
                            "SimSun": ["simsun.ttc", "simsun.ttf", "宋体.ttf"],
                            "KaiTi": ["kaiti.ttc", "kaiti.ttf", "楷体.ttf"],
                            "FangSong": ["fangsong.ttc", "仿宋.ttf"]
                        }
                        
                        font_files = font_mapping.get(self.watermark_font, [f"{self.watermark_font}.ttf", f"{self.watermark_font}.ttc"])
                        
                        font_found = False
                        for font_file in font_files:
                            font_path = os.path.join(SYSTEM_FONTS_DIR, font_file)
                            if os.path.exists(font_path):
                                try:
                                    font = ImageFont.truetype(font_path, self.watermark_font_size, encoding="utf-8")
                                    font_found = True
                                    break
                                except Exception as e:
                                    pass
                        
                        if not font_found:
                            # 尝试其他常见字体文件名格式
                            common_formats = [
                                f"{self.watermark_font.lower()}.ttf",
                                f"{self.watermark_font.replace(' ', '')}.ttf",
                                f"{self.watermark_font.replace(' ', '')}.ttc"
                            ]
                            
                            for fmt in common_formats:
                                font_path = os.path.join(SYSTEM_FONTS_DIR, fmt)
                                if os.path.exists(font_path):
                                    try:
                                        font = ImageFont.truetype(font_path, self.watermark_font_size, encoding="utf-8")
                                        font_found = True
                                        break
                                    except Exception as e:
                                        pass
                    except Exception as sys_font_error:
                        pass
                    
                    # 如果所有尝试都失败，使用默认字体
                    if font is None:
                        try:
                            font = ImageFont.load_default()
                        except Exception as default_error:
                            font = None
                
                try:
                    dummy_draw = ImageDraw.Draw(image)
                    # 使用textbbox替代textsize（PIL/Pillow 9.0+）
                    # 确保文本是utf-8编码的字符串
                    watermark_text = str(self.watermark_text)
                    bbox = dummy_draw.textbbox((0, 0), watermark_text, font=font)
                    text_width = bbox[2] - bbox[0]  # right - left
                    text_height = bbox[3] - bbox[1]  # bottom - top
                    print(f"在setWatermarkPosition中计算文本尺寸: {text_width}x{text_height}")
                except Exception as e:
                    print(f"在setWatermarkPosition中计算文本尺寸时出错: {e}")
                    import traceback
                    traceback.print_exc()
                    text_width, text_height = 100, 30  # 默认尺寸
                
                # 计算文本水印位置
                if row == 0:  # 上
                    y = 20
                elif row == 1:  # 中
                    y = (height - text_height) // 2
                else:  # 下
                    y = height - text_height - 20
                
                if col == 0:  # 左
                    x = 20
                elif col == 1:  # 中
                    x = (width - text_width) // 2
                else:  # 右
                    x = width - text_width - 20
            else:  # 图片水印
                # 计算位置
                if row == 0:  # 上
                    y = 20
                elif row == 1:  # 中
                    y = (height - self.watermark_image_size) // 2
                else:  # 下
                    y = height - self.watermark_image_size - 20
                
                if col == 0:  # 左
                    x = 20
                elif col == 1:  # 中
                    x = (width - self.watermark_image_size) // 2
                else:  # 右
                    x = width - self.watermark_image_size - 20
            
            self.watermark_position = QPoint(x, y)
            self.updatePreview()
    
    # 文本水印设置回调
    def onTextChanged(self, text):
        self.watermark_text = text
        self.updatePreview()
    
    def onFontChanged(self, font):
        self.watermark_font = font
        self.updatePreview()
    
    def onFontSizeChanged(self, size):
        self.watermark_font_size = size
        self.updatePreview()
    
    def onColorSelect(self):
        color = QColorDialog.getColor(self.watermark_color, self, "选择水印颜色", QColorDialog.ShowAlphaChannel)
        if color.isValid():
            self.watermark_color = color
            self.color_btn.setStyleSheet(f"background-color: rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()});")
            self.updatePreview()
    
    def onOpacityChanged(self, value):
        self.watermark_opacity = value
        self.opacity_slider.setToolTip(f"{value}%")
        self.updatePreview()
    
    def onRotationChanged(self, value):
        self.watermark_rotation = value
        self.updatePreview()
    
    # 图片水印设置回调
    def selectWatermarkImage(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择水印图片", "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp);;所有文件 (*)", 
            options=options
        )
        if file_path:
            self.watermark_image_path = file_path
            
            # 更新预览
            pixmap = QPixmap(file_path)
            self.watermark_preview.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            
            # 如果当前有选中的图片，更新主预览
            if self.current_image_index >= 0:
                self.updatePreview()
    
    def onWatermarkImageSizeChanged(self, size):
        self.watermark_image_size = size
        self.watermark_size_slider.setToolTip(f"{size}px")
        self.updatePreview()
    
    def onWatermarkImageOpacityChanged(self, value):
        self.watermark_image_opacity = value
        self.watermark_image_opacity_slider.setToolTip(f"{value}%")
        self.updatePreview()
    
    def onWatermarkImageRotationChanged(self, value):
        self.watermark_image_rotation = value
        self.updatePreview()
    
    # 导出设置回调
    def selectOutputFolder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出文件夹", "")
        if folder:
            self.output_folder = folder
            self.output_folder_edit.setText(folder)
    
    def onExportFormatChanged(self, format):
        self.export_format = format.lower()
    
    def onPreserveFilenameChanged(self, state):
        self.preserve_filename = state == Qt.Checked
    
    def onQualityChanged(self, value):
        self.image_quality = value
        self.quality_slider.setToolTip(f"{value}%")
    
    # 导出图片
    def exportAllImages(self):
        if not self.image_paths:
            QMessageBox.warning(self, "警告", "没有要导出的图片！")
            return
        
        # 如果没有设置输出文件夹，提示用户选择
        if not self.output_folder:
            self.selectOutputFolder()
            if not self.output_folder:
                return
        
        # 检查是否尝试导出到原文件夹
        original_folders = set()
        for path in self.image_paths:
            original_folders.add(os.path.dirname(path))
        
        if self.output_folder in original_folders:
            reply = QMessageBox.question(
                self, "警告", 
                "您正在尝试导出到原始图片所在的文件夹，这可能会覆盖原文件。继续吗？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.No:
                return
        
        # 创建输出文件夹（如果不存在）
        os.makedirs(self.output_folder, exist_ok=True)
        
        # 导出所有图片
        success_count = 0
        failed_count = 0
        failed_files = []
        
        for i, image_path in enumerate(self.image_paths):
            try:
                # 加载图片
                image = Image.open(image_path).convert("RGBA")
                
                # 应用水印
                if self.tabs.currentIndex() == 0:  # 文本水印
                    self.applyTextWatermark(image)
                elif self.tabs.currentIndex() == 1 and self.watermark_image_path:  # 图片水印
                    self.applyImageWatermark(image)
                
                # 生成输出文件名
                original_name = os.path.basename(image_path)
                name_without_ext = os.path.splitext(original_name)[0]
                
                if self.preserve_filename:
                    new_name = name_without_ext
                else:
                    new_name = ""
                
                new_name = f"{self.prefix_edit.text()}{new_name}{self.suffix_edit.text()}.{self.export_format}"
                
                # 保存图片
                output_path = os.path.join(self.output_folder, new_name)
                
                if self.export_format.lower() == "jpeg":
                    # 转换为RGB以保存为JPEG
                    image = image.convert("RGB")
                    image.save(output_path, quality=self.image_quality)
                else:
                    image.save(output_path)
                
                success_count += 1
            except Exception as e:
                failed_count += 1
                failed_files.append(f"{original_name}: {str(e)}")
        
        # 显示导出结果
        result_msg = f"导出完成！\n成功: {success_count}\n失败: {failed_count}"
        if failed_files:
            result_msg += "\n\n失败文件：\n" + "\n".join(failed_files)
        
        QMessageBox.information(self, "导出结果", result_msg)
    
    # 模板管理
    def saveTemplate(self):
        # 获取模板名称
        template_name, ok = QInputDialog.getText(self, "保存模板", "请输入模板名称:")
        if ok and template_name:
            # 创建模板数据
            template = {
                "name": template_name,
                "text_watermark": {
                    "text": self.watermark_text,
                    "font": self.watermark_font,
                    "font_size": self.watermark_font_size,
                    "color": {
                        "r": self.watermark_color.red(),
                        "g": self.watermark_color.green(),
                        "b": self.watermark_color.blue(),
                        "a": self.watermark_color.alpha()
                    },
                    "opacity": self.watermark_opacity,
                    "rotation": self.watermark_rotation
                },
                "image_watermark": {
                    "path": self.watermark_image_path,
                    "size": self.watermark_image_size,
                    "opacity": self.watermark_image_opacity,
                    "rotation": self.watermark_image_rotation
                },
                "export_settings": {
                    "format": self.export_format,
                    "preserve_filename": self.preserve_filename,
                    "prefix": self.prefix_edit.text(),
                    "suffix": self.suffix_edit.text(),
                    "quality": self.image_quality
                }
            }
            
            # 保存模板
            self.saveTemplateToFile(template)
            
            # 更新模板列表
            self.loadTemplateList()
    
    def loadTemplate(self):
        current_item = self.template_list.currentItem()
        if current_item:
            template_name = current_item.text()
            template = self.loadTemplateFromFile(template_name)
            if template:
                # 应用模板设置
                if "text_watermark" in template:
                    tw = template["text_watermark"]
                    self.watermark_text = tw.get("text", "水印文字")
                    self.watermark_font = tw.get("font", "SimHei")
                    self.watermark_font_size = tw.get("font_size", 24)
                    
                    # 颜色
                    color_data = tw.get("color", {"r": 255, "g": 255, "b": 255, "a": 128})
                    self.watermark_color = QColor(
                        color_data.get("r", 255),
                        color_data.get("g", 255),
                        color_data.get("b", 255),
                        color_data.get("a", 128)
                    )
                    
                    self.watermark_opacity = tw.get("opacity", 50)
                    self.watermark_rotation = tw.get("rotation", 0)
                    
                    # 更新UI
                    self.text_input.setText(self.watermark_text)
                    self.font_combo.setCurrentText(self.watermark_font)
                    self.font_size_spin.setValue(self.watermark_font_size)
                    self.color_btn.setStyleSheet(f"background-color: rgba({self.watermark_color.red()}, {self.watermark_color.green()}, {self.watermark_color.blue()}, {self.watermark_color.alpha()});")
                    self.opacity_slider.setValue(self.watermark_opacity)
                    self.opacity_slider.setToolTip(f"{self.watermark_opacity}%")
                    self.rotation_spin.setValue(self.watermark_rotation)
                
                if "image_watermark" in template:
                    iw = template["image_watermark"]
                    self.watermark_image_path = iw.get("path", "")
                    self.watermark_image_size = iw.get("size", 100)
                    self.watermark_image_opacity = iw.get("opacity", 50)
                    self.watermark_image_rotation = iw.get("rotation", 0)
                    
                    # 更新UI
                    if self.watermark_image_path:
                        pixmap = QPixmap(self.watermark_image_path)
                        self.watermark_preview.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                    self.watermark_size_slider.setValue(self.watermark_image_size)
                    self.watermark_size_slider.setToolTip(f"{self.watermark_image_size}px")
                    self.watermark_image_opacity_slider.setValue(self.watermark_image_opacity)
                    self.watermark_image_opacity_slider.setToolTip(f"{self.watermark_image_opacity}%")
                    self.watermark_image_rotation_spin.setValue(self.watermark_image_rotation)
                
                if "export_settings" in template:
                    es = template["export_settings"]
                    self.export_format = es.get("format", "png")
                    self.preserve_filename = es.get("preserve_filename", True)
                    
                    # 更新UI
                    self.format_combo.setCurrentText(self.export_format.upper())
                    self.preserve_filename_check.setChecked(self.preserve_filename)
                    if "prefix" in es:
                        self.prefix_edit.setText(es["prefix"])
                    if "suffix" in es:
                        self.suffix_edit.setText(es["suffix"])
                    if "quality" in es:
                        self.image_quality = es["quality"]
                        self.quality_slider.setValue(self.image_quality)
                        self.quality_slider.setToolTip(f"{self.image_quality}%")
                
                # 更新预览
                self.updatePreview()
    
    def deleteTemplate(self):
        current_item = self.template_list.currentItem()
        if current_item:
            template_name = current_item.text()
            reply = QMessageBox.question(
                self, "确认删除", 
                f"确定要删除模板 '{template_name}' 吗？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                # 删除模板文件
                self.deleteTemplateFile(template_name)
                
                # 更新模板列表
                self.loadTemplateList()
    
    # 模板文件操作
    def getTemplatesDirectory(self):
        # 获取用户应用数据目录
        app_data_dir = os.path.expanduser("~/.watermark_app")
        templates_dir = os.path.join(app_data_dir, "templates")
        
        # 确保目录存在
        os.makedirs(templates_dir, exist_ok=True)
        
        return templates_dir
    
    def saveTemplateToFile(self, template):
        templates_dir = self.getTemplatesDirectory()
        template_file = os.path.join(templates_dir, f"{template['name']}.json")
        
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, ensure_ascii=False, indent=4)
    
    def loadTemplateFromFile(self, template_name):
        templates_dir = self.getTemplatesDirectory()
        template_file = os.path.join(templates_dir, f"{template_name}.json")
        
        if os.path.exists(template_file):
            with open(template_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return None
    
    def deleteTemplateFile(self, template_name):
        templates_dir = self.getTemplatesDirectory()
        template_file = os.path.join(templates_dir, f"{template_name}.json")
        
        if os.path.exists(template_file):
            os.remove(template_file)
    
    def loadTemplateList(self):
        self.template_list.clear()
        templates_dir = self.getTemplatesDirectory()
        
        if os.path.exists(templates_dir):
            for file in os.listdir(templates_dir):
                if file.endswith('.json'):
                    template_name = os.path.splitext(file)[0]
                    self.template_list.addItem(template_name)
    
    # 设置保存和加载
    def getSettingsFile(self):
        app_data_dir = os.path.expanduser("~/.watermark_app")
        os.makedirs(app_data_dir, exist_ok=True)
        return os.path.join(app_data_dir, "settings.json")
    
    def saveSettings(self):
        settings = {
            "text_watermark": {
                "text": self.watermark_text,
                "font": self.watermark_font,
                "font_size": self.watermark_font_size,
                "color": {
                    "r": self.watermark_color.red(),
                    "g": self.watermark_color.green(),
                    "b": self.watermark_color.blue(),
                    "a": self.watermark_color.alpha()
                },
                "opacity": self.watermark_opacity,
                "rotation": self.watermark_rotation
            },
            "image_watermark": {
                "path": self.watermark_image_path,
                "size": self.watermark_image_size,
                "opacity": self.watermark_image_opacity,
                "rotation": self.watermark_image_rotation
            },
            "export_settings": {
                "format": self.export_format,
                "preserve_filename": self.preserve_filename,
                "prefix": self.prefix_edit.text(),
                "suffix": self.suffix_edit.text(),
                "quality": self.image_quality,
                "output_folder": self.output_folder
            },
            "auto_load_last": self.auto_load_last_check.isChecked()
        }
        
        with open(self.getSettingsFile(), 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
    
    def loadSettings(self):
        settings_file = self.getSettingsFile()
        if os.path.exists(settings_file):
            with open(settings_file, 'r', encoding='utf-8') as f:
                try:
                    settings = json.load(f)
                    
                    # 检查是否自动加载上次设置
                    if settings.get("auto_load_last", True):
                        # 加载文本水印设置
                        if "text_watermark" in settings:
                            tw = settings["text_watermark"]
                            self.watermark_text = tw.get("text", "水印文字")
                            self.watermark_font = tw.get("font", "SimHei")
                            self.watermark_font_size = tw.get("font_size", 24)
                            
                            # 颜色
                            color_data = tw.get("color", {"r": 255, "g": 255, "b": 255, "a": 128})
                            self.watermark_color = QColor(
                                color_data.get("r", 255),
                                color_data.get("g", 255),
                                color_data.get("b", 255),
                                color_data.get("a", 128)
                            )
                            
                            self.watermark_opacity = tw.get("opacity", 50)
                            self.watermark_rotation = tw.get("rotation", 0)
                            
                            # 更新UI
                            if hasattr(self, 'text_input'):
                                self.text_input.setText(self.watermark_text)
                            if hasattr(self, 'font_combo'):
                                self.font_combo.setCurrentText(self.watermark_font)
                            if hasattr(self, 'font_size_spin'):
                                self.font_size_spin.setValue(self.watermark_font_size)
                            if hasattr(self, 'color_btn'):
                                self.color_btn.setStyleSheet(f"background-color: rgba({self.watermark_color.red()}, {self.watermark_color.green()}, {self.watermark_color.blue()}, {self.watermark_color.alpha()});")
                            if hasattr(self, 'opacity_slider'):
                                self.opacity_slider.setValue(self.watermark_opacity)
                                self.opacity_slider.setToolTip(f"{self.watermark_opacity}%")
                            if hasattr(self, 'rotation_spin'):
                                self.rotation_spin.setValue(self.watermark_rotation)
                        
                        # 加载图片水印设置
                        if "image_watermark" in settings:
                            iw = settings["image_watermark"]
                            self.watermark_image_path = iw.get("path", "")
                            self.watermark_image_size = iw.get("size", 100)
                            self.watermark_image_opacity = iw.get("opacity", 50)
                            self.watermark_image_rotation = iw.get("rotation", 0)
                            
                            # 更新UI
                            if hasattr(self, 'watermark_preview') and self.watermark_image_path:
                                pixmap = QPixmap(self.watermark_image_path)
                                self.watermark_preview.setPixmap(pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                            if hasattr(self, 'watermark_size_slider'):
                                self.watermark_size_slider.setValue(self.watermark_image_size)
                                self.watermark_size_slider.setToolTip(f"{self.watermark_image_size}px")
                            if hasattr(self, 'watermark_image_opacity_slider'):
                                self.watermark_image_opacity_slider.setValue(self.watermark_image_opacity)
                                self.watermark_image_opacity_slider.setToolTip(f"{self.watermark_image_opacity}%")
                            if hasattr(self, 'watermark_image_rotation_spin'):
                                self.watermark_image_rotation_spin.setValue(self.watermark_image_rotation)
                        
                        # 加载导出设置
                        if "export_settings" in settings:
                            es = settings["export_settings"]
                            self.export_format = es.get("format", "png")
                            self.preserve_filename = es.get("preserve_filename", True)
                            self.image_quality = es.get("quality", 90)
                            self.output_folder = es.get("output_folder", "")
                            
                            # 更新UI
                            if hasattr(self, 'format_combo'):
                                self.format_combo.setCurrentText(self.export_format.upper())
                            if hasattr(self, 'preserve_filename_check'):
                                self.preserve_filename_check.setChecked(self.preserve_filename)
                            if hasattr(self, 'prefix_edit') and "prefix" in es:
                                self.prefix_edit.setText(es["prefix"])
                            if hasattr(self, 'suffix_edit') and "suffix" in es:
                                self.suffix_edit.setText(es["suffix"])
                            if hasattr(self, 'quality_slider'):
                                self.quality_slider.setValue(self.image_quality)
                                self.quality_slider.setToolTip(f"{self.image_quality}%")
                            if hasattr(self, 'output_folder_edit'):
                                self.output_folder_edit.setText(self.output_folder)
                        
                        # 加载自动加载设置
                        if hasattr(self, 'auto_load_last_check'):
                            self.auto_load_last_check.setChecked(settings.get("auto_load_last", True))
                except:
                    pass
    
    # 窗口关闭事件
    def closeEvent(self, event):
        # 保存设置
        self.saveSettings()
        event.accept()

# 用于模板保存时的输入对话框
class QInputDialog:
    @staticmethod
    def getText(parent, title, label, text=""):
        dialog = QWidget(parent)
        dialog.setWindowTitle(title)
        dialog.setGeometry(300, 300, 300, 120)
        
        layout = QVBoxLayout(dialog)
        
        label_widget = QLabel(label)
        layout.addWidget(label_widget)
        
        text_edit = QLineEdit(text)
        layout.addWidget(text_edit)
        
        btn_layout = QHBoxLayout()
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(lambda: dialog.close())
        btn_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(lambda: (setattr(dialog, 'result', False), dialog.close()))
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        
        dialog.result = True
        dialog.exec_ = lambda: dialog.show() or (dialog.result, text_edit.text())
        
        return dialog.exec_()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = WatermarkApp()
    window.show()
    sys.exit(app.exec_())