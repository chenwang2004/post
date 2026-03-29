import pymysql

def create_database():
    try:
        # 连接到MySQL服务器
        conn = pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='20041112',
            port=3306
        )
        cursor = conn.cursor()
        
        # 创建数据库
        cursor.execute('CREATE DATABASE IF NOT EXISTS campus_recruitment_system;')
        print('数据库创建成功！')
        
        # 使用新创建的数据库
        cursor.execute('USE campus_recruitment_system;')
        
        # 读取SQL文件内容
        with open('database_schema.sql', 'r', encoding='utf-8') as f:
            sql_commands = f.read().split(';')
        
        # 执行SQL命令
        for command in sql_commands:
            if command.strip():
                cursor.execute(command)
        
        conn.commit()
        print('表结构创建成功！')
        
    except Exception as e:
        print(f'执行出错：{e}')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == '__main__':
    create_database()
