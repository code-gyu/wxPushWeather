import json
import requests
import env
import os

from datetime import datetime, timedelta
from wechatpy import WeChatClient
from wechatpy.client.api import WeChatMessage
from get_data import *

# 哪天在一起的
start_date = os.environ['START_DATE']
# 和风天气key
appKey = os.environ['APP_KEY']
# 和风api的host请求地址
hostUrl = os.environ['HOST_URL']
# 生日
birthday = os.environ['BIRTHDAY']
# 微信公众号的appid和app_secret
app_id = os.environ["APP_ID"]
app_secret = os.environ["APP_SECRET"]
# 微信公众号的user_id,多个用;（分号）隔开
user_ids = os.environ["USER_IDS"]
# 模板id
template_id = os.environ["TEMPLATE_ID"]
# 呢称
name = os.environ['NAME']
# 城市
city = os.environ['CITY']
# 自定义消息
message = os.environ['MESSAGE']

# 当前时间
today = datetime.now()
# YYYY年MM月DD日
today_date = today.strftime("%Y年%m月%d日")

if __name__ == '__main__':
    # 获取微信客户端
    client = WeChatClient(app_id, app_secret)

    # 获取微信模板消息接口
    wm = WeChatMessage(client)

    # 获取城市代码
    city_id = get_city_id(appKey, hostUrl, city)

    # 获取天气信息
    weather = get_weather(city_id)

    # 获取彩虹屁
    note1, note2, note3, note4, note5 = cut_words(get_words())

    # 获取运势
    test = '单身的你，脱单压力有点大，别因为着急就随便开始一段感情，耐心等待那个真正契合的人。已有伴者的你，感情中会遇到一些小问题，别逃避，和伴侣一起坦诚面对。坐下来好好沟通，把心里的想法都说出来，共同寻找解决办法，这样才能让感情在磨合中更加深厚。'
    lf1, lf2, lf3, lf4, lf5, lf6, lf7, lf8, lf9, lf10 = cut_words(test, 10)
    # [_, constellation] = get_constellation(birthday)
    # fortune = get_fortune(constellation, 1)
    # lf1, lf2, lf3, lf4, lf5, lf6, lf7, lf8, lf9, lf10 = cut_words(fortune['爱情运势'], 10)

    # 获取每日一句
    text_cn, text_en = get_CIBA()

    # 获取假期信息
    weekend = get_holiday(4)
    weekend1, weekend2, weekend3 = cut_words(weekend, 3)
    holiday = get_holiday(2)
    holiday1, holiday2, holiday3, holiday4, holiday5 = cut_words(holiday, 5)

    # 计算生日
    birthday_days = get_birthday(birthday)

    # 对自定义消息切片
    message1, message2, message3 = cut_words(message, 3)

    # 获取当前UTC时间
    now_utc = datetime.utcnow()
    # 转换为北京时间（UTC+8）
    beijing_time = now_utc + timedelta(hours=8)
    print("当前时间：" + str(beijing_time) + " 即将推送信息")

    data = {"name": {"value": name},
            "today": {"value": today_date},
            "city": {"value": city},
            "text_cn": {"value": text_cn},
            "text_en": {"value": text_en},
            "weekend1": {"value": weekend1}, "weekend2": {"value": weekend2}, "weekend3": {"value": weekend3},
            "holiday1": {"value": holiday1}, "holiday2": {"value": holiday2}, "holiday3": {"value": holiday3},
            "holiday4": {"value": holiday4}, "holiday5": {"value": holiday5},
            "birthday_days": {"value": birthday_days},
            "message1": {"value": message1}, "message2": {"value": message2}, "message3": {"value": message3},
            "lf1": {"value": lf1}, "lf2": {"value": lf2}, "lf3": {"value": lf3},
            "lf4": {"value": lf4}, "lf5": {"value": lf5}, "lf6": {"value": lf6},
            "lf7": {"value": lf7}, "lf8": {"value": lf8}, "lf9": {"value": lf9},
            "lf10": {"value": lf10},
            "note1": {"value": note1}, "note2": {"value": note2}, "note3": {"value": note3},
            "note4": {"value": note4}, "note5": {"value": note5}
            }
    data.update(weather)
    # print(data)

    # 拆分user_ids
    user_ids = user_ids.split(";")
    for e in user_ids:
        res = wm.send_template(e, template_id, data)
        print(res)
