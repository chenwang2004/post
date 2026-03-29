import pymysql
from tools.getDataBase import get_user_conn


def create_resume(user_id, resume_name, is_default=False):
    """创建新简历"""
    conn, cursor = get_user_conn()
    try:
        # 如果设置为默认简历，先将其他简历设为非默认
        if is_default:
            cursor.execute(
                'UPDATE resumes SET is_default = FALSE WHERE user_id = %s',
                (user_id,)
            )
        
        # 创建新简历
        cursor.execute(
            'INSERT INTO resumes (user_id, resume_name, is_default) VALUES (%s, %s, %s)',
            (user_id, resume_name, is_default)
        )
        
        conn.commit()
        return cursor.lastrowid, '简历创建成功'
    except Exception as e:
        print(f'创建简历出错：{e}')
        return None, '简历创建失败'
    finally:
        pass


def get_user_resumes(user_id):
    """获取用户的所有简历"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            'SELECT id, resume_name, is_default, created_at, updated_at FROM resumes WHERE user_id = %s ORDER BY is_default DESC, updated_at DESC',
            (user_id,)
        )
        resumes = cursor.fetchall()
        
        return [{
            'id': resume[0],
            'resume_name': resume[1],
            'is_default': resume[2],
            'created_at': resume[3],
            'updated_at': resume[4]
        } for resume in resumes]
    except Exception as e:
        print(f'获取简历列表出错：{e}')
        return []
    finally:
        pass


def get_resume_details(resume_id):
    """获取简历详情，包括教育背景、实习经历和技能"""
    conn, cursor = get_user_conn()
    try:
        # 获取简历基本信息
        cursor.execute(
            'SELECT r.id, r.resume_name, r.is_default, r.created_at, r.updated_at, u.username ' +
            'FROM resumes r ' +
            'JOIN users u ON r.user_id = u.id ' +
            'WHERE r.id = %s',
            (resume_id,)
        )
        resume = cursor.fetchone()
        
        if not resume:
            return None
        
        # 获取教育背景
        cursor.execute(
            'SELECT id, school, major, degree, start_date, end_date FROM education WHERE resume_id = %s ORDER BY start_date DESC',
            (resume_id,)
        )
        education = cursor.fetchall()
        
        # 获取实习经历
        cursor.execute(
            'SELECT id, company, position, start_date, end_date, description FROM internships WHERE resume_id = %s ORDER BY start_date DESC',
            (resume_id,)
        )
        internships = cursor.fetchall()
        
        # 获取技能标签
        cursor.execute(
            'SELECT id, skill_name, proficiency FROM skills WHERE resume_id = %s',
            (resume_id,)
        )
        skills = cursor.fetchall()
        
        return {
            'resume_id': resume[0],
            'resume_name': resume[1],
            'is_default': resume[2],
            'created_at': resume[3],
            'updated_at': resume[4],
            'username': resume[5],
            'education': education,
            'internships': internships,
            'skills': skills
        }
    except Exception as e:
        print(f'获取简历详情出错：{e}')
        return None
    finally:
        pass


def update_resume(resume_id, resume_name, is_default=False, user_id=None):
    """更新简历信息"""
    conn, cursor = get_user_conn()
    try:
        # 验证简历属于该用户
        if user_id:
            cursor.execute(
                'SELECT id FROM resumes WHERE id = %s AND user_id = %s',
                (resume_id, user_id)
            )
            if not cursor.fetchone():
                return False, '无权修改该简历'
        
        # 如果设置为默认简历，先将其他简历设为非默认
        if is_default:
            # 获取用户ID
            cursor.execute('SELECT user_id FROM resumes WHERE id = %s', (resume_id,))
            user_id = cursor.fetchone()[0]
            
            cursor.execute(
                'UPDATE resumes SET is_default = FALSE WHERE user_id = %s',
                (user_id,)
            )
        
        # 更新简历信息
        cursor.execute(
            'UPDATE resumes SET resume_name = %s, is_default = %s WHERE id = %s',
            (resume_name, is_default, resume_id)
        )
        
        conn.commit()
        return True, '简历更新成功'
    except Exception as e:
        print(f'更新简历出错：{e}')
        return False, '简历更新失败'
    finally:
        pass
        conn.close()


def delete_resume(resume_id, user_id):
    """删除简历"""
    conn, cursor = get_user_conn()
    try:
        # 验证简历属于该用户
        cursor.execute(
            'SELECT id FROM resumes WHERE id = %s AND user_id = %s',
            (resume_id, user_id)
        )
        if not cursor.fetchone():
            return False, '无权删除该简历'
        
        # 删除简历
        cursor.execute('DELETE FROM resumes WHERE id = %s', (resume_id,))
        
        conn.commit()
        return True, '简历删除成功'
    except Exception as e:
        print(f'删除简历出错：{e}')
        return False, '简历删除失败'
    finally:
        cursor.close()
        conn.close()


def add_education(resume_id, school, major, degree, start_date, end_date=None):
    """添加教育背景"""
    conn, cursor = None, None
    try:
        # 建立数据库连接
        conn, cursor = get_user_conn()
        
        # 处理日期格式：将YYYY-MM转换为YYYY-MM-DD
        if start_date and len(start_date) == 7:  # 匹配 YYYY-MM 格式
            start_date += '-01'  # 添加默认日
        if end_date and len(end_date) == 7:  # 匹配 YYYY-MM 格式
            end_date += '-01'  # 添加默认日
            
        print(f'数据库连接成功，准备添加教育背景：resume_id={resume_id}, school={school}, major={major}, degree={degree}, start_date={start_date}, end_date={end_date}')
        
        # 执行插入操作
        sql = 'INSERT INTO education (resume_id, school, major, degree, start_date, end_date) VALUES (%s, %s, %s, %s, %s, %s)'
        params = (resume_id, school, major, degree, start_date, end_date)
        cursor.execute(sql, params)
        
        # 提交事务
        conn.commit()
        print(f'教育背景添加成功，ID: {cursor.lastrowid}')
        return cursor.lastrowid, '教育背景添加成功'
    except pymysql.MySQLError as e:
        # 数据库错误
        try:
            if len(e.args) >= 2:
                error_code, error_message = e.args
                print(f'添加教育背景数据库错误：代码={error_code}, 消息={error_message}')
            else:
                error_message = str(e)
                error_code = None
                print(f'添加教育背景数据库错误：消息={error_message}')
        except ValueError:
            error_message = str(e)
            error_code = None
            print(f'添加教育背景数据库错误：消息={error_message}')
        
        if 'sql' in locals():
            print(f'SQL: {sql}')
        if 'params' in locals():
            print(f'参数: {params}')
        if conn:
            conn.rollback()
        return None, f'教育背景添加失败：{error_message}'
    except Exception as e:
        # 其他错误
        print(f'添加教育背景未知错误：{e}')
        import traceback
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None, f'教育背景添加失败：{str(e)}'
    finally:
        pass
        print('数据库连接已关闭')


def update_education(edu_id, school, major, degree, start_date, end_date=None):
    """更新教育背景"""
    conn, cursor = get_user_conn()
    try:
        # 处理日期格式：将YYYY-MM转换为YYYY-MM-DD
        if start_date and len(start_date) == 7:  # 匹配 YYYY-MM 格式
            start_date += '-01'  # 添加默认日
        if end_date and len(end_date) == 7:  # 匹配 YYYY-MM 格式
            end_date += '-01'  # 添加默认日
            
        cursor.execute(
            'UPDATE education SET school = %s, major = %s, degree = %s, start_date = %s, end_date = %s WHERE id = %s',
            (school, major, degree, start_date, end_date, edu_id)
        )
        
        conn.commit()
        return True, '教育背景更新成功'
    except Exception as e:
        print(f'更新教育背景出错：{e}')
        return False, '教育背景更新失败'
    finally:
        cursor.close()
        conn.close()


def delete_education(edu_id):
    """删除教育背景"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute('DELETE FROM education WHERE id = %s', (edu_id,))
        
        conn.commit()
        return True, '教育背景删除成功'
    except Exception as e:
        print(f'删除教育背景出错：{e}')
        return False, '教育背景删除失败'
    finally:
        cursor.close()
        conn.close()


