"""
童言稚语播放器 - 数据库迁移系统
管理数据库版本升级和降级

版本: v1.5.3

使用方法:
    python -m database.migrations migrate    # 执行所有待迁移
    python -m database.migrations status     # 查看迁移状态
    python -m database.migrations rollback   # 回滚最后一次迁移
"""

import os
import sys
import sqlite3
import importlib.util
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

from config import DATABASE_PATH
from utils.logger import log_info, log_error, log_warning

# ==================== 迁移配置 ====================
# 迁移脚本目录
MIGRATIONS_DIR = Path(__file__).parent / "migrations"

# 迁移记录表名
MIGRATIONS_TABLE = "migrations"


def _ensure_migrations_dir():
    """确保迁移脚本目录存在"""
    MIGRATIONS_DIR.mkdir(parents=True, exist_ok=True)


def _get_connection() -> sqlite3.Connection:
    """获取数据库连接"""
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def _create_migrations_table(conn: sqlite3.Connection):
    """
    创建迁移记录表
    记录已执行的迁移版本
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {MIGRATIONS_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            version TEXT NOT NULL UNIQUE,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            description TEXT
        )
    """)
    conn.commit()


def _get_applied_migrations(conn: sqlite3.Connection) -> List[str]:
    """
    获取已执行的迁移版本列表
    
    返回:
        已执行迁移版本号列表（已排序）
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT version FROM {MIGRATIONS_TABLE}
        ORDER BY version
    """)
    return [row["version"] for row in cursor.fetchall()]


def _record_migration(conn: sqlite3.Connection, version: str, description: str = ""):
    """
    记录迁移已执行
    
    参数:
        version: 迁移版本号
        description: 迁移描述
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        INSERT INTO {MIGRATIONS_TABLE} (version, description)
        VALUES (?, ?)
    """, (version, description))
    conn.commit()


def _remove_migration_record(conn: sqlite3.Connection, version: str):
    """
    删除迁移记录（回滚时使用）
    
    参数:
        version: 迁移版本号
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        DELETE FROM {MIGRATIONS_TABLE} WHERE version = ?
    """, (version,))
    conn.commit()


def _load_migration_module(file_path: Path):
    """
    动态加载迁移脚本模块
    
    参数:
        file_path: 迁移脚本文件路径
        
    返回:
        加载的模块对象
    """
    module_name = file_path.stem
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def _get_available_migrations() -> List[Dict]:
    """
    获取所有可用的迁移脚本
    
    返回:
        迁移脚本信息列表，按版本号排序
        每项包含: version, file_path, description
    """
    _ensure_migrations_dir()
    
    migrations = []
    for file_path in sorted(MIGRATIONS_DIR.glob("*.py")):
        # 跳过 __init__.py
        if file_path.name.startswith("_"):
            continue
        
        # 解析版本号（文件名格式: 001_initial.py）
        version = file_path.stem.split("_")[0]
        description = file_path.stem.split("_", 1)[1].replace("_", " ") if "_" in file_path.stem else ""
        
        migrations.append({
            "version": version,
            "file_path": file_path,
            "description": description,
        })
    
    # 按版本号排序
    migrations.sort(key=lambda x: x["version"])
    return migrations


def _get_pending_migrations(conn: sqlite3.Connection) -> List[Dict]:
    """
    获取待执行的迁移列表
    
    返回:
        待执行迁移信息列表
    """
    applied = set(_get_applied_migrations(conn))
    available = _get_available_migrations()
    
    pending = [m for m in available if m["version"] not in applied]
    return pending


# ==================== 核心迁移操作 ====================

def migrate():
    """
    执行所有待执行的迁移
    按版本号顺序依次执行
    """
    log_info("开始执行数据库迁移...", module="migrations")
    
    conn = _get_connection()
    
    try:
        # 确保迁移记录表存在
        _create_migrations_table(conn)
        
        # 获取待执行迁移
        pending = _get_pending_migrations(conn)
        
        if not pending:
            log_info("数据库已是最新版本，无需迁移", module="migrations")
            print("✅ 数据库已是最新版本，无需迁移")
            return
        
        print(f"📋 发现 {len(pending)} 个待执行迁移:")
        for m in pending:
            print(f"   - {m['version']}: {m['description']}")
        
        # 依次执行迁移
        for migration in pending:
            version = migration["version"]
            file_path = migration["file_path"]
            description = migration["description"]
            
            print(f"\n🔄 正在执行迁移: {version} - {description}")
            
            try:
                # 加载迁移模块
                module = _load_migration_module(file_path)
                
                # 检查是否有upgrade函数
                if not hasattr(module, "upgrade"):
                    log_warning(f"迁移脚本 {file_path.name} 缺少upgrade函数，跳过", module="migrations")
                    print(f"⚠️ 迁移脚本缺少upgrade函数，跳过")
                    continue
                
                # 执行upgrade
                module.upgrade(conn)
                
                # 记录迁移已执行
                _record_migration(conn, version, description)
                
                log_info(f"迁移 {version} 执行成功", module="migrations")
                print(f"✅ 迁移 {version} 执行成功")
                
            except Exception as e:
                log_error(f"迁移 {version} 执行失败: {str(e)}", module="migrations", exc_info=True)
                print(f"❌ 迁移 {version} 执行失败: {str(e)}")
                raise
        
        print(f"\n🎉 所有迁移执行完成！数据库已更新到最新版本")
        log_info("数据库迁移全部完成", module="migrations")
        
    finally:
        conn.close()


