import json
import os
import requests

# 和风天气key
appKey = os.environ['APP_KEY']
# 和风api的host请求地址
hostUrl = os.environ['HOST_URL']

city = os.environ['CITY']

# 构建请求体
headers = {"Content-Type": "application/x-www-form-urlencoded"}
params = {
    "key": appKey,
    "location": city
}

# 根据城市名查找地理位置
url = "/geo/v2/city/lookup"
url = hostUrl + url
resp_json = json.loads(requests.get(url, params, headers=headers).text)
city_id = resp_json["location"][0]["id"]
params["location"] = city_id

# 根据城市地理位置获取当前实时天气
url = "/v7/weather/now"
url = hostUrl + url
realtime_json = json.loads(requests.get(url, params, headers=headers).text)
# 实时天气状况
realtime = realtime_json["now"]
# 当前温度 拼接 当前天气
now_temperature = realtime["temp"] + "℃" + realtime["text"]

# 根据城市地理位置获取3天天气状况
url = "/v7/weather/3d"
url = hostUrl + url
day_forecast_json = json.loads(requests.get(url, params, headers=headers).text)

# -----------------------今天天气状况-----------------------------
# 天气状况
day_forecast_today = day_forecast_json["daily"][0]
# 日出时间
day_forecast_today_sunrise = day_forecast_today["sunrise"]
# 日落时间
day_forecast_today_sunset = day_forecast_today["sunset"]
# 天气
day_forecast_today_weather = day_forecast_today["textDay"]
# 最低温度
day_forecast_today_temperature_min = day_forecast_today["tempMin"]+"℃"
# 最高温度
day_forecast_today_temperature_max = day_forecast_today["tempMax"]+"℃"
# 夜间天气
day_forecast_today_night = day_forecast_today["textNight"]
# 白天风向
day_forecast_today_windDirDay = day_forecast_today["windDirDay"]
# 夜间风向
day_forecast_today_windDirNight = day_forecast_today["windDirNight"]
# 风力等级
day_forecast_today_windScaleDay = day_forecast_today["windScaleDay"]
# -----------------------今天天气状况-----------------------------


# -----------------------明天天气状况-----------------------------
# 天气状况
day_forecast_tomorrow = day_forecast_json["daily"][1]
# 天气
day_forecast_tomorrow_weather = day_forecast_tomorrow["textDay"]
# 日出时间
day_forecast_tomorrow_sunrise = day_forecast_tomorrow["sunrise"]
# 日落时间
day_forecast_tomorrow_sunset = day_forecast_tomorrow["sunset"]
# 最低温度
day_forecast_tomorrow_temperature_min = day_forecast_tomorrow["tempMin"] + "℃"
# 最高温度
day_forecast_tomorrow_temperature_max = day_forecast_tomorrow["tempMax"] + "℃"
# 夜间天气
day_forecast_tomorrow_night = day_forecast_today["textNight"]
# 白天风向
day_forecast_tomorrow_windDirDay = day_forecast_today["windDirDay"]
# 夜间风向
day_forecast_tomorrow_windDirNight = day_forecast_today["windDirNight"]
# 风力等级
day_forecast_tomorrow_windScaleDay = day_forecast_today["windScaleDay"]
# -----------------------明天天气状况-----------------------------


# -----------------------后天天气状况-----------------------------
# 天气状况
day_forecast_T2 = day_forecast_json["daily"][2]
# 天气
day_forecast_T2_textDay = day_forecast_T2["textDay"]
# 最低温度
day_forecast_T2_temperature_min = day_forecast_T2["tempMin"] + "℃"
# 最高温度
day_forecast_T2_temperature_max = day_forecast_T2["tempMax"] + "℃"
# -----------------------后天天气状况-----------------------------