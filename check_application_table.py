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
    
    # 查看applications表结构
    cursor.execute("DESCRIBE applications")
    desc = cursor.fetchall()
    print('Applications table structure:')
    for field in desc:
        print(field)
    
    # 查看applications表中的数据
    cursor.execute("SELECT * FROM applications")
    data = cursor.fetchall()
    print('\nApplications data:')
    for row in data:
        print(row)
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
