from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
                               QLabel, QLineEdit, QComboBox, QPushButton,
                               QTextEdit, QFormLayout, QMessageBox, QInputDialog)
from PySide6.QtCore import Signal
from core.database_manager import DatabaseManager


class DatabaseConfigWidget(QWidget):
    """数据库配置组件"""

    # 信号定义
    config_saved = Signal()
    config_deleted = Signal()

    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.configs = self.config_manager.load_db_configs()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        # 配置选择
        config_group = QGroupBox("数据库配置")
        config_layout = QFormLayout()
        config_layout.setContentsMargins(10, 10, 10, 10)

        self.config_combo = QComboBox()
        self.config_combo.currentTextChanged.connect(self.load_config)
        config_layout.addRow("选择配置:", self.config_combo)

        # 数据库类型
        self.db_type_combo = QComboBox()
        self.db_type_combo.addItems(["Oracle", "MySQL"])
        config_layout.addRow("数据库类型:", self.db_type_combo)

        # 连接信息
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("例如: localhost 或 192.168.1.100")
        config_layout.addRow("主机地址:", self.host_input)

        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText("Oracle: 1521, MySQL: 3306")
        config_layout.addRow("端口:", self.port_input)

        self.database_input = QLineEdit()
        self.database_input.setPlaceholderText("数据库名/服务名")
        config_layout.addRow("数据库名:", self.database_input)

        self.username_input = QLineEdit()
        config_layout.addRow("用户名:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        config_layout.addRow("密码:", self.password_input)

        # 按钮区域
        button_layout = QHBoxLayout()
        self.test_btn = QPushButton("测试连接")
        self.test_btn.clicked.connect(self.test_connection)
        button_layout.addWidget(self.test_btn)

        self.save_btn = QPushButton("保存配置")
        self.save_btn.clicked.connect(self.save_config)
        button_layout.addWidget(self.save_btn)

        self.delete_btn = QPushButton("删除配置")
        self.delete_btn.clicked.connect(self.delete_config)
        button_layout.addWidget(self.delete_btn)

        config_layout.addRow(button_layout)
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)

        # 状态显示
        self.status_text = QTextEdit()
        self.status_text.setMaximumHeight(80)
        self.status_text.setReadOnly(True)
        layout.addWidget(QLabel("状态:"))
        layout.addWidget(self.status_text)

        self.setLayout(layout)
        self.refresh_config_list()

    def refresh_config_list(self):
        """刷新配置列表"""
        self.config_combo.clear()
        self.config_combo.addItems(list(self.configs.keys()))
        if self.configs:
            self.config_combo.setCurrentIndex(0)

    def load_config(self, config_name):
        """加载选中的配置"""
        if config_name and config_name in self.configs:
            config = self.configs[config_name]
            self.db_type_combo.setCurrentText(config.get('db_type', 'Oracle'))
            self.host_input.setText(config.get('host', ''))
            self.port_input.setText(str(config.get('port', '')))
            self.database_input.setText(config.get('database', ''))
            self.username_input.setText(config.get('username', ''))
            self.password_input.setText(config.get('password', ''))

    def test_connection(self):
        """测试数据库连接"""
        config = self.get_current_config()
        if not config:
            return

        from datetime import datetime
        self.status_text.append(f"{datetime.now().strftime('%H:%M:%S')} 正在测试连接...")

        success, message = DatabaseManager.test_connection(**config)

        if success:
            self.status_text.append(f"{datetime.now().strftime('%H:%M:%S')} ✓ {message}")
            QMessageBox.information(self, "成功", "数据库连接测试成功!")
        else:
            self.status_text.append(f"{datetime.now().strftime('%H:%M:%S')} ✗ {message}")
            QMessageBox.warning(self, "错误", f"连接失败: {message}")

    def save_config(self):
        """保存当前配置"""
        config_name, ok = QInputDialog.getText(self, "保存配置", "请输入配置名称:")
        if not ok or not config_name:
            return

        config = self.get_current_config()
        if not config:
            return

        self.configs[config_name] = config
        success, error = self.config_manager.save_db_configs(self.configs)

        if success:
            self.refresh_config_list()
            from datetime import datetime
            self.status_text.append(f"{datetime.now().strftime('%H:%M:%S')} 配置 '{config_name}' 已保存")
            QMessageBox.information(self, "成功", "配置保存成功!")
            self.config_saved.emit()  # 发射信号通知配置已保存
        else:
            QMessageBox.warning(self, "错误", f"保存配置失败: {error}")

    def delete_config(self):
        """删除当前配置"""
        config_name = self.config_combo.currentText()
        if not config_name:
            return

        reply = QMessageBox.question(self, "确认删除",
                                     f"确定要删除配置 '{config_name}' 吗?",
                                     QMessageBox.Yes | QMessageBox.No)

        if reply == QMessageBox.Yes:
            del self.configs[config_name]
            success, error = self.config_manager.save_db_configs(self.configs)

            if success:
                self.refresh_config_list()
                from datetime import datetime
                self.status_text.append(f"{datetime.now().strftime('%H:%M:%S')} 配置 '{config_name}' 已删除")
                self.config_deleted.emit()  # 发射信号通知配置已删除

    def get_current_config(self):
        """获取当前配置信息"""
        config = {
            'db_type': self.db_type_combo.currentText(),
            'host': self.host_input.text().strip(),
            'port': self.port_input.text().strip(),
            'database': self.database_input.text().strip(),
            'username': self.username_input.text().strip(),
            'password': self.password_input.text()
        }

        # 验证必填字段
        for key, value in config.items():
            if not value and key != 'password':
                QMessageBox.warning(self, "错误", f"请填写{key}字段")
                return None

        return config

    def get_selected_config(self):
        """获取选中的数据库配置"""
        config_name = self.config_combo.currentText()
        if config_name and config_name in self.configs:
            return self.configs[config_name]
        return None