from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QTabWidget
from PySide6.QtGui import QFont
from ui.database_config import DatabaseConfigWidget
from ui.template_config import ExcelTemplateWidget
from ui.export_widget import ExportWidget
from core.config_manager import ConfigManager


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("数据库查询导出工具")
        self.setGeometry(100, 100, 1000, 700)

        # 创建中央部件和选项卡
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # 创建选项卡
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # 数据库配置选项卡
        self.db_widget = DatabaseConfigWidget(self.config_manager)
        self.tabs.addTab(self.db_widget, "数据库配置")

        # Excel模板配置选项卡
        self.template_widget = ExcelTemplateWidget(self.config_manager)
        self.tabs.addTab(self.template_widget, "Excel模板")

        # 数据导出选项卡
        self.export_widget = ExportWidget(self.db_widget, self.template_widget)
        self.tabs.addTab(self.export_widget, "数据导出")

        # 状态栏
        self.statusBar().showMessage("就绪")