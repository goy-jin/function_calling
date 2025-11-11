# 内容：python训练
# 开发时间：2024/11/5 16:17
import math

def haversine(lon1, lat1, lon2, lat2):
    # 将经纬度转换为弧度
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])

    # Haversine 公式
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))

    # 地球平均半径，单位为米
    r = 6371000

    return c * r

# 田汉故居和外交部的经纬度
lon1, lat1 = 116.4092753, 39.9357305
lon2, lat2 = 116.4303185, 39.9217200

# 计算距离
distance = haversine(lon1, lat1, lon2, lat2)
print(f"The distance is: {distance} meters")