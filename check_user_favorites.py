import pymysql

try:
    # 连接用户数据库
    user_conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='campus_recruitment_system', 
        port=3306
    )
    user_cursor = user_conn.cursor()
    
    # 检查用户表
    user_cursor.execute("SHOW TABLES LIKE 'users'")
    user_tables = user_cursor.fetchall()
    print('Users table found:', user_tables)
    
    if user_tables:
        # 查看用户数据
        user_cursor.execute("SELECT id, username FROM users")
        users = user_cursor.fetchall()
        print('Users:')
        for user in users:
            print(user)
            
            # 查看每个用户的收藏数据
            user_id = user[0]
            user_cursor.execute("SELECT * FROM favorites WHERE user_id = %s", (user_id,))
            favorites = user_cursor.fetchall()
            print(f'Favorites for user {user_id}: {favorites}')
    
    user_cursor.close()
    user_conn.close()
    
    # 连接招聘数据数据库
    recruitment_conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='excel_system', 
        port=3306
    )
    recruitment_cursor = recruitment_conn.cursor()
    
    # 检查招聘数据表
    recruitment_cursor.execute("SHOW TABLES LIKE 'cleaned_campus_recruitment_20260111_141403'")
    recruitment_tables = recruitment_cursor.fetchall()
    print('Recruitment table found:', recruitment_tables)
    
    recruitment_cursor.close()
    recruitment_conn.close()
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
