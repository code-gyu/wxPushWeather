import re
import requests
import json
import cloudscraper
from datetime import datetime, date
from bs4 import BeautifulSoup


def cut_words(text, groups=5):
    """
    以20字符为一组分割字符串，默认5组

    Args:
        text (Str): 文本
        groups (Int): 组数

    Returns:
        List: 分组列表
    """
    # 按照20个字符分割字符串
    chunk_size = 20
    split_notes = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
    # 分配note N 如果split_notes元素少于5，则用空字符串填充
    results = (split_notes + [""] * groups)[:groups]
    return results


def get_city_id(appKey, hostUrl, city):
    """
    使用和风天气api获取城市代码

    Args:
        appKey (Str): 和风天气key
        hostUrl (Int): 和风天气请求url头
        city (Str): 城市名称

    Returns:
        Int: 城市代码
    """
    # 构建请求体
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    params = {
        "key": appKey,
        "location": city
    }

    # 根据城市名查找地理位置
    url = hostUrl + "/geo/v2/city/lookup"
    resp_json = json.loads(requests.get(url, params, headers=headers).text)
    city_id = resp_json["location"][0]["id"]
    print("获取城市代码成功")
    return city_id


def get_weather_icon(weather_text):
    """
    获取天气图标
    """
    # 默认图标（彩虹）
    weather_icon = '🌈'
    # 天气图标和对应关键词的映射
    weather_mapping = [
        ('☀️', '晴'),
        ('☁️', '阴'),
        ('⛅️', '云'),
        ('☃️', '雪'),
        ('⛈️', '雷'),
        ('🏜️', '沙'),
        ('🏜️', '尘'),
        ('🌫️', '雾'),
        ('🌫️', '霾'),
        ('🌪️', '风'),
        ('🌧️', '雨')
    ]

    # 查找匹配的天气图标
    for icon, keyword in weather_mapping:
        if keyword in weather_text:
            weather_icon = icon
            break

    return weather_icon


def get_weather(city_code = '101020100', day = 0):
    """
    获取天气状态，免费接口

    Args:
        city_code (Str): 城市代码，默认上海
        day (Int): 未来第几天的天气，默认0

    Returns:
        Dict: 天气状态字典
    """
    url = f"http://t.weather.itboy.net/api/weather/city/{city_code}"
    resp_json = json.loads(requests.get(url).text)
    # print(resp_json)
    if resp_json['status'] != 200:
        print("获取天气状态失败")
        # return get_weather(city_code)
    weather = resp_json['data']['forecast'][day].get('type')
    result = {
        "date": {"value": resp_json['data']['forecast'][0].get('ymd')},  # 今日日期
        "week": {"value": resp_json['data']['forecast'][0].get('week')},  # 今日星期
        "shidu": {"value": resp_json['data'].get('shidu')},  # 湿度
        "pm25": {"value": resp_json['data'].get('pm25')},  # PM2.5
        "pm10": {"value": resp_json['data'].get('pm10')},  # PM10
        "quality": {"value": resp_json['data'].get('quality')},  # 空气质量
        "wendu": {"value": resp_json['data'].get('wendu')},  # 温度
        "ganmao": {"value": resp_json['data'].get('ganmao')},  # 感冒提醒
        "sunrise": {"value": resp_json['data']['forecast'][day].get('sunrise')},  # 日出时间
        "sunset": {"value": resp_json['data']['forecast'][day].get('sunset')},  # 日落时间
        "aqi": {"value": resp_json['data']['forecast'][day].get('aqi')},  # 空气质量指数
        "weather": {"value": get_weather_icon(weather) + weather},  # 天气情况
        "max_temperature": {"value": resp_json['data']['forecast'][day].get('high').replace('高温 ', '')},  # 最高温度
        "min_temperature": {"value": resp_json['data']['forecast'][day].get('low').replace('低温 ', '')},  # 最低温度
        "wind_direction": {"value": resp_json['data']['forecast'][day].get('fx')},  # 风向
        "wind_scale": {"value": resp_json['data']['forecast'][day].get('fl')},  # 风力等级
        "notice":{"value": resp_json['data']['forecast'][day].get('notice')},  # 温馨提示
    }
    print("获取天气状态成功")
    return result


def get_words():
    """
    获取彩虹屁
    """
    words = requests.get("https://api.shadiao.pro/chp")
    if words.status_code != 200:
        print("获取彩虹屁失败")
        # return get_words()
    text = words.json()['data']['text']
    print("获取彩虹屁成功")
    return text


def get_CIBA():
    """
    获取金山词霸每日一句
    """
    words = requests.get("https://open.iciba.com/dsapi/")
    if words.status_code != 200:
        return get_words()
    text_cn = words.json()['note'].replace('\u200b', '')
    text_en = words.json()['content'].replace('\u200b', '')
    print("获取每日一句成功")
    return text_cn, text_en


