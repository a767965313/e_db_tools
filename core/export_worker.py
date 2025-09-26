import pandas as pd
from PySide6.QtCore import QThread, Signal
import openpyxl
from openpyxl.utils.dataframe import dataframe_to_rows
from .database_manager import DatabaseManager


class ExportWorker(QThread):
    """导出工作线程"""
    progress = Signal(int)
    message = Signal(str)
    finished = Signal(bool, str)

    def __init__(self, db_config, template_config, output_dir):
        super().__init__()
        self.db_config = db_config
        self.template_config = template_config
        self.output_dir = output_dir

    def run(self):
        try:
            self.message.emit("开始导出数据...")

            # 创建数据库连接
            engine = DatabaseManager.create_connection(
                self.db_config['db_type'],
                self.db_config['host'],
                self.db_config['port'],
                self.db_config['database'],
                self.db_config['username'],
                self.db_config['password']
            )

            # 加载Excel模板
            template_path = self.template_config['template_path']
            workbook = openpyxl.load_workbook(template_path)

            total_sheets = len(self.template_config['sheets'])
            current_sheet = 0

            for sheet_name, sql_config in self.template_config['sheets'].items():
                current_sheet += 1
                progress = int((current_sheet / total_sheets) * 100)
                self.progress.emit(progress)

                self.message.emit(f"处理工作表: {sheet_name}")

                # 执行SQL查询
                sql = sql_config['sql']
                try:
                    success, result = DatabaseManager.execute_query(engine, sql)
                    if not success:
                        self.message.emit(f"SQL执行错误 - {sheet_name}: {result}")
                        continue

                    df = result

                    # 写入Excel
                    if sheet_name in workbook.sheetnames:
                        ws = workbook[sheet_name]
                        # 清空原有数据（保留标题行）
                        start_row = sql_config.get('start_row', 2)
                        for row in range(start_row, ws.max_row + 1):
                            for col in range(1, ws.max_column + 1):
                                ws.cell(row=row, column=col).value = None

                        # 写入新数据
                        for r_idx, row_data in enumerate(dataframe_to_rows(df, index=False, header=False)):
                            for c_idx, value in enumerate(row_data):
                                ws.cell(row=start_row + r_idx, column=c_idx + 1, value=value)

                except Exception as e:
                    self.message.emit(f"错误 - {sheet_name}: {str(e)}")
                    continue

            # 生成输出文件名
            from datetime import datetime
            template_name = Path(template_path).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"{template_name}_{timestamp}.xlsx"
            output_path = Path(self.output_dir) / output_filename

            # 保存文件
            workbook.save(output_path)
            workbook.close()
            engine.dispose()

            self.progress.emit(100)
            self.message.emit("导出完成!")
            self.finished.emit(True, f"文件已保存到: {output_path}")

        except Exception as e:
            self.message.emit(f"导出失败: {str(e)}")
            self.finished.emit(False, str(e))