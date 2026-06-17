"""
迁移: initial
版本: 001
描述: 初始化数据库迁移记录表
"""

import sqlite3


def upgrade(conn: sqlite3.Connection):
    """
    升级数据库
    创建迁移记录表（如果尚不存在）
    """
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            version TEXT NOT NULL UNIQUE,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            description TEXT
        )
    """)
    conn.commit()


def downgrade(conn: sqlite3.Connection):
    """
    降级数据库
    删除迁移记录表
    """
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS migrations")
    conn.commit()