def get_holiday(flag):
    """
    获取假期信息\n
    "http://timor.tech/api/holiday/next"： 最近一次节假日信息\n
    "http://timor.tech/api/holiday/tts"： 最近一次放假安排\n
    "http://timor.tech/api/holiday/tts/next"： 最近一次节假日安排\n
    "http://timor.tech/api/holiday/tts/tomorrow"： 回答明天是否放假

    Args:
        flag (Int): 模式选择。数字1-4

    Returns:
        List: (节日名，节日时间，还有几天) / (Str)文本
    """
    match flag:
        case 1:
            url = "http://timor.tech/api/holiday/next"
        case 2:
            url = "http://timor.tech/api/holiday/tts"
        case 3:
            url = "http://timor.tech/api/holiday/tts/next"
        case 4:
            url = "http://timor.tech/api/holiday/tts/tomorrow"
        case _:
            print("参数错误")
            return None

    # 绕过Cloudflare
    scraper = cloudscraper.create_scraper()
    response = scraper.get(url)
    resp_json = json.loads(response.text)
    if resp_json['code'] != 0:
        print("获取假期信息失败")
    print("获取假期信息成功")

    if flag != 1:
        return resp_json['tts']
    else:
        return resp_json['holiday']['name'], resp_json['holiday']['date'], resp_json['holiday']['rest']


def get_constellation(birthday):
    """
    获取星座信息

    Args:
        birthday (Str): 出生日期 %Y-%m-%d

    Returns:
        Str: 星座名， 星座英文名
    """
    constellations = [
        ("摩羯座", (12, 22), (1, 19)),
        ("水瓶座", (1, 20), (2, 18)),
        ("双鱼座", (2, 19), (3, 20)),
        ("白羊座", (3, 21), (4, 19)),
        ("金牛座", (4, 20), (5, 20)),
        ("双子座", (5, 21), (6, 21)),
        ("巨蟹座", (6, 22), (7, 22)),
        ("狮子座", (7, 23), (8, 22)),
        ("处女座", (8, 23), (9, 22)),
        ("天秤座", (9, 23), (10, 23)),
        ("天蝎座", (10, 24), (11, 22)),
        ("射手座", (11, 23), (12, 21)),
    ]
    constellations_en = {
        "摩羯座": "capricorn",
        "水瓶座": "aquarius",
        "双鱼座": "pisces",
        "白羊座": "aries",
        "金牛座": "taurus",
        "双子座": "gemini",
        "巨蟹座": "cancer",
        "狮子座": "leo",
        "处女座": "virgo",
        "天秤座": "libra",
        "天蝎座": "scorpio",
        "射手座": "sagittarius",
    }

    birthday = datetime.strptime(birthday, "%Y-%m-%d")
    month = birthday.month
    day = birthday.day

    for name, start, end in constellations:
        if (month == start[0] and day >= start[1]) or (month == end[0] and day <= end[1]):
            return name, constellations_en[name]
    print("输入日期有误")
    return None


def get_fortune(constellation, order):
    """
    获取运势信息

    Args:
        constellation (Str): 星座英文名
        order (Int): 运势序号0-4。['今日', '明日', '本周', '本月', '今年']

    Returns:
        Dict: 运势信息字典

            - "综合运势" (str)
            - "爱情运势" (str)
            - "事业学业" (str)
            - "财富运势" (str)
            - "健康运势" (str)
    """
    periods = ['今日', '明日', '本周', '本月', '今年']
    dict_fortune = {
        "综合运势": "",
        "爱情运势": "",
        "事业学业": "",
        "财富运势": "",
        "健康运势": "",
    }

    url = f"https://www.xzw.com/fortune/{constellation}/{order}.html"
    resp = requests.get(url)
    if resp.status_code != 200:
        print("获取运势信息失败")
        return None
    soup = BeautifulSoup(resp.text, "html.parser")
    for idx, item in enumerate(dict_fortune, start=1):
        el = soup.select_one(f".c_cont p strong.p{idx}")  # 在 .c_cont 区域下的 <p> 标签里的 <strong class="pX"> 元素
        if el and el.next_sibling:
            # 选择strong标签的下一个内容
            text = str(el.next_sibling)
            value = text.replace('<span>', '').replace('</span>', '')
            value = re.sub(r"<small>.*?</small>", "", value)
        else:
            value = "暂无运势信息"
        dict_fortune[item] = value
    print("获取运势信息成功")
    return dict_fortune


def get_birthday(birthday):
    """
    生日计算，精确到天
    """
    if len(birthday.split('-')) == 3:
        birthday_month_day = "-".join(birthday.split("-")[1:3])
    else:
        birthday_month_day = birthday
    next_birthday = datetime.strptime(str(date.today().year) + "-" + birthday_month_day, "%Y-%m-%d")
    if next_birthday < datetime.now():
        next_birthday = next_birthday.replace(year=next_birthday.year + 1)
    return (next_birthday - datetime.now()).days + 1


# def days_until_spring_festival(year=None):
#     """
#     计算距离下一个春节还有多少天。
#     如果未提供年份，则默认为当前年份。
#     """
#     if year is None:
#         year = datetime.now().year  # 获取当前年份
#
#     # 获取当年春节的日期（农历正月初一转换为公历）
#     spring_festival_lunar = LunarDate(year, 1, 1)
#     spring_festival_solar = spring_festival_lunar.toSolarDate()
#
#     # 获取当前日期
#     today = datetime.now().date()
#
#     # 计算差值，注意需要将日期转换为同类型的对象才能相减
#     days_until = (spring_festival_solar - today).days
#
#     # 如果春节已经过去，则计算到下一年的春节
#     if days_until <= 0:
#         days_until = days_until_spring_festival(year + 1)
#
#     return days_until
#
#
# # 在一起多天计算
# def get_count():
#     delta = today - datetime.strptime(start_date, "%Y-%m-%d")
#     return delta.days+1


if __name__ == '__main__':
    # get_weather()
    # print(get_fortune("taurus", 5))
    print(get_birthday("08-27"))