# 测试数据处理函数是否能够正确获取数据
from tools.recruitmentData import *

print("测试数据处理函数...")
print("招聘总数:", getTotalRecruitment())
print("\n前10名招聘单位:", getTopCompanies())
print("\n招聘渠道统计:", getRecruitmentByChannel())
print("\n前10名招聘渠道:", getTopChannels())
print("\n其他招聘渠道:", getOtherChannels())
print("\n按年份统计:", getRecruitmentByYear())
print("\n按月份统计:", getRecruitmentByMonth())
print("\n按地点统计:", getRecruitmentByLocation())
print("\n所有招聘渠道:", getRecruitmentChannels())
print("\n测试完成!")
