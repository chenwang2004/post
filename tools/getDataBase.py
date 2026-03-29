import pymysql
from sqlalchemy import create_engine
import threading

# 创建线程本地存储，用于存储每个线程的数据库连接
local_storage = threading.local()

# 连接原始数据库（招聘数据）
def get_conn():
    # 检查当前线程是否已有连接
    if hasattr(local_storage, 'conn') and local_storage.conn is not None:
        try:
            # 测试连接是否有效
            local_storage.conn.ping()
            return local_storage.conn, local_storage.cursor
        except Exception:
            # 连接无效，关闭并重新创建
            if hasattr(local_storage, 'cursor') and local_storage.cursor is not None:
                try:
                    local_storage.cursor.close()
                except Exception:
                    pass
            if hasattr(local_storage, 'conn') and local_storage.conn is not None:
                try:
                    local_storage.conn.close()
                except Exception:
                    pass
    
    # 创建新连接
    conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='excel_system', 
        port=3306,
        autocommit=True
    )
    cursor = conn.cursor()
    
    # 存储到线程本地存储
    local_storage.conn = conn
    local_storage.cursor = cursor
    
    return conn, cursor

# 关闭原始数据库连接
def close_conn():
    if hasattr(local_storage, 'cursor') and local_storage.cursor is not None:
        try:
            local_storage.cursor.close()
            local_storage.cursor = None
        except Exception:
            pass
    if hasattr(local_storage, 'conn') and local_storage.conn is not None:
        try:
            local_storage.conn.close()
            local_storage.conn = None
        except Exception:
            pass

# 连接新数据库（用户和简历管理）
def get_user_conn():
    # 检查当前线程是否已有连接
    if hasattr(local_storage, 'user_conn') and local_storage.user_conn is not None:
        try:
            # 测试连接是否有效
            local_storage.user_conn.ping()
            return local_storage.user_conn, local_storage.user_cursor
        except Exception:
            # 连接无效，关闭并重新创建
            if hasattr(local_storage, 'user_cursor') and local_storage.user_cursor is not None:
                try:
                    local_storage.user_cursor.close()
                except Exception:
                    pass
            if hasattr(local_storage, 'user_conn') and local_storage.user_conn is not None:
                try:
                    local_storage.user_conn.close()
                except Exception:
                    pass
    
    # 创建新连接
    conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='campus_recruitment_system', 
        port=3306,
        autocommit=True
    )
    cursor = conn.cursor()
    
    # 存储到线程本地存储
    local_storage.user_conn = conn
    local_storage.user_cursor = cursor
    
    return conn, cursor

# 关闭新数据库连接
def close_user_conn():
    if hasattr(local_storage, 'user_cursor') and local_storage.user_cursor is not None:
        try:
            local_storage.user_cursor.close()
            local_storage.user_cursor = None
        except Exception:
            pass
    if hasattr(local_storage, 'user_conn') and local_storage.user_conn is not None:
        try:
            local_storage.user_conn.close()
            local_storage.user_conn = None
        except Exception:
            pass