def add_internship(resume_id, company, position, start_date, end_date=None, description=''):
    """添加实习经历"""
    conn, cursor = None, None
    try:
        # 建立数据库连接
        conn, cursor = get_user_conn()
        
        # 处理日期格式：将YYYY-MM转换为YYYY-MM-DD
        if start_date and len(start_date) == 7:  # 匹配 YYYY-MM 格式
            start_date += '-01'  # 添加默认日
        if end_date and len(end_date) == 7:  # 匹配 YYYY-MM 格式
            end_date += '-01'  # 添加默认日
            
        print(f'数据库连接成功，准备添加实习经历：resume_id={resume_id}, company={company}, position={position}, start_date={start_date}, end_date={end_date}')
        
        # 执行插入操作
        sql = 'INSERT INTO internships (resume_id, company, position, start_date, end_date, description) VALUES (%s, %s, %s, %s, %s, %s)'
        params = (resume_id, company, position, start_date, end_date, description)
        cursor.execute(sql, params)
        
        # 提交事务
        conn.commit()
        print(f'实习经历添加成功，ID: {cursor.lastrowid}')
        return cursor.lastrowid, '实习经历添加成功'
    except pymysql.MySQLError as e:
        # 数据库错误
        try:
            if len(e.args) >= 2:
                error_code, error_message = e.args
                print(f'添加实习经历数据库错误：代码={error_code}, 消息={error_message}')
            else:
                error_message = str(e)
                error_code = None
                print(f'添加实习经历数据库错误：消息={error_message}')
        except ValueError:
            error_message = str(e)
            error_code = None
            print(f'添加实习经历数据库错误：消息={error_message}')
        
        if 'sql' in locals():
            print(f'SQL: {sql}')
        if 'params' in locals():
            print(f'参数: {params}')
        if conn:
            conn.rollback()
        return None, f'实习经历添加失败：{error_message}'
    except Exception as e:
        # 其他错误
        print(f'添加实习经历未知错误：{e}')
        import traceback
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None, f'实习经历添加失败：{str(e)}'
    finally:
        # 确保资源释放
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        print('数据库连接已关闭')


