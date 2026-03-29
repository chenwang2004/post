import warnings
import matplotlib
from tools.getDataBase import get_conn
from wordcloud import WordCloud
import matplotlib.pyplot as plt

matplotlib.use("Agg")
warnings.filterwarnings('ignore')
import numpy as np
from PIL import Image


# 实现标题词云
def getTitleImg(field, output_name, mask_path=None):
    sql = f"SELECT {field} FROM movies"
    conn, cursor = get_conn()
    cursor.execute(sql)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    # 拼接所有字段文本
    text = " ".join([row[0] for row in data])
    # 加载 mask
    mask = None
    if mask_path:
        mask_image = Image.open(mask_path).convert('L')  # 灰度
        mask = np.array(mask_image)
    # 生成词云
    wc = WordCloud(
        font_path='static/fonts/simhei.ttf',  # 中文字体
        width=800,
        height=600,
        background_color='white',
        max_words=200,
        collocations=False,  # 防止重复词合并
        mask=mask
    )
    wc.generate(text)
    # 保存图片
    plt.figure(figsize=(10, 8))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_name)
    plt.close()  # 关闭图形，防止内存泄漏


# 实现演员名词云
def getCastsImg(field, output_name, mask_path=None):
    sql = f"SELECT {field} FROM movies"
    conn, cursor = get_conn()
    cursor.execute(sql)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    # 拼接所有字段文本
    text = " ".join([row[0] for row in data])
    # 加载 mask
    mask = None
    if mask_path:
        mask_image = Image.open(mask_path).convert('L')  # 灰度
        mask = np.array(mask_image)
    # 生成词云
    wc = WordCloud(
        font_path='static/fonts/simhei.ttf',
        width=800,
        height=600,
        background_color='white',
        max_words=200,
        collocations=False,
        mask=mask
    )
    wc.generate(text)
    # 保存图片
    plt.figure(figsize=(10, 8))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_name)
    plt.close()


# 实现演员名词云
def getCommentsImg(field, serchWord, output_name, mask_path=None):
    sql = f'select {field} from comments where movieName="{serchWord}"'
    conn, cursor = get_conn()
    cursor.execute(sql)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    # 拼接所有字段文本
    text = " ".join([row[0] for row in data])
    text = ','.join(text)  # 这个操作是将标题拆分为一个一个的字
    # 加载 mask
    mask = None
    if mask_path:
        mask_image = Image.open(mask_path).convert('L')  # 灰度
        mask = np.array(mask_image)
    # 生成词云
    wc = WordCloud(
        font_path='static/fonts/simhei.ttf',  # 中文字体
        width=1200,
        height=1200,
        background_color='white',
        max_words=450,
        collocations=False,
        mask=mask
    )
    wc.generate(text)
    # 保存图片
    plt.figure(figsize=(15, 15))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(output_name)
    plt.close()
