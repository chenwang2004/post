import hashlib
import pandas as pd
import io
import pymysql
from tools.getDataBase import get_conn, get_user_conn
from flask import Flask, render_template, request, session
from flask import redirect, url_for, flash, jsonify, send_file

# 导入工具文件中的函数
from tools.recruitmentData import *
from tools.userData import register_user, login_user, get_user_info
from tools.resumeData import *

# 创建Flask的对象，指定静态文件和模板文件
app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'ywqqq'




# 实现一个视图函数，作为根路由
@app.route('/')
def rootRoute():
    return redirect(url_for('home'))


# 登录页面
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        success, user_id, message = login_user(username, password)
        
        if success:
            # 登录成功，设置会话
            session['user_id'] = user_id
            session['username'] = username
            
            # 获取用户简历列表
            from tools.resumeData import get_user_resumes
            user_resumes = get_user_resumes(user_id)
            session['user_resumes'] = user_resumes
            
            flash('登录成功！', 'success')
            return redirect(url_for('home'))
        else:
            flash(message, 'danger')
    
    return render_template('login.html')


# 注册页面
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        email = request.form['email']
        phone = request.form['phone']
        
        # 验证密码
        if password != confirm_password:
            flash('两次输入的密码不一致！', 'danger')
            return redirect(url_for('register'))
        
        # 注册用户
        success, message = register_user(username, password, email, phone)
        
        if success:
            flash('注册成功，请登录！', 'success')
            return redirect(url_for('login'))
        else:
            flash(message, 'danger')
    
    return render_template('register.html')


# 注销功能
@app.route('/logout')
def logout():
    session.clear()
    flash('已成功注销！', 'success')
    return redirect(url_for('home'))


# 首页
@app.route('/home')
def home():
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    page_size = 20  # 固定每页显示20条数据
    
    # 获取招聘数据
    recruitment_data, total = getAllRecruitmentData(page, page_size)
    
    # 获取用户收藏的招聘信息
    favorite_recruitments = []
    if session.get('user_id'):
        try:
            user_conn, user_cursor = get_user_conn()
            user_cursor.execute('SELECT recruitment_unit, recruitment_channel, location, time FROM favorites WHERE user_id = %s', (session.get('user_id'),))
            favorite_recruitments = user_cursor.fetchall()
        except Exception as e:
            print(f'获取收藏信息出错：{e}')
            favorite_recruitments = []
    
    # 获取所有招聘渠道
    channels = get_all_channels()
    
    # 为每个渠道获取对应的招聘信息数量
    channel_data = []
    for channel in channels:
        channel_count = get_recruitment_count_by_channel(channel)
        channel_data.append({"name": channel, "count": channel_count})
    
    # 获取按渠道统计的招聘数据
    recruitment_by_channel = getRecruitmentByChannel()
    
    # 获取招聘渠道排名前10
    top_channels = getTopChannels()
    
    # 获取其他招聘渠道
    other_channels = getOtherChannels()
    
    # 获取按年份统计的招聘数据
    recruitment_by_year = getRecruitmentByYear()
    
    # 获取招聘单位排名前10
    top_companies = getTopCompanies()
    
    # 获取按地点统计的招聘数据
    recruitment_by_location = getRecruitmentByLocation()
    
    # 获取按月份统计的招聘数据
    recruitment_by_month = getRecruitmentByMonth()
    
    # 计算总页数
    total_pages = (total + page_size - 1) // page_size
    
    return render_template('home.html', 
                          recruitment_data=recruitment_data, 
                          favorite_recruitments=favorite_recruitments,
                          channel_data=channel_data,
                          recruitment_by_channel=recruitment_by_channel,
                          top_channels=top_channels,
                          other_channels=other_channels,
                          recruitment_by_year=recruitment_by_year,
                          top_companies=top_companies,
                          recruitment_by_location=recruitment_by_location,
                          recruitment_by_month=recruitment_by_month,
                          page=page,
                          page_size=page_size,
                          total=total,
                          total_pages=total_pages)


# 搜索功能
@app.route('/search', methods=['GET', 'POST'])
def search():
    keyword = request.args.get('keyword', '')
    
    if request.method == 'POST':
        keyword = request.form.get('keyword', '')
        return redirect(url_for('search', keyword=keyword))
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    page_size = 20  # 固定每页显示20条数据
    
    # 获取搜索结果
    search_results, total = get_search_results(keyword, page, page_size)
    
    # 为每个招聘信息获取对应的职位信息
    data = []
    
    # 获取用户简历列表
    user_resumes = []
    favorite_set = set()
    application_set = set()
    
    if session.get('user_id'):
        # 获取用户简历列表
        from tools.resumeData import get_user_resumes
        user_resumes = get_user_resumes(session.get('user_id'))
        
        # 获取用户收藏的招聘信息和投递记录
        try:
            user_conn, user_cursor = get_user_conn()
            
            # 查询用户收藏的所有记录
            user_cursor.execute(
                'SELECT recruitment_unit, recruitment_channel, location, time FROM favorites WHERE user_id = %s', 
                (session.get('user_id'),)
            )
            favorites = user_cursor.fetchall()
            
            # 将收藏记录转换为元组集合，方便判断
            favorite_set = set(favorites)
            
            # 查询用户投递的所有记录
            user_cursor.execute(
                'SELECT recruitment_unit, recruitment_channel, location, time FROM applications WHERE user_id = %s', 
                (session.get('user_id'),)
            )
            applications = user_cursor.fetchall()
            
            # 将投递记录转换为元组集合，方便判断
            application_set = set(applications)
            
        except Exception as e:
            print(f'获取收藏和投递信息出错：{e}')
            favorite_set = set()
            application_set = set()
    
    # 计算总页数
    total_pages = (total + page_size - 1) // page_size
    
    return render_template('search.html', keyword=keyword, results=search_results, user_resumes=user_resumes, favorite_set=favorite_set, application_set=application_set, page=page, page_size=page_size, total=total, total_pages=total_pages)


