import pymysql

try:
    conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='campus_recruitment_system', 
        port=3306
    )
    cursor = conn.cursor()
    
    # 检查是否存在favorites表
    cursor.execute("SHOW TABLES LIKE 'favorites'")
    tables = cursor.fetchall()
    print('Tables found:', tables)
    
    if tables:
        # 查看表结构
        cursor.execute("DESCRIBE favorites")
        desc = cursor.fetchall()
        print('Table structure:')
        for field in desc:
            print(field)
    else:
        # 如果表不存在，创建表
        print('Creating favorites table...')
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                recruitment_unit VARCHAR(255) NOT NULL,
                recruitment_channel VARCHAR(255) NOT NULL,
                location VARCHAR(255) NOT NULL,
                time VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_favorite (user_id, recruitment_unit, recruitment_channel, location, time)
            )
        """)
        conn.commit()
        print('Table created successfully')
        
        # 再次查看表结构
        cursor.execute("DESCRIBE favorites")
        desc = cursor.fetchall()
        print('New table structure:')
        for field in desc:
            print(field)
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f'Error: {e}')
