from tools.getDataBase import get_user_conn


def create_position(company_id, title, description, requirements, salary, location, is_active=True):
    """创建新职位"""
    conn, cursor = get_user_conn()
    try:
        # 创建职位
        cursor.execute(
            '''
            INSERT INTO positions (company_id, title, description, requirements, salary, location, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''',
            (company_id, title, description, requirements, salary, location, is_active)
        )
        
        conn.commit()
        return cursor.lastrowid, '职位创建成功'
    except Exception as e:
        print(f'创建职位出错：{e}')
        return None, '职位创建失败'


def get_company_positions(company_id):
    """获取公司的所有职位"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT id, title, description, requirements, salary, location, is_active, created_at, updated_at
            FROM positions
            WHERE company_id = %s
            ORDER BY updated_at DESC
            ''',
            (company_id,)
        )
        positions = cursor.fetchall()
        
        return [{
            'id': pos[0],
            'title': pos[1],
            'description': pos[2],
            'requirements': pos[3],
            'salary': pos[4],
            'location': pos[5],
            'is_active': pos[6],
            'created_at': pos[7],
            'updated_at': pos[8]
        } for pos in positions]
    except Exception as e:
        print(f'获取职位列表出错：{e}')
        return []


def get_position_details(position_id):
    """获取职位详情"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT id, company_id, title, description, requirements, salary, location, is_active, created_at, updated_at
            FROM positions
            WHERE id = %s
            ''',
            (position_id,)
        )
        pos = cursor.fetchone()
        
        if not pos:
            return None
        
        return {
            'id': pos[0],
            'company_id': pos[1],
            'title': pos[2],
            'description': pos[3],
            'requirements': pos[4],
            'salary': pos[5],
            'location': pos[6],
            'is_active': pos[7],
            'created_at': pos[8],
            'updated_at': pos[9]
        }
    except Exception as e:
        print(f'获取职位详情出错：{e}')
        return None


def update_position(position_id, title=None, description=None, requirements=None, salary=None, location=None, is_active=None):
    """更新职位信息"""
    conn, cursor = get_user_conn()
    try:
        # 获取当前职位信息
        current_pos = get_position_details(position_id)
        if not current_pos:
            return False, '职位不存在'
        
        # 更新字段
        updates = []
        params = []
        
        if title is not None:
            updates.append('title = %s')
            params.append(title)
        if description is not None:
            updates.append('description = %s')
            params.append(description)
        if requirements is not None:
            updates.append('requirements = %s')
            params.append(requirements)
        if salary is not None:
            updates.append('salary = %s')
            params.append(salary)
        if location is not None:
            updates.append('location = %s')
            params.append(location)
        if is_active is not None:
            updates.append('is_active = %s')
            params.append(is_active)
        
        if not updates:
            return False, '没有需要更新的信息'
        
        # 添加职位ID参数
        params.append(position_id)
        
        # 执行更新
        cursor.execute(
            f'UPDATE positions SET {", ".join(updates)} WHERE id = %s',
            tuple(params)
        )
        
        conn.commit()
        return True, '职位更新成功'
    except Exception as e:
        print(f'更新职位出错：{e}')
        return False, '职位更新失败'
    finally:
        cursor.close()
        conn.close()


def delete_position(position_id):
    """删除职位"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            'DELETE FROM positions WHERE id = %s',
            (position_id,)
        )
        
        conn.commit()
        return True, '职位删除成功'
    except Exception as e:
        print(f'删除职位出错：{e}')
        return False, '职位删除失败'
    finally:
        cursor.close()
        conn.close()


def get_position_applications(position_id):
    """获取职位的所有申请"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT a.id, a.resume_id, r.name, r.school, r.major, a.status, a.created_at
            FROM applications a
            JOIN resumes r ON a.resume_id = r.id
            WHERE a.position_id = %s
            ORDER BY a.created_at DESC
            ''',
            (position_id,)
        )
        applications = cursor.fetchall()
        
        return [{
            'id': app[0],
            'resume_id': app[1],
            'student_name': app[2],
            'school': app[3],
            'major': app[4],
            'status': app[5],
            'created_at': app[6]
        } for app in applications]
    except Exception as e:
        print(f'获取职位申请出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def get_application_details(application_id):
    """获取申请详情"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT a.id, a.resume_id, a.position_id, p.title, r.name, r.school, r.major, r.degree,
                   r.skills, r.phone, r.email, a.status, a.created_at
            FROM applications a
            JOIN resumes r ON a.resume_id = r.id
            JOIN positions p ON a.position_id = p.id
            WHERE a.id = %s
            ''',
            (application_id,)
        )
        app = cursor.fetchone()
        
        if not app:
            return None
        
        return {
            'id': app[0],
            'resume_id': app[1],
            'position_id': app[2],
            'position_title': app[3],
            'student_name': app[4],
            'school': app[5],
            'major': app[6],
            'degree': app[7],
            'skills': app[8],
            'phone': app[9],
            'email': app[10],
            'status': app[11],
            'created_at': app[12]
        }
    except Exception as e:
        print(f'获取申请详情出错：{e}')
        return None
    finally:
        cursor.close()
        conn.close()


def update_application_status(application_id, new_status):
    """更新申请状态"""
    conn, cursor = get_user_conn()
    try:
        # 验证状态值
        valid_statuses = ['pending', 'reviewed', 'interview', 'offer', 'rejected']
        if new_status not in valid_statuses:
            return False, '无效的状态值'
        
        # 更新状态
        cursor.execute(
            'UPDATE applications SET status = %s WHERE id = %s',
            (new_status, application_id)
        )
        
        conn.commit()
        return True, '状态更新成功'
    except Exception as e:
        print(f'更新申请状态出错：{e}')
        return False, '状态更新失败'
    finally:
        cursor.close()
        conn.close()


def get_all_positions():
    """获取所有可用职位（供学生浏览）"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT p.id, p.title, c.name as company_name, p.salary, p.location, p.description, p.requirements, p.is_active, p.created_at
            FROM positions p
            JOIN companies c ON p.company_id = c.id
            WHERE p.is_active = TRUE
            ORDER BY p.created_at DESC
            '''
        )
        positions = cursor.fetchall()
        
        return [{"id": pos[0],
                "title": pos[1],
                "company_name": pos[2],
                "salary": pos[3],
                "location": pos[4],
                "description": pos[5],
                "requirements": pos[6],
                "is_active": pos[7],
                "created_at": pos[8]
                } for pos in positions]
    except Exception as e:
        print(f'获取所有职位出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def get_positions_by_company_name(company_name):
    """根据公司名称获取职位"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            '''
            SELECT p.id, p.title, c.name as company_name, p.salary, p.location, p.description, p.requirements, p.is_active, p.created_at
            FROM positions p
            JOIN companies c ON p.company_id = c.id
            WHERE p.is_active = TRUE AND c.name LIKE %s
            ORDER BY p.created_at DESC
            ''',
            (f'%{company_name}%',)
        )
        positions = cursor.fetchall()
        
        return [{"id": pos[0],
                "title": pos[1],
                "company_name": pos[2],
                "salary": pos[3],
                "location": pos[4],
                "description": pos[5],
                "requirements": pos[6],
                "is_active": pos[7],
                "created_at": pos[8]
                } for pos in positions]
    except Exception as e:
        print(f'根据公司名称获取职位出错：{e}')
        return []