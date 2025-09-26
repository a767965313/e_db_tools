import json
import os
from pathlib import Path


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_dir="resources"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)

        self.db_config_file = self.config_dir / "db_configs.json"
        self.template_config_file = self.config_dir / "excel_templates.json"

    def load_db_configs(self):
        """加载数据库配置"""
        if self.db_config_file.exists():
            try:
                with open(self.db_config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_db_configs(self, configs):
        """保存数据库配置"""
        try:
            with open(self.db_config_file, 'w', encoding='utf-8') as f:
                json.dump(configs, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            return False, str(e)

    def load_template_configs(self):
        """加载模板配置"""
        if self.template_config_file.exists():
            try:
                with open(self.template_config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_template_configs(self, configs):
        """保存模板配置"""
        try:
            with open(self.template_config_file, 'w', encoding='utf-8') as f:
                json.dump(configs, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            return False, str(e)