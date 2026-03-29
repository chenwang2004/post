import pymysql
import hashlib

# 连接到MySQL数据库
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='20041112',
    database='campus_recruitment_system'
)

# 检查用户是否存在
try:
    with conn.cursor() as cursor:
        # 检查testuser是否存在
        sql = "SELECT id, username, password FROM users WHERE username = %s"
        cursor.execute(sql, ('testuser',))
        user = cursor.fetchone()
        
        if user:
            print("用户存在:")
            print(f"ID: {user[0]}")
            print(f"用户名: {user[1]}")
            print(f"密码哈希: {user[2]}")
        else:
            print("用户不存在")
            
            # 如果用户不存在，创建一个测试用户
            print("正在创建测试用户...")
            hashed_password = hashlib.sha256('testpassword'.encode()).hexdigest()
            sql = "INSERT INTO users (username, password, email, phone) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, ('testuser', hashed_password, 'test@example.com', '13800138000'))
            conn.commit()
            print("测试用户创建成功")
            
            # 再次查询创建的用户
            cursor.execute(sql, ('testuser',))
            user = cursor.fetchone()
            if user:
                print("新创建的用户:")
                print(f"ID: {user[0]}")
                print(f"用户名: {user[1]}")
                print(f"密码哈希: {user[2]}")
                
finally:
    conn.close()

# 生成密码哈希进行比较
hashed_password = hashlib.sha256('testpassword'.encode()).hexdigest()
print(f"测试密码哈希: {hashed_password}")