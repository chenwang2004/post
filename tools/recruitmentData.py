import json
import pandas as pd
from tools.getDataBase import get_conn


def getAllRecruitmentData(page=1, page_size=20):
    """获取所有招聘数据，支持分页
    
    Args:
        page: 当前页码，默认为1
        page_size: 每页显示数量，默认为20
        
    Returns:
        tuple: (分页数据列表, 总记录数)
    """
    conn, cursor = get_conn()
    try:
        # 获取总记录数
        cursor.execute('select count(*) from cleaned_campus_recruitment_20260111_141403')
        total = cursor.fetchone()[0]
        
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 获取分页数据
        cursor.execute(
            'select * from cleaned_campus_recruitment_20260111_141403 limit %s offset %s',
            (page_size, offset)
        )
        allData = cursor.fetchall()
        return list(allData), total
    finally:
        cursor.close()
        conn.close()


# 创建全局DataFrame用于数据分析
data, _ = getAllRecruitmentData(page=1, page_size=1000000)  # 获取所有数据用于数据分析
df = pd.DataFrame(data, columns=[
    '招聘单位',
    '招聘渠道',
    '地点',
    '时间',
    '年份',
    '月份',
    '地点列表'
])


def getTotalRecruitment():
    """获取招聘总数"""
    return len(df)


def getTopCompanies():
    """获取招聘单位排名前10"""
    company_counts = df['招聘单位'].value_counts().head(10)
    return company_counts.to_dict()


def getRecruitmentByChannel():
    """按招聘渠道统计，只返回前10个主要渠道"""
    channel_counts = df['招聘渠道'].value_counts().head(10)
    return channel_counts.to_dict()


def getTopChannels():
    """获取招聘渠道排名前10"""
    channel_counts = df['招聘渠道'].value_counts().head(10)
    return channel_counts.to_dict()


def getOtherChannels():
    """获取比例最小的15个招聘渠道"""
    channel_counts = df['招聘渠道'].value_counts()
    # 按计数升序排序（最小的在前），只返回前15个
    smallest_channels = channel_counts.sort_values().head(15)
    return smallest_channels.to_dict()


def getRecruitmentByYear():
    """按年份统计招聘数量"""
    year_counts = df['年份'].value_counts().sort_index()
    return year_counts.to_dict()


def getRecruitmentByMonth():
    """按月份统计招聘数量"""
    month_counts = df['月份'].value_counts().sort_index()
    return month_counts.to_dict()


def getRecruitmentByLocation():
    """按地点统计招聘数量，只返回前10个主要城市"""
    # 处理地点列，统计每个地点的招聘数量，只返回前10个
    location_counts = df['地点'].str.split(' ').explode().value_counts().head(10)
    return location_counts.to_dict()


def getMonthlyTrend(year):
    """获取指定年份的月度招聘趋势"""
    year_data = df[df['年份'] == year]
    monthly_trend = year_data['月份'].value_counts().sort_index()
    return monthly_trend.to_dict()


def getChannelTrend(year):
    """获取指定年份的招聘渠道趋势"""
    year_data = df[df['年份'] == year]
    channel_trend = year_data['招聘渠道'].value_counts()
    return channel_trend.to_dict()


def getTopLocations(year):
    """获取指定年份招聘数量最多的前10个地点"""
    year_data = df[df['年份'] == year]
    location_counts = year_data['地点'].str.split(' ').explode().value_counts().head(10)
    return location_counts.to_dict()


def searchRecruitment(keyword, page=1, page_size=20):
    """按关键词搜索招聘信息，支持分页
    
    Args:
        keyword: 搜索关键词
        page: 当前页码，默认为1
        page_size: 每页显示数量，默认为20
        
    Returns:
        tuple: (分页数据列表, 总记录数)
    """
    conn, cursor = get_conn()
    try:
        # 获取总记录数
        count_sql = "select count(*) from cleaned_campus_recruitment_20260111_141403 where 招聘单位 like %s or 地点 like %s"
        cursor.execute(count_sql, (f'%{keyword}%', f'%{keyword}%'))
        total = cursor.fetchone()[0]
        
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 获取分页数据
        sql = "select * from cleaned_campus_recruitment_20260111_141403 where 招聘单位 like %s or 地点 like %s limit %s offset %s"
        cursor.execute(sql, (f'%{keyword}%', f'%{keyword}%', page_size, offset))
        results = cursor.fetchall()
        return list(results), total
    except Exception as e:
        print("搜索出错：", e)
        return [], 0


def getRecruitmentChannels():
    """获取所有招聘渠道"""
    channel_counts = df['招聘渠道'].value_counts()
    return channel_counts.index.tolist()


