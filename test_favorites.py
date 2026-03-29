import pymysql

# 测试数据库连接和favorites表结构
try:
    # 连接数据库
    conn = pymysql.connect(
        host='127.0.0.1', 
        user='root', 
        password='20041112',
        database='campus_recruitment_system', 
        port=3306
    )
    cursor = conn.cursor()
    
    print("数据库连接成功！")
    
    # 查看favorites表结构
    cursor.execute("DESCRIBE favorites")
    print("\nfavorites表结构：")
    for row in cursor.fetchall():
        print(row)
    
    # 查看favorites表中的数据
    cursor.execute("SELECT * FROM favorites LIMIT 10")
    print("\nfavorites表数据：")
    rows = cursor.fetchall()
    if rows:
        for row in rows:
            print(row)
    else:
        print("favorites表为空")
    
    # 关闭连接
    cursor.close()
    conn.close()
    print("\n测试完成！")
    
except Exception as e:
    print(f"测试失败：{e}")
    import traceback
    traceback.print_exc()