def rollback(steps: int = 1):
    """
    回滚最近N次迁移
    
    参数:
        steps: 回滚步数，默认1
    """
    log_info(f"开始回滚最近 {steps} 次迁移...", module="migrations")
    
    conn = _get_connection()
    
    try:
        # 确保迁移记录表存在
        _create_migrations_table(conn)
        
        # 获取已执行的迁移（倒序）
        applied = _get_applied_migrations(conn)
        
        if not applied:
            print("⚠️ 没有可回滚的迁移")
            return
        
        # 确定要回滚的迁移
        to_rollback = applied[-steps:]
        
        print(f"📋 将回滚 {len(to_rollback)} 个迁移:")
        for v in to_rollback:
            print(f"   - {v}")
        
        # 依次回滚
        for version in reversed(to_rollback):
            file_path = MIGRATIONS_DIR / f"{version}_*.py"
            matching_files = list(MIGRATIONS_DIR.glob(f"{version}_*.py"))
            
            if not matching_files:
                log_warning(f"找不到迁移脚本: {version}", module="migrations")
                print(f"⚠️ 找不到迁移脚本: {version}，跳过")
                continue
            
            file_path = matching_files[0]
            
            try:
                module = _load_migration_module(file_path)
                
                # 检查是否有downgrade函数
                if hasattr(module, "downgrade"):
                    print(f"🔄 正在回滚: {version}")
                    module.downgrade(conn)
                else:
                    print(f"⚠️ 迁移 {version} 缺少downgrade函数，仅删除记录")
                
                # 删除迁移记录
                _remove_migration_record(conn, version)
                
                log_info(f"迁移 {version} 回滚成功", module="migrations")
                print(f"✅ 迁移 {version} 回滚成功")
                
            except Exception as e:
                log_error(f"回滚 {version} 失败: {str(e)}", module="migrations", exc_info=True)
                print(f"❌ 回滚 {version} 失败: {str(e)}")
                raise
        
        print(f"\n🎉 回滚完成！")
        
    finally:
        conn.close()


def status():
    """
    显示当前迁移状态
    """
    conn = _get_connection()
    
    try:
        _create_migrations_table(conn)
        
        applied = _get_applied_migrations(conn)
        available = _get_available_migrations()
        pending = _get_pending_migrations(conn)
        
        print("=" * 50)
        print("📊 数据库迁移状态")
        print("=" * 50)
        
        print(f"\n✅ 已执行迁移 ({len(applied)}个):")
        for m in available:
            status_icon = "✅" if m["version"] in applied else "⏳"
            print(f"   {status_icon} {m['version']}: {m['description']}")
        
        if pending:
            print(f"\n⏳ 待执行迁移 ({len(pending)}个):")
            for m in pending:
                print(f"   ⏳ {m['version']}: {m['description']}")
        else:
            print(f"\n✅ 没有待执行迁移")
        
        print("\n" + "=" * 50)
        
    finally:
        conn.close()


def create_migration(name: str):
    """
    创建新的迁移脚本模板
    
    参数:
        name: 迁移名称（如: add_duration_column）
    """
    _ensure_migrations_dir()
    
    # 获取下一个版本号
    available = _get_available_migrations()
    if available:
        last_version = int(available[-1]["version"])
        new_version = f"{last_version + 1:03d}"
    else:
        new_version = "001"
    
    # 生成文件名
    file_name = f"{new_version}_{name}.py"
    file_path = MIGRATIONS_DIR / file_name
    
    # 迁移脚本模板
    template = f'''"""
迁移: {name}
版本: {new_version}
创建时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

import sqlite3


def upgrade(conn: sqlite3.Connection):
    """
    升级数据库
    在此编写升级操作（如: 创建表、添加列等）
    """
    cursor = conn.cursor()
    
    # 示例: 添加新列
    # cursor.execute("ALTER TABLE some_table ADD COLUMN new_column TEXT")
    
    conn.commit()


def downgrade(conn: sqlite3.Connection):
    """
    降级数据库
    在此编写回滚操作（与upgrade相反）
    """
    cursor = conn.cursor()
    
    # 示例: 删除列（SQLite不支持直接删除列，需要重建表）
    # cursor.execute("ALTER TABLE some_table DROP COLUMN new_column")
    
    conn.commit()
'''
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(template)
    
    print(f"✅ 已创建迁移脚本: {file_path}")
    print(f"   版本: {new_version}")
    print(f"   名称: {name}")
    print(f"\n请编辑文件并添加upgrade/downgrade函数的具体实现")


# ==================== 命令行接口 ====================

def main():
    """
    命令行入口
    支持: migrate, status, rollback, create
    """
    if len(sys.argv) < 2:
        print("用法: python -m database.migrations <命令>")
        print("\n可用命令:")
        print("  migrate          执行所有待执行的迁移")
        print("  status           查看迁移状态")
        print("  rollback [N]     回滚最近N次迁移（默认1次）")
        print("  create <name>    创建新的迁移脚本")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "migrate":
        migrate()
    elif command == "status":
        status()
    elif command == "rollback":
        steps = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        rollback(steps)
    elif command == "create":
        if len(sys.argv) < 3:
            print("❌ 请提供迁移名称")
            print("用法: python -m database.migrations create <name>")
            sys.exit(1)
        create_migration(sys.argv[2])
    else:
        print(f"❌ 未知命令: {command}")
        print("\n可用命令: migrate, status, rollback, create")
        sys.exit(1)


if __name__ == "__main__":
    main()
