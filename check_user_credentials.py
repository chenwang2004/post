import pymysql
import hashlib

def hash_password(password):
    """使用MD5哈希密码（如果应用使用了这种方式）"""
    return hashlib.md5(password.encode('utf-8')).hexdigest()

try:
    conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='campus_recruitment_system', 
        port=3306
    )
    cursor = conn.cursor()
    
    # 查看用户表结构
    cursor.execute("DESCRIBE users")
    desc = cursor.fetchall()
    print('Users table structure:')
    for field in desc:
        print(field)
    
    # 查看用户数据
    cursor.execute("SELECT id, username, password FROM users")
    users = cursor.fetchall()
    print('\nUsers with passwords:')
    for user in users:
        print(f'ID: {user[0]}, Username: {user[1]}, Password: {user[2]}')
    
    # 测试密码哈希
    test_password = '20041112'
    md5_hash = hash_password(test_password)
    print(f'\nMD5 hash of "{test_password}": {md5_hash}')
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f'Error: {e}')