# 高级搜索功能
@app.route('/advanced_search', methods=['GET', 'POST'])
def advanced_search():
    # 处理高级搜索表单提交
    if request.method == 'POST':
        keyword = request.form.get('keyword', '')
        channel = request.form.get('channel', '')
        location = request.form.get('location', '')
        start_date = request.form.get('start_date', '')
        end_date = request.form.get('end_date', '')
        
        # 构建查询参数
        query_params = {
            'keyword': keyword,
            'channel': channel,
            'location': location,
            'start_date': start_date,
            'end_date': end_date
        }
        
        # 重定向到高级搜索结果页面
        return redirect(url_for('advanced_search_results', **query_params))
    
    # 获取所有招聘渠道
    channels = get_all_channels()
    
    return render_template('advanced_search.html', channels=channels)


# 高级搜索结果页面
@app.route('/advanced_search_results', methods=['GET'])
def advanced_search_results():
    keyword = request.args.get('keyword', '')
    channel = request.args.get('channel', '')
    location = request.args.get('location', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    page_size = 20  # 固定每页显示20条数据
    
    # 获取高级搜索结果
    search_results, total = get_advanced_search_results(keyword, channel, location, start_date, end_date, page, page_size)
    
    # 获取用户简历列表和收藏状态
    user_resumes = []
    favorite_set = set()
    
    if session.get('user_id'):
        # 获取用户简历列表
        from tools.resumeData import get_user_resumes
        user_resumes = get_user_resumes(session.get('user_id'))
        
        # 获取用户收藏的招聘信息和投递记录
        try:
            user_conn, user_cursor = get_user_conn()
            
            # 查询用户收藏的所有记录
            user_cursor.execute(
                'SELECT recruitment_unit, recruitment_channel, location, time FROM favorites WHERE user_id = %s', 
                (session.get('user_id'),)
            )
            favorites = user_cursor.fetchall()
            
            # 将收藏记录转换为元组集合，方便判断
            favorite_set = set(favorites)
            
            # 查询用户投递的所有记录
            user_cursor.execute(
                'SELECT recruitment_unit, recruitment_channel, location, time FROM applications WHERE user_id = %s', 
                (session.get('user_id'),)
            )
            applications = user_cursor.fetchall()
            
            # 将投递记录转换为元组集合，方便判断
            application_set = set(applications)
            
        except Exception as e:
            print(f'获取收藏和投递信息出错：{e}')
            application_set = set()
    
    # 计算总页数
    total_pages = (total + page_size - 1) // page_size
    
    return render_template('advanced_search_results.html', 
                          keyword=keyword, 
                          channel=channel, 
                          location=location, 
                          start_date=start_date, 
                          end_date=end_date, 
                          results=search_results,
                          user_resumes=user_resumes,
                          favorite_set=favorite_set,
                          application_set=application_set,
                          page=page,
                          page_size=page_size,
                          total=total,
                          total_pages=total_pages)


# 我的收藏页面
@app.route('/favorites')
def favorites():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    user_id = session.get('user_id')
    print(f'Current user id: {user_id}')
    
    # 获取用户简历列表
    from tools.resumeData import get_user_resumes
    user_resumes = get_user_resumes(user_id)
    print(f'User resumes: {user_resumes}')
    
    # 从用户数据库获取收藏的招聘信息和投递记录
    try:
        # 直接使用pymysql连接，避免连接池可能的问题
        user_conn = pymysql.connect(
            host='127.0.0.1', 
            user='root', 
            password='20041112', 
            database='campus_recruitment_system', 
            port=3306
        )
        user_cursor = user_conn.cursor()
        
        print(f'使用直接连接获取收藏记录，用户ID：{user_id}')
        
        # 获取用户收藏的招聘信息
        user_cursor.execute('SELECT recruitment_unit, recruitment_channel, location, time FROM favorites WHERE user_id = %s', (user_id,))
        favorite_recruitments = user_cursor.fetchall()
        
        print(f'收藏记录查询成功，共{len(favorite_recruitments)}条记录')
        
        # 获取用户投递的所有记录
        user_cursor.execute(
            'SELECT recruitment_unit, recruitment_channel, location, time FROM applications WHERE user_id = %s', 
            (user_id,)
        )
        applications = user_cursor.fetchall()
        
        print(f'投递记录查询成功，共{len(applications)}条记录')
        
        # 将投递记录转换为元组集合，方便判断
        application_set = set(applications)
        
        print(f'Favorite recruitments: {favorite_recruitments}')
        
        # 关闭连接
        user_cursor.close()
        user_conn.close()
        
        return render_template('favorites.html', favorite_recruitments=favorite_recruitments, user_resumes=user_resumes, application_set=application_set)
    except Exception as e:
        print(f'获取收藏列表出错：{e}')
        import traceback
        traceback.print_exc()
        # 显示更详细的错误信息
        flash(f'获取收藏列表失败：{str(e)}', 'danger')
        return redirect(url_for('home'))

# 添加/取消收藏
@app.route('/add_favorite', methods=['POST'])
def add_favorite():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': '请先登录！'})
    
    # 从表单获取招聘信息字段
    recruitment_unit = request.form.get('recruitment_unit')
    recruitment_channel = request.form.get('recruitment_channel')
    location = request.form.get('location')
    time = request.form.get('time')
    
    if not (recruitment_unit and recruitment_channel and location and time):
        return jsonify({'success': False, 'message': '参数错误！'})
    
    user_id = session.get('user_id')
    print(f'User {user_id} trying to favorite: {recruitment_unit}')
    
    try:
        user_conn, user_cursor = get_user_conn()
        
        # 检查是否已经收藏
        user_cursor.execute('SELECT id FROM favorites WHERE user_id = %s AND recruitment_unit = %s AND recruitment_channel = %s AND location = %s AND time = %s', 
                      (user_id, recruitment_unit, recruitment_channel, location, time))
        
        if user_cursor.fetchone():
            # 已经收藏，取消收藏
            user_cursor.execute('DELETE FROM favorites WHERE user_id = %s AND recruitment_unit = %s AND recruitment_channel = %s AND location = %s AND time = %s', 
                          (user_id, recruitment_unit, recruitment_channel, location, time))
            return jsonify({'success': True, 'action': 'unfavorite', 'message': '已取消收藏！'})
        else:
            # 未收藏，添加收藏
            user_cursor.execute('INSERT INTO favorites (user_id, recruitment_unit, recruitment_channel, location, time) VALUES (%s, %s, %s, %s, %s)', 
                          (user_id, recruitment_unit, recruitment_channel, location, time))
            return jsonify({'success': True, 'action': 'favorite', 'message': '收藏成功！'})
    except Exception as e:
        print(f'收藏操作出错：{e}')
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': '收藏操作失败！'})

# 取消收藏功能已整合到add_favorite函数中

# 投递简历
@app.route('/submit_application', methods=['POST'])
def submit_application():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': '请先登录！'})
    
    # 从表单获取信息
    resume_id = request.form.get('resume_id')
    recruitment_unit = request.form.get('recruitment_unit')
    recruitment_channel = request.form.get('recruitment_channel')
    location = request.form.get('location')
    time = request.form.get('time')
    
    if not (resume_id and recruitment_unit and recruitment_channel and location and time):
        return jsonify({'success': False, 'message': '参数错误！'})
    
    user_id = session.get('user_id')
    print(f'User {user_id} submitting application to {recruitment_unit} with resume {resume_id}')
    
    try:
        user_conn = pymysql.connect(
            host='127.0.0.1', 
            user='root', 
            password='20041112',
            database='campus_recruitment_system', 
            port=3306,
            autocommit=True
        )
        user_cursor = user_conn.cursor()
        
        # 检查是否已经投递过
        user_cursor.execute(
            'SELECT id FROM applications WHERE user_id = %s AND resume_id = %s AND recruitment_unit = %s AND recruitment_channel = %s AND location = %s AND time = %s',
            (user_id, resume_id, recruitment_unit, recruitment_channel, location, time)
        )
        
        if user_cursor.fetchone():
            return jsonify({'success': False, 'message': '您已经投递过该职位！'})
        else:
            # 添加投递记录
            user_cursor.execute(
                'INSERT INTO applications (user_id, resume_id, recruitment_unit, recruitment_channel, location, time) VALUES (%s, %s, %s, %s, %s, %s)',
                (user_id, resume_id, recruitment_unit, recruitment_channel, location, time)
            )
            return jsonify({'success': True, 'message': '投递成功！'})
    except Exception as e:
        print(f'投递简历出错：{e}')
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': '投递失败！'})
    finally:
        try:
            if user_cursor:
                user_cursor.close()
            if user_conn:
                user_conn.close()
        except Exception as e:
            print(f'关闭连接出错：{e}')

# 简历管理模块 - 支持/resumes和/resume/manage两个路径
@app.route('/resumes')
@app.route('/resumes/manage')
def resume_manage():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取用户的简历列表
    from tools.resumeData import get_user_resumes
    user_resumes = get_user_resumes(session.get('user_id'))
    
    return render_template('resumes.html', resumes=user_resumes)


# 创建新简历
@app.route('/resumes/create', methods=['GET', 'POST'])
def create_resume_route():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # 获取基本信息
        resume_name = request.form.get('resume_name')
        is_default = request.form.get('is_default') == 'on'  # 处理复选框的值
        
        # 创建简历
        resume_id, message = create_resume(session.get('user_id'), resume_name, is_default)
        
        # TODO: 添加其他简历详细信息的存储逻辑
        
        if resume_id:
            flash('简历创建成功！', 'success')
            return redirect(url_for('resume_detail', resume_id=resume_id))
        else:
            flash('简历创建失败！', 'danger')
    
    return render_template('resume_create.html')


# 简历详情页面
@app.route('/resumes/<int:resume_id>')
def resume_detail(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取简历基本信息和详细内容
    resume_details = get_resume_details(resume_id)
    if not resume_details:
        flash('简历不存在！', 'danger')
        return redirect(url_for('resume_manage'))
    
    # 从resume_details中提取所需信息
    resume = {
        'id': resume_details['resume_id'],
        'resume_name': resume_details['resume_name'],
        'is_default': resume_details['is_default'],
        'created_at': resume_details['created_at'],
        'updated_at': resume_details['updated_at'],
        'username': resume_details['username']
    }
    
    education = resume_details['education']
    internships = resume_details['internships']
    projects = []  # 目前resumeData.py中没有提供项目经验信息
    certificates = []  # 目前resumeData.py中没有提供技能证书信息
    awards = []  # 目前resumeData.py中没有提供获奖情况信息
    languages = []  # 目前resumeData.py中没有提供语言能力信息
    
    return render_template('resume_detail.html', 
                          resume=resume, 
                          education=education, 
                          internships=internships, 
                          projects=projects, 
                          certificates=certificates, 
                          awards=awards, 
                          languages=languages)


# 编辑简历
@app.route('/resumes/<int:resume_id>/edit', methods=['GET', 'POST'])
def edit_resume(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取简历基本信息和详细内容
    resume_details = get_resume_details(resume_id)
    if not resume_details:
        flash('简历不存在！', 'danger')
        return redirect(url_for('resume_manage'))
    
    # 构建完整的简历对象，包含所有需要编辑的字段
    resume = {
        'id': resume_details['resume_id'],
        'resume_name': resume_details['resume_name'],
        'is_default': resume_details['is_default'],
        'education': resume_details['education'],
        'internships': resume_details['internships'],
        'skills': resume_details['skills']
    }
    if not resume:
        flash('简历不存在！', 'danger')
        return redirect(url_for('resume_manage'))
    
    if request.method == 'POST':
        # 获取基本信息
        resume_name = request.form.get('resume_name')
        is_default = request.form.get('is_default') == 'on'
        
        # 更新简历基本信息
        success, message = update_resume(resume_id, resume_name, is_default, session.get('user_id'))
        
        if success:
            # 更新教育背景
            for key, value in request.form.items():
                if key.startswith('edu_'):
                    parts = key.split('_')
                    if len(parts) == 3 and parts[2] != 'new':  # 跳过新添加的记录
                        try:
                            edu_id = int(parts[2])
                            field = f"{parts[0]}_{parts[1]}"
                            
                            # 收集教育背景字段
                            if field == 'edu_school':
                                school = value
                            elif field == 'edu_major':
                                major = value
                            elif field == 'edu_degree':
                                degree = value
                            elif field == 'edu_start_date':
                                start_date = value
                            elif field == 'edu_end_date':
                                end_date = value
                                
                                # 当收集到完整的教育背景信息时更新
                            if all(k in locals() for k in ['school', 'major', 'degree', 'start_date']):
                                # 处理日期格式
                                if start_date and len(start_date) == 7:
                                    start_date += '-01'
                                if end_date and len(end_date) == 7:
                                    end_date += '-01'
                                
                                update_education(edu_id, school, major, degree, start_date, end_date)
                                
                                # 重置变量
                                for var in ['school', 'major', 'degree', 'start_date', 'end_date']:
                                    if var in locals():
                                        del locals()[var]
                        except ValueError:
                            continue
            
            # 更新实习经历
            for key, value in request.form.items():
                if key.startswith('inter_'):
                    parts = key.split('_')
                    if len(parts) >= 3 and parts[2] != 'new':  # 跳过新添加的记录
                        try:
                            inter_id = int(parts[2])
                            field = '_'.join(parts[0:2])
                            
                            # 收集实习经历字段
                            if field == 'inter_company':
                                company = value
                            elif field == 'inter_position':
                                position = value
                            elif field == 'inter_start_date':
                                start_date = value
                            elif field == 'inter_end_date':
                                end_date = value
                            elif field == 'inter_description':
                                description = value
                                
                                # 当收集到完整的实习经历信息时更新
                                if all(k in locals() for k in ['company', 'position', 'start_date']):
                                    # 处理日期格式
                                    if start_date and len(start_date) == 7:
                                        start_date += '-01'
                                    if end_date and len(end_date) == 7:
                                        end_date += '-01'
                                    
                                    update_internship(inter_id, company, position, start_date, end_date, description)
                                    
                                    # 重置变量
                                    for var in ['company', 'position', 'start_date', 'end_date', 'description']:
                                        if var in locals():
                                            del locals()[var]
                        except ValueError:
                            continue
            
            # 更新技能标签
            for key, value in request.form.items():
                if key.startswith('skill_name_'):
                    parts = key.split('_')
                    if len(parts) == 3 and parts[2] != 'new':  # 跳过新添加的记录
                        try:
                            skill_id = int(parts[2])
                            skill_name = value
                            proficiency = request.form.get(f'skill_proficiency_{skill_id}')
                            
                            if skill_name and proficiency:
                                update_skill(skill_id, skill_name, proficiency)
                        except ValueError:
                            continue
            
            # 处理新添加的教育背景
            if all(k in request.form for k in ['edu_school_new', 'edu_major_new', 'edu_degree_new', 'edu_start_date_new']):
                new_school = request.form.get('edu_school_new')
                new_major = request.form.get('edu_major_new')
                new_degree = request.form.get('edu_degree_new')
                new_start_date = request.form.get('edu_start_date_new')
                new_end_date = request.form.get('edu_end_date_new')
                
                # 处理日期格式
                if new_start_date and len(new_start_date) == 7:
                    new_start_date += '-01'
                if new_end_date and len(new_end_date) == 7:
                    new_end_date += '-01'
                
                if new_school and new_major and new_degree and new_start_date:
                    # 检查是否已经存在这条记录（避免重复添加）
                    existing_edu = False
                    for key in request.form:
                        if key.startswith('edu_school_') and key != 'edu_school_new':
                            edu_id = key.split('_')[2]
                            if request.form.get(f'edu_school_{edu_id}') == new_school and \
                               request.form.get(f'edu_major_{edu_id}') == new_major:
                                existing_edu = True
                                break
                    
                    if not existing_edu:
                        # 调用resumeData中的函数，确保使用正确的参数
                        add_education(resume_id, new_school, new_major, new_degree, new_start_date, new_end_date)
            
            # 处理新添加的实习经历
            if all(k in request.form for k in ['inter_company_new', 'inter_position_new', 'inter_start_date_new']):
                new_company = request.form.get('inter_company_new')
                new_position = request.form.get('inter_position_new')
                new_start_date = request.form.get('inter_start_date_new')
                new_end_date = request.form.get('inter_end_date_new')
                new_description = request.form.get('inter_description_new')
                
                # 处理日期格式
                if new_start_date and len(new_start_date) == 7:
                    new_start_date += '-01'
                if new_end_date and len(new_end_date) == 7:
                    new_end_date += '-01'
                
                if new_company and new_position and new_start_date:
                    # 检查是否已经存在这条记录（避免重复添加）
                    existing_inter = False
                    for key in request.form:
                        if key.startswith('inter_company_') and key != 'inter_company_new':
                            inter_id = key.split('_')[2]
                            if request.form.get(f'inter_company_{inter_id}') == new_company and \
                               request.form.get(f'inter_position_{inter_id}') == new_position:
                                existing_inter = True
                                break
                    
                    if not existing_inter:
                        # 调用resumeData中的函数，确保使用正确的参数
                        add_internship(resume_id, new_company, new_position, new_start_date, new_end_date, new_description)
            
            # 处理新添加的技能标签
            if 'skill_name_new' in request.form and request.form.get('skill_name_new'):
                new_skill_name = request.form.get('skill_name_new')
                new_proficiency = request.form.get('skill_proficiency_new', 'intermediate')
                
                if new_skill_name:
                    # 检查是否已经存在这条记录（避免重复添加）
                    existing_skill = False
                    for key in request.form:
                        if key.startswith('skill_name_') and key != 'skill_name_new':
                            skill_id = key.split('_')[2]
                            if request.form.get(f'skill_name_{skill_id}') == new_skill_name:
                                existing_skill = True
                                break
                    
                    if not existing_skill:
                        # 调用resumeData中的函数，确保使用正确的参数
                        add_skill(resume_id, new_skill_name, new_proficiency)
            
            flash('简历更新成功！', 'success')
            return redirect(url_for('resume_detail', resume_id=resume_id))
        else:
            flash('简历更新失败！', 'danger')
    
    return render_template('resume_edit.html', resume=resume)


# 删除简历
@app.route('/resumes/<int:resume_id>/delete', methods=['POST'])
def delete_resume_route(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    success, message = delete_resume(resume_id, session.get('user_id'))
    if success:
        flash('简历删除成功！', 'success')
    else:
        flash('简历删除失败！', 'danger')
    
    return redirect(url_for('resume_manage'))


# 添加教育背景
@app.route('/resumes/<int:resume_id>/education/add', methods=['POST'])
def add_education_route(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取教育背景信息
    school = request.form.get('school')
    major = request.form.get('major')
    degree = request.form.get('degree')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 添加教育背景
    education_id, message = add_education(resume_id, school, major, degree, start_date, end_date)
    
    if education_id:
        flash('教育背景添加成功！', 'success')
    else:
        flash('教育背景添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新教育背景
@app.route('/resumes/education/<int:education_id>/update', methods=['POST'])
def update_education(education_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取教育背景信息
    school = request.form.get('school')
    major = request.form.get('major')
    degree = request.form.get('degree')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 更新教育背景
    success = update_resume_education(education_id, school, major, degree, start_date, end_date, description)
    
    if success:
        flash('教育背景更新成功！', 'success')
    else:
        flash('教育背景更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除教育背景
@app.route('/resumes/education/<int:education_id>/delete', methods=['POST'])
def delete_education(education_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除教育背景
    success = delete_resume_education(education_id)
    
    if success:
        flash('教育背景删除成功！', 'success')
    else:
        flash('教育背景删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加实习经历
@app.route('/resumes/<int:resume_id>/internship/add', methods=['POST'])
def add_internship_route(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取实习经历信息
    company = request.form.get('company')
    position = request.form.get('position')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 添加实习经历
    success = add_resume_internship(resume_id, company, position, start_date, end_date, description)
    
    if success:
        flash('实习经历添加成功！', 'success')
    else:
        flash('实习经历添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新实习经历
@app.route('/resumes/internship/<int:internship_id>/update', methods=['POST'])
def update_internship(internship_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取实习经历信息
    company = request.form.get('company')
    position = request.form.get('position')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 更新实习经历
    success = update_resume_internship(internship_id, company, position, start_date, end_date, description)
    
    if success:
        flash('实习经历更新成功！', 'success')
    else:
        flash('实习经历更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除实习经历
@app.route('/resumes/internship/<int:internship_id>/delete', methods=['POST'])
def delete_internship(internship_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除实习经历
    success = delete_resume_internship(internship_id)
    
    if success:
        flash('实习经历删除成功！', 'success')
    else:
        flash('实习经历删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加项目经验
@app.route('/resumes/<int:resume_id>/project/add', methods=['POST'])
def add_project(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取项目经验信息
    project_name = request.form.get('project_name')
    role = request.form.get('role')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 添加项目经验
    success = add_resume_project(resume_id, project_name, role, start_date, end_date, description)
    
    if success:
        flash('项目经验添加成功！', 'success')
    else:
        flash('项目经验添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新项目经验
@app.route('/resumes/project/<int:project_id>/update', methods=['POST'])
def update_project(project_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取项目经验信息
    project_name = request.form.get('project_name')
    role = request.form.get('role')
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if start_date and len(start_date) == 7:  # 如果是YYYY-MM格式
        start_date += '-01'  # 补充为YYYY-MM-01
    if end_date and len(end_date) == 7:  # 如果是YYYY-MM格式
        end_date += '-01'  # 补充为YYYY-MM-01
    
    # 更新项目经验
    success = update_resume_project(project_id, project_name, role, start_date, end_date, description)
    
    if success:
        flash('项目经验更新成功！', 'success')
    else:
        flash('项目经验更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除项目经验
@app.route('/resumes/project/<int:project_id>/delete', methods=['POST'])
def delete_project(project_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除项目经验
    success = delete_resume_project(project_id)
    
    if success:
        flash('项目经验删除成功！', 'success')
    else:
        flash('项目经验删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加技能证书
@app.route('/resumes/<int:resume_id>/certificate/add', methods=['POST'])
def add_certificate(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取技能证书信息
    certificate_name = request.form.get('certificate_name')
    issuing_authority = request.form.get('issuing_authority')
    issue_date = request.form.get('issue_date')
    description = request.form.get('description')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if issue_date and len(issue_date) == 7:  # 如果是YYYY-MM格式
        issue_date += '-01'  # 补充为YYYY-MM-01
    
    # 添加技能证书
    success = add_resume_certificate(resume_id, certificate_name, issuing_authority, issue_date, description)
    
    if success:
        flash('技能证书添加成功！', 'success')
    else:
        flash('技能证书添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新技能证书
@app.route('/resumes/certificate/<int:certificate_id>/update', methods=['POST'])
def update_certificate(certificate_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取技能证书信息
    certificate_name = request.form.get('certificate_name')
    issuing_authority = request.form.get('issuing_authority')
    issue_date = request.form.get('issue_date')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if issue_date and len(issue_date) == 7:  # 如果是YYYY-MM格式
        issue_date += '-01'  # 补充为YYYY-MM-01
    
    # 更新技能证书
    success = update_resume_certificate(certificate_id, certificate_name, issuing_authority, issue_date, description)
    
    if success:
        flash('技能证书更新成功！', 'success')
    else:
        flash('技能证书更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除技能证书
@app.route('/resumes/certificate/<int:certificate_id>/delete', methods=['POST'])
def delete_certificate(certificate_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除技能证书
    success = delete_resume_certificate(certificate_id)
    
    if success:
        flash('技能证书删除成功！', 'success')
    else:
        flash('技能证书删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加获奖情况
@app.route('/resumes/<int:resume_id>/award/add', methods=['POST'])
def add_award(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取获奖情况信息
    award_name = request.form.get('award_name')
    issuing_authority = request.form.get('issuing_authority')
    award_date = request.form.get('award_date')
    description = request.form.get('description')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if award_date and len(award_date) == 7:  # 如果是YYYY-MM格式
        award_date += '-01'  # 补充为YYYY-MM-01
    
    # 添加获奖情况
    success = add_resume_award(resume_id, award_name, issuing_authority, award_date, description)
    
    if success:
        flash('获奖情况添加成功！', 'success')
    else:
        flash('获奖情况添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新获奖情况
@app.route('/resumes/award/<int:award_id>/update', methods=['POST'])
def update_award(award_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取获奖情况信息
    award_name = request.form.get('award_name')
    issuing_authority = request.form.get('issuing_authority')
    award_date = request.form.get('award_date')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 处理日期格式，确保是YYYY-MM-DD格式
    if award_date and len(award_date) == 7:  # 如果是YYYY-MM格式
        award_date += '-01'  # 补充为YYYY-MM-01
    
    # 更新获奖情况
    success = update_resume_award(award_id, award_name, issuing_authority, award_date, description)
    
    if success:
        flash('获奖情况更新成功！', 'success')
    else:
        flash('获奖情况更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除获奖情况
@app.route('/resumes/award/<int:award_id>/delete', methods=['POST'])
def delete_award(award_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除获奖情况
    success = delete_resume_award(award_id)
    
    if success:
        flash('获奖情况删除成功！', 'success')
    else:
        flash('获奖情况删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加技能
@app.route('/resumes/<int:resume_id>/skill/add', methods=['POST'])
def add_skill_route(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取技能信息
    skill_name = request.form.get('skill_name')
    proficiency = request.form.get('proficiency')
    
    # 添加技能
    skill_id, message = add_skill(resume_id, skill_name, proficiency)
    
    if skill_id:
        flash('技能添加成功！', 'success')
    else:
        flash('技能添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 添加语言能力
@app.route('/resumes/<int:resume_id>/language/add', methods=['POST'])
def add_language(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取语言能力信息
    language_name = request.form.get('language_name')
    proficiency = request.form.get('proficiency')
    description = request.form.get('description')
    
    # 添加语言能力
    success = add_resume_language(resume_id, language_name, proficiency, description)
    
    if success:
        flash('语言能力添加成功！', 'success')
    else:
        flash('语言能力添加失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 更新语言能力
@app.route('/resumes/language/<int:language_id>/update', methods=['POST'])
def update_language(language_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取语言能力信息
    language_name = request.form.get('language_name')
    proficiency = request.form.get('proficiency')
    description = request.form.get('description')
    resume_id = request.form.get('resume_id')
    
    # 更新语言能力
    success = update_resume_language(language_id, language_name, proficiency, description)
    
    if success:
        flash('语言能力更新成功！', 'success')
    else:
        flash('语言能力更新失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 删除语言能力
@app.route('/resumes/language/<int:language_id>/delete', methods=['POST'])
def delete_language(language_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    resume_id = request.form.get('resume_id')
    
    # 删除语言能力
    success = delete_resume_language(language_id)
    
    if success:
        flash('语言能力删除成功！', 'success')
    else:
        flash('语言能力删除失败！', 'danger')
    
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 投递简历
@app.route('/apply', methods=['POST'])
def apply():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取投递信息
    recruitment_id = request.form.get('recruitment_id')
    resume_id = request.form.get('resume_id')
    position = request.form.get('position')
    
    if not recruitment_id or not resume_id:
        flash('参数错误！', 'danger')
        return redirect(url_for('home'))
    
    # 获取招聘信息
    conn, cursor = get_user_conn()
    try:
        cursor.execute('SELECT * FROM cleaned_campus_recruitment_20260111_141403 WHERE id = %s', (recruitment_id,))
        recruitment = cursor.fetchone()
        
        if not recruitment:
            flash('招聘信息不存在！', 'danger')
            return redirect(url_for('home'))
        
        # 检查是否已经投递过
        cursor.execute('SELECT id FROM applications WHERE user_id = %s AND recruitment_id = %s AND resume_id = %s', 
                      (session.get('user_id'), recruitment_id, resume_id))
        if cursor.fetchone():
            flash('您已经投递过这份简历！', 'info')
        else:
            # 执行投递
            cursor.execute(
                'INSERT INTO applications (user_id, recruitment_id, resume_id, position, application_date, status) VALUES (%s, %s, %s, %s, NOW(), %s)',
                (session.get('user_id'), recruitment_id, resume_id, position, 'pending')
            )
            conn.commit()
            flash('简历投递成功！', 'success')
    except Exception as e:
        print(f'投递简历出错：{e}')
        flash('简历投递失败！', 'danger')
    finally:
        cursor.close()
        conn.close()
    
    # 返回原页面
    referrer = request.headers.get('Referer', url_for('home'))
    return redirect(referrer)


# 我的投递页面
@app.route('/applications')
def applications():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    user_id = session.get('user_id')
    print(f'User {user_id} trying to get applications')
    
    try:
        user_conn = pymysql.connect(
            host='127.0.0.1', 
            user='root', 
            password='20041112',
        database='campus_recruitment_system', 
            port=3306
        )
        user_cursor = user_conn.cursor()
        
        # 查询用户的投递记录，与当前表结构匹配
        user_cursor.execute(
            '''
            SELECT a.id, a.resume_id, a.recruitment_unit, a.recruitment_channel, a.application_status, a.created_at, 
                   r.resume_name
            FROM applications a
            JOIN resumes r ON a.resume_id = r.id
            WHERE a.user_id = %s
            ORDER BY a.created_at DESC
            ''', 
            (user_id,)
        )
        applications = user_cursor.fetchall()
        
        print(f'Found {len(applications)} applications for user {user_id}')
        for app in applications:
            print(f'Application: {app}')
    except Exception as e:
        print(f'获取投递记录出错：{e}')
        import traceback
        traceback.print_exc()
        flash('获取投递记录失败！', 'danger')
        applications = []
    finally:
        try:
            if user_cursor:
                user_cursor.close()
            if user_conn:
                user_conn.close()
        except Exception as e:
            print(f'关闭连接出错：{e}')
    
    return render_template('applications.html', applications=applications)


# 招聘渠道详情页面
@app.route('/channel/<channel>')
@app.route('/channel/<channel>/page/<int:page>')
def channel_details(channel, page=1):
    import urllib.parse
    import logging
    logging.basicConfig(level=logging.DEBUG)
    
    decoded_channel = urllib.parse.unquote(channel)
    
    # 检查是否有表单提交的页码
    import flask
    if 'page' in flask.request.args:
        try:
            page = int(flask.request.args.get('page'))
        except ValueError:
            page = 1
    
    logging.debug(f"Decoded channel: {decoded_channel}, Page: {page}")
    
    # 每页显示20个数据
    page_size = 20
    
    # 获取渠道对应的招聘信息
    recruitment_data, total_count = get_recruitment_by_channel(decoded_channel, page, page_size)
    logging.debug(f"Recruitment data count: {len(recruitment_data)}, Total: {total_count}")
    
    # 为每个招聘信息获取对应的职位信息
    data = []
    for item in recruitment_data:
        company_name = item[0]
        # 获取公司的职位信息
        from tools.positionData import get_positions_by_company_name
        positions = get_positions_by_company_name(company_name)
        logging.debug(f"Company: {company_name}, Positions: {len(positions)}")
        
        data.append({
            'recruitment': item,
            'positions': positions
        })
    
    # 计算总页数
    total_pages = (total_count + page_size - 1) // page_size
    
    # 确保页码在有效范围内
    if page < 1:
        page = 1
    elif page > total_pages:
        page = total_pages
    
    return render_template('channel_details.html', channel=decoded_channel, data=data, 
                          page=page, page_size=page_size, total_pages=total_pages, total_count=total_count)


# 个人中心
@app.route('/profile')
def profile():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取用户信息
    user_info = get_user_info(session.get('user_id'))
    
    return render_template('profile.html', user_info=user_info)


# 更新个人信息
@app.route('/profile/update', methods=['POST'])
def update_profile():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取更新信息
    username = request.form.get('username')
    email = request.form.get('email')
    phone = request.form.get('phone')
    
    # 更新用户信息
    success = update_user_info(session.get('user_id'), username, email, phone)
    
    if success:
        session['username'] = username  # 更新会话中的用户名
        flash('个人信息更新成功！', 'success')
    else:
        flash('个人信息更新失败！', 'danger')
    
    return redirect(url_for('profile'))


# 更换头像
@app.route('/profile/avatar', methods=['POST'])
def update_avatar():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 这里可以添加头像上传逻辑
    flash('头像更新功能暂未实现！', 'info')
    return redirect(url_for('profile'))


# 修改密码
@app.route('/profile/change_password', methods=['POST'])
def change_password():
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 获取密码信息
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    # 验证新密码
    if new_password != confirm_password:
        flash('两次输入的新密码不一致！', 'danger')
        return redirect(url_for('profile'))
    
    # 修改密码
    success, message = update_user_password(session.get('user_id'), old_password, new_password)
    
    if success:
        flash('密码修改成功！', 'success')
    else:
        flash(message, 'danger')
    
    return redirect(url_for('profile'))


# 查看简历PDF
@app.route('/resumes/<int:resume_id>/pdf')
def view_resume_pdf(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 这里可以添加生成PDF的逻辑
    flash('PDF预览功能暂未实现！', 'info')
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 下载简历PDF
@app.route('/resumes/<int:resume_id>/download')
def download_resume_pdf(resume_id):
    if not session.get('user_id'):
        flash('请先登录！', 'danger')
        return redirect(url_for('login'))
    
    # 这里可以添加生成并下载PDF的逻辑
    flash('PDF下载功能暂未实现！', 'info')
    return redirect(url_for('resume_detail', resume_id=resume_id))


# 招聘分析大屏
@app.route('/recruitment_analysis')
def recruitment_analysis():
    # 获取招聘数据分析所需的所有数据
    from tools.recruitmentData import (
        getTotalRecruitment, getTopChannels, getOtherChannels,
        getRecruitmentByYear, getRecruitmentByLocation,
        getTopCompanies, getRecruitmentByMonth
    )
    
    data = {
        'total_recruitment': getTotalRecruitment(),
        'top_channels': getTopChannels(),
        'other_channels': getOtherChannels(),
        'recruitment_by_year': getRecruitmentByYear(),
        'recruitment_by_location': getRecruitmentByLocation(),
        'top_companies': getTopCompanies(),
        'recruitment_by_month': getRecruitmentByMonth()
    }
    
    return render_template('recruitment_analysis.html', data=data)

# 招聘渠道分析
@app.route('/recruitment_channel')
def recruitment_channel():
    from tools.recruitmentData import get_all_channels, get_recruitment_count_by_channel
    
    channels = get_all_channels()
    counts = [get_recruitment_count_by_channel(channel) for channel in channels]
    
    return render_template('recruitment_channel.html', channels=channels, counts=counts)

# 招聘单位分析
@app.route('/recruitment_company')
def recruitment_company():
    from tools.recruitmentData import getTopCompanies
    
    top_companies = getTopCompanies()
    
    return render_template('recruitment_company.html', top_companies=top_companies)

# 招聘地点分析
@app.route('/recruitment_location')
def recruitment_location():
    from tools.recruitmentData import getRecruitmentByLocation
    
    recruitment_by_location = getRecruitmentByLocation()
    
    return render_template('recruitment_location.html', recruitment_by_location=recruitment_by_location)

# 招聘时间分析
@app.route('/recruitment_time')
def recruitment_time():
    from tools.recruitmentData import getRecruitmentByYear, getRecruitmentByMonth
    
    recruitment_by_year = getRecruitmentByYear()
    recruitment_by_month = getRecruitmentByMonth()
    
    return render_template('recruitment_time.html', 
                          recruitment_by_year=recruitment_by_year,
                          recruitment_by_month=recruitment_by_month)

# 404页面
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


# 500页面
@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True)