def update_internship(inter_id, company, position, start_date, end_date=None, description=''):
    """更新实习经历"""
    conn, cursor = get_user_conn()
    try:
        # 处理日期格式：将YYYY-MM转换为YYYY-MM-DD
        if start_date and len(start_date) == 7:  # 匹配 YYYY-MM 格式
            start_date += '-01'  # 添加默认日
        if end_date and len(end_date) == 7:  # 匹配 YYYY-MM 格式
            end_date += '-01'  # 添加默认日
            
        cursor.execute(
            'UPDATE internships SET company = %s, position = %s, start_date = %s, end_date = %s, description = %s WHERE id = %s',
            (company, position, start_date, end_date, description, inter_id)
        )
        
        conn.commit()
        return True, '实习经历更新成功'
    except Exception as e:
        print(f'更新实习经历出错：{e}')
        return False, '实习经历更新失败'
    finally:
        cursor.close()
        conn.close()


def delete_internship(inter_id):
    """删除实习经历"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute('DELETE FROM internships WHERE id = %s', (inter_id,))
        
        conn.commit()
        return True, '实习经历删除成功'
    except Exception as e:
        print(f'删除实习经历出错：{e}')
        return False, '实习经历删除失败'
    finally:
        cursor.close()
        conn.close()


def add_skill(resume_id, skill_name, proficiency='intermediate'):
    """添加技能标签"""
    conn, cursor = None, None
    try:
        # 建立数据库连接
        conn, cursor = get_user_conn()
        print(f'数据库连接成功，准备添加技能：resume_id={resume_id}, skill_name={skill_name}, proficiency={proficiency}')
        
        # 检查技能是否已存在
        check_sql = 'SELECT id FROM skills WHERE resume_id = %s AND skill_name = %s'
        cursor.execute(check_sql, (resume_id, skill_name))
        if cursor.fetchone():
            print(f'技能 {skill_name} 已存在')
            return None, '该技能已存在'
        
        # 添加技能
        insert_sql = 'INSERT INTO skills (resume_id, skill_name, proficiency) VALUES (%s, %s, %s)'
        params = (resume_id, skill_name, proficiency)
        cursor.execute(insert_sql, params)
        
        # 提交事务
        conn.commit()
        print(f'技能添加成功，ID: {cursor.lastrowid}')
        return cursor.lastrowid, '技能添加成功'
    except pymysql.MySQLError as e:
        # 数据库错误
        try:
            if len(e.args) >= 2:
                error_code, error_message = e.args
                print(f'添加技能数据库错误：代码={error_code}, 消息={error_message}')
            else:
                error_message = str(e)
                error_code = None
                print(f'添加技能数据库错误：消息={error_message}')
        except ValueError:
            error_message = str(e)
            error_code = None
            print(f'添加技能数据库错误：消息={error_message}')
        
        if 'insert_sql' in locals():
            print(f'SQL: {insert_sql}')
        if 'params' in locals():
            print(f'参数: {params}')
        if conn:
            conn.rollback()
        return None, f'技能添加失败：{error_message}'
    except Exception as e:
        # 其他错误
        print(f'添加技能未知错误：{e}')
        import traceback
        traceback.print_exc()
        if conn:
            conn.rollback()
        return None, f'技能添加失败：{str(e)}'
    finally:
        # 确保资源释放
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        print('数据库连接已关闭')


def update_skill(skill_id, skill_name, proficiency='intermediate'):
    """更新技能标签"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute(
            'UPDATE skills SET skill_name = %s, proficiency = %s WHERE id = %s',
            (skill_name, proficiency, skill_id)
        )
        
        conn.commit()
        return True, '技能更新成功'
    except Exception as e:
        print(f'更新技能出错：{e}')
        return False, '技能更新失败'
    finally:
        cursor.close()
        conn.close()


