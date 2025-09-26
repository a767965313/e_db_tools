from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
                               QLabel, QLineEdit, QComboBox, QPushButton,
                               QTableWidget, QTableWidgetItem, QMessageBox,
                               QFileDialog, QListWidget, QSplitter, QHeaderView,
                               QFormLayout, QInputDialog)
from PySide6.QtCore import Qt, Signal
from pathlib import Path


class ExcelTemplateWidget(QWidget):
    """Excel模板配置组件"""

    # 信号定义
    template_saved = Signal()
    template_deleted = Signal()

    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.templates = self.config_manager.load_template_configs()
        self.current_template = None
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        # 左侧模板列表
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 0, 0, 0)

        template_list_group = QGroupBox("模板列表")
        template_list_layout = QVBoxLayout()
        template_list_layout.setContentsMargins(5, 5, 5, 5)

        self.template_list = QListWidget()
        self.template_list.currentItemChanged.connect(self.on_template_selected)
        template_list_layout.addWidget(self.template_list)

        button_layout = QHBoxLayout()
        self.new_btn = QPushButton("新建模板")
        self.new_btn.clicked.connect(self.new_template)
        button_layout.addWidget(self.new_btn)

        self.delete_btn = QPushButton("删除模板")
        self.delete_btn.clicked.connect(self.delete_template)
        button_layout.addWidget(self.delete_btn)

        template_list_layout.addLayout(button_layout)
        template_list_group.setLayout(template_list_layout)
        left_layout.addWidget(template_list_group)

        left_widget.setLayout(left_layout)
        left_widget.setMaximumWidth(250)

        # 右侧模板编辑
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(5, 5, 5, 5)

        # 模板基本信息
        basic_group = QGroupBox("模板信息")
        basic_layout = QFormLayout()
        basic_layout.setContentsMargins(10, 10, 10, 10)

        self.template_name_input = QLineEdit()
        basic_layout.addRow("模板名称:", self.template_name_input)

        self.template_path_input = QLineEdit()
        self.template_path_input.setReadOnly(True)
        basic_layout.addRow("模板文件:", self.template_path_input)

        path_button = QPushButton("选择文件")
        path_button.clicked.connect(self.select_template_file)
        basic_layout.addRow("", path_button)

        basic_group.setLayout(basic_layout)
        right_layout.addWidget(basic_group)

        # SQL配置
        sql_group = QGroupBox("Sheet页SQL配置")
        sql_layout = QVBoxLayout()
        sql_layout.setContentsMargins(10, 10, 10, 10)

        self.sql_table = QTableWidget()
        self.sql_table.setColumnCount(3)
        self.sql_table.setHorizontalHeaderLabels(["Sheet名称", "SQL语句", "起始行"])
        self.sql_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        sql_layout.addWidget(self.sql_table)

        table_buttons = QHBoxLayout()
        self.add_sheet_btn = QPushButton("添加Sheet")
        self.add_sheet_btn.clicked.connect(self.add_sheet)
        table_buttons.addWidget(self.add_sheet_btn)

        self.remove_sheet_btn = QPushButton("删除Sheet")
        self.remove_sheet_btn.clicked.connect(self.remove_sheet)
        table_buttons.addWidget(self.remove_sheet_btn)

        sql_layout.addLayout(table_buttons)
        sql_group.setLayout(sql_layout)
        right_layout.addWidget(sql_group)

        # 保存按钮
        self.save_template_btn = QPushButton("保存模板")
        self.save_template_btn.clicked.connect(self.save_template)
        right_layout.addWidget(self.save_template_btn)

        right_widget.setLayout(right_layout)

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([200, 500])

        layout.addWidget(splitter)
        self.setLayout(layout)

        self.refresh_template_list()

    def on_template_selected(self, current, previous):
        """处理模板选择变化"""
        if current:
            self.load_template(current.text())

    def refresh_template_list(self):
        """刷新模板列表"""
        self.template_list.clear()
        self.template_list.addItems(list(self.templates.keys()))

    def new_template(self):
        """新建模板"""
        self.current_template = None
        self.template_name_input.clear()
        self.template_path_input.clear()
        self.sql_table.setRowCount(0)
        self.template_list.clearSelection()

    def select_template_file(self):
        """选择模板文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择Excel模板", "", "Excel文件 (*.xlsx *.xls)"
        )
        if file_path:
            self.template_path_input.setText(file_path)

    def add_sheet(self):
        """添加Sheet配置"""
        row = self.sql_table.rowCount()
        self.sql_table.insertRow(row)

        # Sheet名称
        sheet_name_item = QTableWidgetItem("")
        self.sql_table.setItem(row, 0, sheet_name_item)

        # SQL语句
        sql_item = QTableWidgetItem("")
        self.sql_table.setItem(row, 1, sql_item)

        # 起始行
        start_row_item = QTableWidgetItem("2")
        self.sql_table.setItem(row, 2, start_row_item)

    def remove_sheet(self):
        """删除选中的Sheet配置"""
        current_row = self.sql_table.currentRow()
        if current_row >= 0:
            self.sql_table.removeRow(current_row)

    def load_template(self, template_name):
        """加载选中的模板"""
        if template_name and template_name in self.templates:
            self.current_template = template_name
            template_data = self.templates[template_name]

            self.template_name_input.setText(template_name)
            self.template_path_input.setText(template_data.get('template_path', ''))

            # 加载SQL配置
            self.sql_table.setRowCount(0)
            sheets = template_data.get('sheets', {})
            for sheet_name, config in sheets.items():
                row = self.sql_table.rowCount()
                self.sql_table.insertRow(row)

                self.sql_table.setItem(row, 0, QTableWidgetItem(sheet_name))
                self.sql_table.setItem(row, 1, QTableWidgetItem(config.get('sql', '')))
                self.sql_table.setItem(row, 2, QTableWidgetItem(str(config.get('start_row', 2))))

    def save_template(self):
        """保存模板"""
        template_name = self.template_name_input.text().strip()
        template_path = self.template_path_input.text().strip()

        if not template_name or not template_path:
            QMessageBox.warning(self, "错误", "请填写模板名称和选择模板文件")
            return

        # 收集Sheet配置
        sheets = {}
        for row in range(self.sql_table.rowCount()):
            sheet_name_item = self.sql_table.item(row, 0)
            sql_item = self.sql_table.item(row, 1)
            start_row_item = self.sql_table.item(row, 2)

            sheet_name = sheet_name_item.text().strip() if sheet_name_item else ""
            sql = sql_item.text().strip() if sql_item else ""
            start_row = start_row_item.text().strip() if start_row_item else "2"

            if sheet_name and sql:
                sheets[sheet_name] = {
                    'sql': sql,
                    'start_row': int(start_row) if start_row.isdigit() else 2
                }

        template_data = {
            'template_path': template_path,
            'sheets': sheets
        }

        self.templates[template_name] = template_data
        success, error = self.config_manager.save_template_configs(self.templates)

        if success:
            self.refresh_template_list()
            QMessageBox.information(self, "成功", "模板保存成功!")
            self.template_saved.emit()  # 发射信号通知模板已保存
        else:
            QMessageBox.warning(self, "错误", f"保存模板失败: {error}")

    def delete_template(self):
        """删除模板"""
        current_item = self.template_list.currentItem()
        if not current_item:
            return

        template_name = current_item.text()
        if not template_name:
            return

        reply = QMessageBox.question(self, "确认删除",
                                     f"确定要删除模板 '{template_name}' 吗?",
                                     QMessageBox.Yes | QMessageBox.No)

        if reply == QMessageBox.Yes:
            del self.templates[template_name]
            success, error = self.config_manager.save_template_configs(self.templates)

            if success:
                self.refresh_template_list()
                self.new_template()
                self.template_deleted.emit()  # 发射信号通知模板已删除

    def get_selected_template(self):
        """获取选中的模板"""
        current_item = self.template_list.currentItem()
        if current_item:
            template_name = current_item.text()
            if template_name and template_name in self.templates:
                return self.templates[template_name]
        return None