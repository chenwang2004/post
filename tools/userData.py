import hashlib
from tools.getDataBase import get_user_conn


def hash_password(password):
    """对密码进行哈希处理"""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password, email, phone=None):
    """注册新用户"""
    conn, cursor = get_user_conn()
    try:
        # 检查用户名是否已存在
        cursor.execute('SELECT id FROM users WHERE username = %s', (username,))
        if cursor.fetchone():
            return False, '用户名已存在'
        
        # 检查邮箱是否已存在
        cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
        if cursor.fetchone():
            return False, '邮箱已被注册'
        
        # 注册新用户
        hashed_password = hash_password(password)
        cursor.execute(
            'INSERT INTO users (username, password, email, phone) VALUES (%s, %s, %s, %s)',
            (username, hashed_password, email, phone)
        )
        conn.commit()
        return True, '注册成功'
    except Exception as e:
        print(f'注册用户出错：{e}')
        return False, '注册失败'
    finally:
        cursor.close()
        conn.close()


def login_user(username, password):
    """用户登录"""
    conn, cursor = get_user_conn()
    try:
        # 检查用户名是否存在
        cursor.execute('SELECT id, password FROM users WHERE username = %s', (username,))
        user = cursor.fetchone()
        
        if not user:
            return False, None, '用户名不存在'
        
        # 检查密码是否正确
        if hash_password(password) == user[1]:
            return True, user[0], '登录成功'
        else:
            return False, None, '密码错误'
    except Exception as e:
        print(f'用户登录出错：{e}')
        return False, None, '登录失败'
    finally:
        cursor.close()
        conn.close()


def get_user_info(user_id):
    """获取用户信息"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            'SELECT id, username, email, phone, role, created_at FROM users WHERE id = %s',
            (user_id,)
        )
        user_info = cursor.fetchone()
        
        if user_info:
            return {
                'id': user_info[0],
                'username': user_info[1],
                'email': user_info[2],
                'phone': user_info[3],
                'role': user_info[4],
                'created_at': user_info[5]
            }
        return None
    except Exception as e:
        print(f'获取用户信息出错：{e}')
        return None
    finally:
        cursor.close()
        conn.close()
