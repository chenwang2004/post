from wordcloud import WordCloud
import matplotlib.pyplot as plt

# 需要绘制的中文词语字符串（可以从文本文件读取，也可以使用结巴分词后结果）
text = "我爱学习 Python 数据分析 机器学习 深度学习 人工智能 可视化 编程"

# 指定中文字体路径（否则中文会显示成方块）
# Windows 推荐字体路径： （微软雅黑）
font_path = "C:/Windows/Fonts/msyh.ttc"

# 创建词云对象
wordcloud = WordCloud(
    font_path=font_path,      # 设置字体路径
    background_color='white', # 背景颜色
    width=800,                # 宽度
    height=400,               # 高度
    max_font_size=100,        # 最大字体大小
    colormap='rainbow'        # 配色风格
).generate(text)              # 生成词云

# 使用 matplotlib 显示词云图
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')  # 关闭坐标轴
plt.show()

# 保存到文件
wordcloud.to_file("wordcloud_output.png")
