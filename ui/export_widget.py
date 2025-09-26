from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
                               QLabel, QLineEdit, QComboBox, QPushButton,
                               QTextEdit, QProgressBar, QFormLayout, QMessageBox,
                               QFileDialog)
from PySide6.QtCore import Qt
from core.export_worker import ExportWorker


class ExportWidget(QWidget):
    """数据导出组件"""

    def __init__(self, db_widget, template_widget, parent=None):
        super().__init__(parent)
        self.db_widget = db_widget
        self.template_widget = template_widget
        self.init_ui()

        # 连接信号，实现实时刷新
        self.db_widget.config_saved.connect(self.refresh_configs)
        self.db_widget.config_deleted.connect(self.refresh_configs)
        self.template_widget.template_saved.connect(self.refresh_configs)
        self.template_widget.template_deleted.connect(self.refresh_configs)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        # 导出配置
        config_group = QGroupBox("导出配置")
        config_layout = QFormLayout()
        config_layout.setContentsMargins(10, 10, 10, 10)

        self.db_config_combo = QComboBox()
        config_layout.addRow("数据库配置:", self.db_config_combo)

        self.template_combo = QComboBox()
        config_layout.addRow("Excel模板:", self.template_combo)

        self.output_dir_input = QLineEdit()
        self.output_dir_input.setPlaceholderText("选择导出目录...")
        config_layout.addRow("导出目录:", self.output_dir_input)

        dir_button = QPushButton("选择目录")
        dir_button.clicked.connect(self.select_output_dir)
        config_layout.addRow("", dir_button)

        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 导出按钮
        self.export_btn = QPushButton("开始导出")
        self.export_btn.clicked.connect(self.start_export)
        layout.addWidget(self.export_btn)

        # 进度条
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # 日志显示
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        layout.addWidget(QLabel("导出日志:"))
        layout.addWidget(self.log_text)

        self.setLayout(layout)
        self.refresh_configs()

    def refresh_configs(self):
        """刷新配置选项"""
        self.db_config_combo.clear()
        self.db_config_combo.addItems(list(self.db_widget.configs.keys()))

        self.template_combo.clear()
        self.template_combo.addItems(list(self.template_widget.templates.keys()))

    def select_output_dir(self):
        """选择导出目录"""
        dir_path = QFileDialog.getExistingDirectory(
            self, "选择导出目录"
        )
        if dir_path:
            self.output_dir_input.setText(dir_path)

    def start_export(self):
        """开始导出"""
        db_config = self.db_widget.get_selected_config()
        template_config = self.template_widget.get_selected_template()
        output_dir = self.output_dir_input.text().strip()

        if not db_config:
            QMessageBox.warning(self, "错误", "请选择数据库配置")
            return

        if not template_config:
            QMessageBox.warning(self, "错误", "请选择Excel模板")
            return

        if not output_dir:
            QMessageBox.warning(self, "错误", "请选择导出目录")
            return

        # 禁用导出按钮
        self.export_btn.setEnabled(False)
        self.log_text.clear()

        # 创建导出线程
        self.export_worker = ExportWorker(db_config, template_config, output_dir)
        self.export_worker.progress.connect(self.progress_bar.setValue)
        self.export_worker.message.connect(self.log_text.append)
        self.export_worker.finished.connect(self.export_finished)
        self.export_worker.start()

    def export_finished(self, success, message):
        """导出完成"""
        self.export_btn.setEnabled(True)
        if success:
            QMessageBox.information(self, "成功", message)
        else:
            QMessageBox.warning(self, "错误", message)