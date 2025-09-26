import sqlalchemy as sa
from sqlalchemy import text
import pymysql

try:
    import oracledb

    ORACLE_SUPPORT = True
except ImportError:
    ORACLE_SUPPORT = False


class DatabaseManager:
    """数据库管理类"""

    @staticmethod
    def create_connection(db_type, host, port, database, username, password):
        """创建数据库连接"""
        try:
            if db_type == "Oracle":
                if not ORACLE_SUPPORT:
                    raise Exception("Oracle支持未安装。请安装: pip install oracledb")

                try:
                    oracledb.init_oracle_client()
                except Exception:
                    pass

                dsn = f"{host}:{port}/{database}"
                conn_str = f"oracle+oracledb://{username}:{password}@{dsn}"
                engine = sa.create_engine(conn_str)
            elif db_type == "MySQL":
                conn_str = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}"
                engine = sa.create_engine(conn_str)
            else:
                raise ValueError("不支持的数据库类型")

            return engine
        except Exception as e:
            raise Exception(f"数据库连接失败: {str(e)}")

    @staticmethod
    def test_connection(db_type, host, port, database, username, password):
        """测试数据库连接"""
        engine = None
        try:
            engine = DatabaseManager.create_connection(db_type, host, port, database, username, password)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True, "连接成功"
        except Exception as e:
            error_msg = str(e)
            if db_type == "Oracle" and "Oracle Client" in error_msg:
                error_msg += "\n\n请安装Oracle Instant Client或使用MySQL数据库。"
            return False, error_msg
        finally:
            if engine:
                engine.dispose()

    @staticmethod
    def execute_query(engine, sql):
        """执行SQL查询"""
        try:
            with engine.connect() as conn:
                df = pd.read_sql(text(sql), conn)
            return True, df
        except Exception as e:
            return False, str(e)