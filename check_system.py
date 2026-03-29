"""
豆瓣电影系统功能测试脚本
用于检查系统是否正常运行
"""

import sys
import os

def check_imports():
    """检查必要的依赖包"""
    print("=" * 50)
    print("检查依赖包...")
    print("=" * 50)
    
    required_packages = [
        ('flask', 'Flask'),
        ('pymysql', 'PyMySQL'),
        ('pandas', 'Pandas'),
        ('pyecharts', 'PyEcharts'),
        ('openpyxl', 'OpenPyXL (Excel导出)'),
    ]
    
    all_ok = True
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"✓ {name} - 已安装")
        except ImportError:
            print(f"✗ {name} - 未安装 (pip install {package})")
            all_ok = False
    
    return all_ok

def check_files():
    """检查必要的文件"""
    print("\n" + "=" * 50)
    print("检查系统文件...")
    print("=" * 50)
    
    required_files = [
        'app.py',
        'tools/getDataBase.py',
        'tools/homeData.py',
        'templates/base.html',
        'templates/login.html',
        'templates/register.html',
        'templates/home.html',
        'templates/search.html',
        'templates/profile.html',
        'templates/change_password.html',
        'templates/favorites.html',
        'templates/advanced_search.html',
        'database_setup.sql',
    ]
    
    all_ok = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file} - 存在")
        else:
            print(f"✗ {file} - 缺失")
            all_ok = False
    
    return all_ok

def check_database_config():
    """检查数据库配置"""
    print("\n" + "=" * 50)
    print("检查数据库配置...")
    print("=" * 50)
    
    try:
        from tools.getDataBase import get_conn
        print("✓ 数据库配置文件存在")
        
        try:
            conn, cursor = get_conn()
            print("✓ 数据库连接成功")
            
            # 检查必要的表
            cursor.execute("SHOW TABLES")
            tables = [table[0] for table in cursor.fetchall()]
            
            required_tables = ['users', 'movies', 'favorites']
            for table in required_tables:
                if table in tables:
                    print(f"✓ 表 {table} 存在")
                else:
                    print(f"✗ 表 {table} 不存在 - 请执行 database_setup.sql")
            
            conn.close()
            return True
        except Exception as e:
            print(f"✗ 数据库连接失败: {str(e)}")
            print("  请检查:")
            print("  1. MySQL服务是否启动")
            print("  2. tools/getDataBase.py中的连接信息是否正确")
            print("  3. 数据库hbdoban是否存在")
            return False
    except ImportError:
        print("✗ 无法导入数据库配置")
        return False

def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("豆瓣电影系统 - 环境检查工具")
    print("=" * 50)
    
    results = []
    
    # 检查依赖包
    results.append(("依赖包", check_imports()))
    
    # 检查文件
    results.append(("系统文件", check_files()))
    
    # 检查数据库
    results.append(("数据库", check_database_config()))
    
    # 总结
    print("\n" + "=" * 50)
    print("检查结果总结")
    print("=" * 50)
    
    all_pass = True
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
        if not result:
            all_pass = False
    
    print("\n" + "=" * 50)
    if all_pass:
        print("✓ 所有检查通过！系统可以正常运行")
        print("运行命令: python app.py")
    else:
        print("✗ 存在问题，请根据上述提示解决")
    print("=" * 50)

if __name__ == '__main__':
    main()