def addFavorite(recruitment_data):
    """添加收藏招聘信息"""
    conn, cursor = get_conn()
    try:
        # 检查是否已经收藏
        sql_check = "SELECT * FROM favorite_recruitment WHERE recruitment_unit = %s AND recruitment_channel = %s AND location = %s AND time = %s"
        cursor.execute(sql_check, (recruitment_data['招聘单位'], recruitment_data['招聘渠道'], recruitment_data['地点'], recruitment_data['时间']))
        existing = cursor.fetchone()
        
        if existing:
            return False  # 已经收藏过
        
        # 添加收藏
        sql = "INSERT INTO favorite_recruitment (recruitment_unit, recruitment_channel, location, time) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (recruitment_data['招聘单位'], recruitment_data['招聘渠道'], recruitment_data['地点'], recruitment_data['时间']))
        conn.commit()
        return True
    except Exception as e:
        print("添加收藏出错：", e)
        return False
    finally:
        cursor.close()
        conn.close()


def removeFavorite(favorite_id):
    """取消收藏招聘信息"""
    conn, cursor = get_conn()
    try:
        sql = "DELETE FROM favorite_recruitment WHERE id = %s"
        cursor.execute(sql, (favorite_id,))
        conn.commit()
        return True
    except Exception as e:
        print("取消收藏出错：", e)
        return False
    finally:
        cursor.close()
        conn.close()


def getFavorites():
    """获取所有收藏的招聘信息"""
    conn, cursor = get_conn()
    try:
        sql = "SELECT * FROM favorite_recruitment ORDER BY favorite_time DESC"
        cursor.execute(sql)
        favorites = cursor.fetchall()
        return favorites
    except Exception as e:
        print("获取收藏列表出错：", e)
        return []
    finally:
        cursor.close()
        conn.close()


def get_recruitment_by_channel(channel, page=1, page_size=20):
    """根据招聘渠道获取对应的招聘信息"""
    conn, cursor = get_conn()
    try:
        print(f"Querying channel: '{channel}', page: {page}, page_size: {page_size}")
        # 使用模糊匹配，这样可以匹配包含指定字符串的所有渠道
        # 先获取总记录数
        count_sql = "SELECT COUNT(*) FROM cleaned_campus_recruitment_20260111_141403 WHERE `招聘渠道` LIKE %s"
        cursor.execute(count_sql, (f"%{channel}%",))
        total_count = cursor.fetchone()[0]
        
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 查询当前页的数据
        data_sql = "SELECT * FROM cleaned_campus_recruitment_20260111_141403 WHERE `招聘渠道` LIKE %s LIMIT %s OFFSET %s"
        cursor.execute(data_sql, (f"%{channel}%", page_size, offset))
        results = cursor.fetchall()
        print(f"Found {len(results)} records for channel: '{channel}' on page {page}")
        
        return list(results), total_count
    except Exception as e:
        print("获取渠道招聘信息出错：", e)
        return [], 0


def get_all_channels():
    """获取所有招聘渠道"""
    channel_counts = df['招聘渠道'].value_counts()
    return list(channel_counts.index)


def get_recruitment_count_by_channel(channel):
    """获取指定渠道的招聘信息数量"""
    return df[df['招聘渠道'] == channel].shape[0]


def get_search_results(keyword, page=1, page_size=20):
    """根据关键词搜索招聘信息，支持分页
    
    Args:
        keyword: 搜索关键词
        page: 当前页码，默认为1
        page_size: 每页显示数量，默认为20
        
    Returns:
        tuple: (分页数据列表, 总记录数)
    """
    return searchRecruitment(keyword, page, page_size)


def get_advanced_search_results(keyword, channel, location, start_date, end_date, page=1, page_size=20):
    """高级搜索招聘信息，支持分页
    
    Args:
        keyword: 搜索关键词
        channel: 招聘渠道
        location: 招聘地点
        start_date: 开始日期
        end_date: 结束日期
        page: 当前页码，默认为1
        page_size: 每页显示数量，默认为20
        
    Returns:
        tuple: (分页数据列表, 总记录数)
    """
    conn, cursor = get_conn()
    try:
        # 构建查询条件
        count_sql = "SELECT count(*) FROM cleaned_campus_recruitment_20260111_141403 WHERE 1=1"
        data_sql = "SELECT * FROM cleaned_campus_recruitment_20260111_141403 WHERE 1=1"
        params = []
        
        if keyword:
            where_clause = " AND (`招聘单位` LIKE %s OR `地点` LIKE %s)"
            count_sql += where_clause
            data_sql += where_clause
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        
        if channel:
            where_clause = " AND `招聘渠道` LIKE %s"
            count_sql += where_clause
            data_sql += where_clause
            params.append(f"%{channel}%")
        
        if location:
            where_clause = " AND `地点` LIKE %s"
            count_sql += where_clause
            data_sql += where_clause
            params.append(f"%{location}%")
        
        # 注意：这里没有处理日期筛选，因为原数据中没有时间戳字段，只有年份和月份
        
        # 获取总记录数
        cursor.execute(count_sql, params)
        total = cursor.fetchone()[0]
        
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 获取分页数据
        data_sql += " LIMIT %s OFFSET %s"
        data_params = params + [page_size, offset]
        cursor.execute(data_sql, data_params)
        results = cursor.fetchall()
        return list(results), total
    except Exception as e:
        print("高级搜索出错：", e)
        return [], 0
