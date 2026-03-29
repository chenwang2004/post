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
    
    # 创建投递记录表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            resume_id INT NOT NULL,
            recruitment_unit VARCHAR(100) NOT NULL,
            recruitment_channel VARCHAR(100) NOT NULL,
            location VARCHAR(100) NOT NULL,
            time VARCHAR(50) NOT NULL,
            application_status VARCHAR(50) DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    print('Application table created successfully')
    
    # 查看表结构
    cursor.execute("DESCRIBE applications")
    desc = cursor.fetchall()
    print('Table structure:')
    for field in desc:
        print(field)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