def delete_skill(skill_id):
    """删除技能标签"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute('DELETE FROM skills WHERE id = %s', (skill_id,))
        
        conn.commit()
        return True, '技能删除成功'
    except Exception as e:
        print(f'删除技能出错：{e}')
        return False, '技能删除失败'
    finally:
        cursor.close()
        conn.close()


def apply_job(resume_id, position_id):
    """投递简历到某个职位"""
    conn, cursor = get_user_conn()
    try:
        # 检查是否已经投递过
        cursor.execute(
            'SELECT id FROM applications WHERE resume_id = %s AND position_id = %s',
            (resume_id, position_id)
        )
        if cursor.fetchone():
            return False, '您已经投递过该职位'
        
        # 创建投递记录
        cursor.execute(
            'INSERT INTO applications (resume_id, position_id, status) VALUES (%s, %s, %s)',
            (resume_id, position_id, 'pending')
        )
        conn.commit()
        return True, '简历投递成功'
    except Exception as e:
        print(f'投递简历出错：{e}')
        return False, '简历投递失败'
    finally:
        cursor.close()
        conn.close()


def get_user_applications(user_id):
    """获取用户的所有投递记录"""
    conn, cursor = get_user_conn()
    try:
        # 获取用户的所有简历ID
        cursor.execute('SELECT id FROM resumes WHERE user_id = %s', (user_id,))
        resume_ids = [str(row[0]) for row in cursor.fetchall()]
        
        if not resume_ids:
            return []
        
        # 获取这些简历的投递记录
        query = '''
            SELECT a.id, a.position_id, p.title, c.name, a.status, a.created_at, r.resume_name
            FROM applications a
            JOIN positions p ON a.position_id = p.id
            JOIN companies c ON p.company_id = c.id
            JOIN resumes r ON a.resume_id = r.id
            WHERE a.resume_id IN ({})
            ORDER BY a.created_at DESC
        '''.format(','.join(resume_ids))
        cursor.execute(query)
        applications = cursor.fetchall()
        
        return applications
    except Exception as e:
        print(f'获取投递记录出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def get_application_status(status):
    """获取投递状态的中文描述"""
    status_map = {
        'pending': '待处理',
        'reviewed': '已查看',
        'interview': '面试邀请',
        'offer': '已录用',
        'rejected': '已拒绝'
    }
    return status_map.get(status, status)


def get_resume_groups():
    """获取所有简历分组"""
    return [
        {'id': 'pending', 'name': '待联系'},
        {'id': 'interview', 'name': '已面试'},
        {'id': 'offer', 'name': '拟录用'}
    ]


def get_resumes_by_group(company_id, group_id):
    """根据分组获取简历"""
    conn, cursor = get_user_conn()
    try:
        # 转换分组ID为状态值
        group_status_map = {
            'pending': '待联系',
            'interview': '已面试',
            'offer': '拟录用'
        }
        status_name = group_status_map.get(group_id, '待联系')
        
        # 获取该分组的简历
        cursor.execute(
            '''
            SELECT r.id, r.name, r.school, r.major, r.degree, r.skills, r.status, r.status_name,
                   r.phone, r.email, r.education_period, r.internship_count, r.latest_company,
                   r.latest_position, r.internship_period, r.application_date
            FROM resumes r
            WHERE r.company_id = %s AND r.status_name = %s
            ORDER BY r.application_date DESC
            ''',
            (company_id, status_name)
        )
        resumes = cursor.fetchall()
        
        # 转换为字典列表
        resume_list = []
        for resume in resumes:
            resume_list.append({
                'id': resume[0],
                'name': resume[1],
                'school': resume[2],
                'major': resume[3],
                'degree': resume[4],
                'skills': resume[5],
                'status': resume[6],
                'status_name': resume[7],
                'phone': resume[8],
                'email': resume[9],
                'education_period': resume[10],
                'internship_count': resume[11],
                'latest_company': resume[12],
                'latest_position': resume[13],
                'internship_period': resume[14],
                'application_date': resume[15]
            })
        
        return resume_list
    except Exception as e:
        print(f'获取分组简历出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def update_resume_group(resume_id, group_id):
    """更新简历分组"""
    conn, cursor = get_user_conn()
    try:
        # 转换分组ID为状态值
        group_status_map = {
            'pending': ('pending', '待联系'),
            'interview': ('interview', '已面试'),
            'offer': ('offer', '拟录用')
        }
        status, status_name = group_status_map.get(group_id, ('pending', '待联系'))
        
        # 更新简历状态
        cursor.execute(
            'UPDATE resumes SET status = %s, status_name = %s WHERE id = %s',
            (status, status_name, resume_id)
        )
        conn.commit()
        return True, f'简历已更新到分组：{status_name}'
    except Exception as e:
        print(f'更新简历分组出错：{e}')
        return False, '更新分组失败'
    finally:
        cursor.close()
        conn.close()


def search_student_resumes(keyword=None, school=None, major=None, degree=None, skills=None, experience=None):
    """搜索学生简历"""
    conn, cursor = get_user_conn()
    try:
        # 构建查询条件
        conditions = []
        params = []
        
        if keyword:
            conditions.append('(r.name LIKE %s OR r.school LIKE %s OR r.major LIKE %s OR r.skills LIKE %s)')
            keyword_param = f'%{keyword}%'
            params.extend([keyword_param, keyword_param, keyword_param, keyword_param])
        
        if school:
            conditions.append('r.school LIKE %s')
            params.append(f'%{school}%')
        
        if major:
            conditions.append('r.major LIKE %s')
            params.append(f'%{major}%')
        
        if degree:
            conditions.append('r.degree = %s')
            params.append(degree)
        
        if skills:
            for skill in skills:
                conditions.append('r.skills LIKE %s')
                params.append(f'%{skill}%')
        
        if experience:
            conditions.append('r.internship_count >= %s')
            params.append(int(experience))
        
        # 构建完整的SQL查询
        base_query = '''
            SELECT r.id, r.name, r.school, r.major, r.degree, r.skills, r.status, r.status_name,
                   r.phone, r.email, r.education_period, r.internship_count, r.latest_company,
                   r.latest_position, r.internship_period, r.application_date
            FROM resumes r
        '''
        
        if conditions:
            query = base_query + ' WHERE ' + ' AND '.join(conditions)
        else:
            query = base_query
        
        query += ' ORDER BY r.application_date DESC'
        
        # 执行查询
        cursor.execute(query, tuple(params))
        resumes = cursor.fetchall()
        
        # 转换为字典列表
        resume_list = []
        for resume in resumes:
            resume_list.append({
                'id': resume[0],
                'name': resume[1],
                'school': resume[2],
                'major': resume[3],
                'degree': resume[4],
                'skills': resume[5],
                'status': resume[6],
                'status_name': resume[7],
                'phone': resume[8],
                'email': resume[9],
                'education_period': resume[10],
                'internship_count': resume[11],
                'latest_company': resume[12],
                'latest_position': resume[13],
                'internship_period': resume[14],
                'application_date': resume[15]
            })
        
        return resume_list
    except Exception as e:
        print(f'搜索学生简历出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def get_schools():
    """获取所有学校列表"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute('SELECT DISTINCT school FROM resumes WHERE school IS NOT NULL AND school != "" ORDER BY school')
        schools = [row[0] for row in cursor.fetchall()]
        return schools
    except Exception as e:
        print(f'获取学校列表出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()


def get_majors():
    """获取所有专业列表"""
    conn, cursor = get_user_conn()
    try:
        cursor.execute('SELECT DISTINCT major FROM resumes WHERE major IS NOT NULL AND major != "" ORDER BY major')
        majors = [row[0] for row in cursor.fetchall()]
        return majors
    except Exception as e:
        print(f'获取专业列表出错：{e}')
        return []
    finally:
        cursor.close()
        conn.close()