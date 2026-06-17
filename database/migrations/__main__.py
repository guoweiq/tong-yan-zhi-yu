"""
数据库迁移命令行入口
支持: python -m database.migrations <命令>
"""

import sys
import os

# 将项目根目录添加到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 直接导入migrations.py中的main函数
import importlib.util
migrations_file = os.path.join(os.path.dirname(__file__), "..", "migrations.py")
spec = importlib.util.spec_from_file_location("migrations_module", migrations_file)
migrations_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migrations_module)
main = migrations_module.main

if __name__ == "__main__":
    main()
