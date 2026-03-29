import pymysql
import hashlib

# 连接到MySQL数据库
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='20041112',
    database='campus_recruitment_system'
)

# 更新用户密码
try:
    with conn.cursor() as cursor:
        # 生成新的密码哈希
        new_password = 'testpassword'
        hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
        
        # 更新用户密码
        sql = "UPDATE users SET password = %s WHERE username = %s"
        cursor.execute(sql, (hashed_password, 'testuser'))
        conn.commit()
        
        print(f"用户'testuser'的密码已更新为'{new_password}'")
        print(f"新的密码哈希: {hashed_password}")
        
        # 验证更新
        sql = "SELECT password FROM users WHERE username = %s"
        cursor.execute(sql, ('testuser',))
        user = cursor.fetchone()
        if user:
            print(f"数据库中的密码哈希: {user[0]}")
            print(f"密码哈希匹配: {user[0] == hashed_password}")
            
finally:
    conn.close()