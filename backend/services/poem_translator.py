"""古诗意象 → 英文关键词翻译器。

Used by ai_service to convert Chinese poem prompts into English keywords
that SD's CLIP text encoder can understand. Without this, Chinese characters
get tokenised as raw UTF-8 bytes and carry no semantic meaning.

Strategy: longest-match-first dictionary lookup over Chinese substrings;
non-Chinese characters (English, spaces) pass through unchanged.
"""

import re
from functools import lru_cache
from typing import Tuple

# ────────────────────────────────────────────────────────────────
# 意象词典 — 按类别分组便于维护
# ────────────────────────────────────────────────────────────────

# 多字成语 / 固定意象（优先匹配，避免被单字拆散）
COMPOUND_IMAGERY: dict[str, str] = {
    # 天文 / 气象
    "明月": "bright full moon",
    "新月": "crescent moon",
    "残月": "waning moon",
    "弯月": "crescent moon",
    "月光": "moonlight",
    "月色": "moonlight",
    "朝阳": "sunrise sun",
    "夕阳": "sunset sun",
    "落日": "setting sun",
    "残阳": "fading sunset",
    "晨曦": "dawn light",
    "晚霞": "evening glow",
    "朝霞": "morning glow",
    "彩霞": "colorful clouds",
    "云霞": "rosy clouds",
    "白云": "white clouds",
    "乌云": "dark clouds",
    "浮云": "drifting clouds",
    "薄雾": "thin mist",
    "晨雾": "morning mist",
    "暮霭": "evening mist",
    "烟雨": "misty rain",
    "细雨": "drizzle",
    "春雨": "spring rain",
    "秋雨": "autumn rain",
    "微风": "gentle breeze",
    "春风": "spring breeze",
    "秋风": "autumn wind",
    "寒风": "cold wind",
    "白雪": "white snow",
    "飞雪": "falling snow",
    "霜降": "frost",

    # 山水
    "群山": "mountain range",
    "远山": "distant mountains",
    "青山": "green mountains",
    "翠峰": "emerald peaks",
    "苍山": "ancient grey mountains",
    "雪山": "snowy mountains",
    "山峦": "rolling mountains",
    "山间": "in the mountains",
    "山麓": "mountain foot",
    "山顶": "mountain peak",
    "悬崖": "cliff",
    "峭壁": "steep cliff",
    "深谷": "deep valley",
    "幽谷": "secluded valley",
    "长河": "long river",
    "大江": "great river",
    "江水": "river water",
    "河流": "river",
    "溪水": "stream",
    "小溪": "small stream",
    "清溪": "clear brook",
    "瀑布": "waterfall",
    "飞瀑": "flying waterfall",
    "清泉": "clear spring",
    "山泉": "mountain spring",
    "湖水": "lake water",
    "湖光": "lake reflection",
    "明湖": "shimmering lake",
    "碧波": "azure waves",
    "海浪": "sea waves",
    "波涛": "waves",

    # 植物
    "松柏": "pine and cypress",
    "古松": "ancient pine",
    "苍松": "old pine tree",
    "翠竹": "emerald bamboo",
    "竹林": "bamboo grove",
    "梅花": "plum blossom",
    "寒梅": "winter plum",
    "红梅": "red plum blossom",
    "白梅": "white plum blossom",
    "桃花": "peach blossom",
    "杏花": "apricot blossom",
    "李花": "plum flower",
    "兰花": "orchid",
    "幽兰": "secluded orchid",
    "菊花": "chrysanthemum",
    "黄菊": "yellow chrysanthemum",
    "荷花": "lotus flower",
    "莲花": "lotus blossom",
    "残荷": "withered lotus",
    "杨柳": "willow tree",
    "垂柳": "weeping willow",
    "枫叶": "maple leaves",
    "红叶": "red autumn leaves",
    "落叶": "fallen leaves",
    "野花": "wild flowers",
    "繁花": "blooming flowers",
    "芳草": "fragrant grass",
    "绿草": "green grass",
    "青草": "verdant grass",
    "树林": "forest",
    "丛林": "thick forest",
    "古树": "ancient tree",

    # 动物
    "白鹤": "white crane",
    "仙鹤": "celestial crane",
    "鸿雁": "wild goose",
    "孤雁": "lone wild goose",
    "燕子": "swallow",
    "黄莺": "oriole",
    "杜鹃": "cuckoo bird",
    "鸳鸯": "mandarin ducks",
    "鸟鸣": "birdsong",
    "锦鲤": "koi fish",
    "白马": "white horse",
    "骏马": "noble horse",
    "蝴蝶": "butterfly",
    "蜻蜓": "dragonfly",

    # 建筑 / 人物
    "亭子": "pavilion",
    "凉亭": "cool pavilion",
    "草亭": "thatched pavilion",
    "楼阁": "tower pavilion",
    "高楼": "high tower",
    "古寺": "ancient temple",
    "山寺": "mountain temple",
    "禅寺": "Zen temple",
    "古塔": "ancient pagoda",
    "宝塔": "treasure pagoda",
    "石桥": "stone bridge",
    "小桥": "small bridge",
    "拱桥": "arched bridge",
    "古道": "ancient road",
    "山路": "mountain path",
    "小径": "narrow path",
    "竹篱": "bamboo fence",
    "茅屋": "thatched cottage",
    "草堂": "thatched hall",
    "渔船": "fishing boat",
    "孤舟": "lone boat",
    "扁舟": "small boat",
    "帆船": "sailboat",
    "灯笼": "lantern",
    "酒杯": "wine cup",

    # 人物
    "渔翁": "old fisherman",
    "渔夫": "fisherman",
    "樵夫": "woodcutter",
    "牧童": "shepherd boy",
    "童子": "young boy",
    "书生": "scholar",
    "高士": "noble hermit",
    "隐士": "hermit",
    "道士": "Taoist priest",
    "僧人": "Buddhist monk",
    "佳人": "beautiful lady",
    "美人": "beautiful woman",

    # 时间 / 季节
    "春日": "spring day",
    "夏日": "summer day",
    "秋日": "autumn day",
    "冬日": "winter day",
    "深秋": "late autumn",
    "初春": "early spring",
    "寒冬": "cold winter",
    "盛夏": "midsummer",
    "黄昏": "dusk",
    "傍晚": "evening",
    "清晨": "early morning",
    "拂晓": "daybreak",
    "深夜": "late night",
    "月夜": "moonlit night",
    "雪夜": "snowy night",
    "雨夜": "rainy night",

    # 情境 / 氛围
    "山居": "mountain dwelling",
    "归隐": "reclusive life",
    "诗意": "poetic atmosphere",
    "禅意": "Zen mood",
    "意境": "artistic conception",
    "空灵": "ethereal",
    "寂静": "tranquil silence",
    "幽静": "secluded quiet",
    "苍茫": "vast and dim",
    "辽阔": "vast and open",

    # ─── v2 扩展：高频诗词意象 ───

    # 地名 / 关塞
    "黄河": "Yellow River",
    "长江": "Yangtze River",
    "黄鹤楼": "Yellow Crane Tower",
    "岳阳楼": "Yueyang Tower",
    "滕王阁": "Tengwang Pavilion",
    "玉门关": "Jade Gate Pass",
    "阳关": "Yang Pass at frontier",
    "雁门": "Yanmen Pass",
    "扬州": "Yangzhou city",
    "江南": "south of the river",
    "塞外": "beyond the frontier",
    "塞北": "northern frontier",
    "大漠": "great desert",
    "沙漠": "vast desert",
    "黄沙": "yellow desert sand",
    "长城": "Great Wall",
    "故园": "old homeland garden",
    "故乡": "hometown",
    "故里": "hometown",
    "故国": "old homeland",
    "天涯": "distant horizon",
    "海角": "remote edge of sea",

    # 距离 / 尺度
    "千里": "thousand miles vista",
    "万里": "vast distance",
    "百里": "hundred miles",
    "千山": "thousand mountains",
    "万水": "myriad rivers",
    "千秋": "thousand autumns eternity",
    "万古": "eternity",
    "千载": "thousand years",
    "千年": "thousand years",
    "九天": "ninth heaven",
    "云端": "above clouds",
    "天际": "horizon",
    "天边": "edge of sky",

    # 山水补充
    "两岸": "both river banks",
    "江边": "riverside",
    "湖畔": "lakeside",
    "海边": "seaside",
    "山间": "amid mountains",
    "山顶": "mountain summit",
    "山脚": "mountain foot",
    "山中": "in the mountains",
    "林中": "in the forest",
    "林下": "under the trees",
    "崖上": "on cliff edge",
    "云海": "sea of clouds",
    "雾海": "sea of mist",
    "烟波": "misty waves",
    "烟雨": "misty rain",
    "烟村": "misty village",
    "烟柳": "misty willow",
    "烟花": "spring blossoms in mist",
    "暮霭": "evening haze",
    "晚霞": "evening glow",
    "彩云": "colored clouds",
    "祥云": "auspicious clouds",
    "孤云": "lonely cloud",
    "残云": "scattered clouds",

    # 植物补充
    "枯藤": "dried withered vines",
    "古藤": "ancient vines",
    "老树": "old gnarled tree",
    "古木": "ancient tree",
    "枯木": "withered tree",
    "老松": "ancient pine",
    "古松": "venerable pine",
    "翠柳": "emerald willow",
    "细柳": "slender willow",
    "落花": "fallen flower petals",
    "落红": "fallen red petals",
    "残花": "withered flowers",
    "繁花": "lush blossoms",
    "花瓣": "flower petals",
    "花影": "flower shadow",
    "花径": "flower path",
    "莲叶": "lotus leaves",
    "荷叶": "lotus leaves",
    "莲蓬": "lotus seed pod",
    "桃花": "peach blossom",
    "杨花": "willow catkins",
    "梨花": "pear blossom",
    "葡萄": "grapes",
    "稻田": "rice paddy",
    "草地": "grassland",
    "野草": "wild grass",
    "青草": "verdant grass",
    "芳草": "fragrant grass",

    # 动物补充
    "黄鹂": "yellow oriole",
    "白鹭": "white egret",
    "啼鸟": "singing bird",
    "归鸟": "returning bird",
    "飞鸟": "flying birds",
    "山鸟": "mountain bird",
    "水鸟": "waterbird",
    "昏鸦": "evening crow at dusk",
    "寒鸦": "cold-weather crow",
    "暮鸦": "dusk crow",
    "孤鸿": "lonely swan",
    "群鸿": "flock of swans",
    "飞雁": "flying wild geese",
    "鸿雁": "wild swan goose",
    "白鸥": "white seagull",
    "沙鸥": "sand gull",
    "瘦马": "lean weary horse",
    "战马": "war horse",
    "老马": "old horse",
    "骏马": "noble swift horse",
    "归马": "returning horse",
    "蝉鸣": "cicada chirping",

    # 建筑 / 物 补充
    "古道": "ancient road",
    "山路": "mountain path",
    "石径": "stone path",
    "幽径": "secluded path",
    "小径": "narrow path",
    "长亭": "long farewell pavilion",
    "短亭": "short pavilion",
    "钟楼": "bell tower",
    "钟声": "bell sound",
    "鼓声": "drum sound",
    "古庙": "ancient temple",
    "禅院": "Zen temple courtyard",
    "庭院": "courtyard",
    "庭前": "before the courtyard",
    "茅屋": "thatched hut",
    "茅舍": "thatched cottage",
    "草堂": "thatched scholar hall",
    "渔舟": "fishing boat",
    "渔船": "fishing skiff",
    "孤帆": "lone sail",
    "白帆": "white sail",
    "归舟": "returning boat",
    "兰舟": "magnolia boat",
    "扁舟": "small skiff",
    "夜光杯": "luminous jade cup",
    "金樽": "golden wine cup",
    "酒杯": "wine cup",
    "美酒": "fine wine",
    "罗衣": "silk robe",
    "罗裙": "silk skirt",
    "玉笛": "jade flute",
    "羌笛": "Qiang flute",
    "琵琶": "pipa lute",
    "古琴": "ancient guqin zither",
    "红烛": "red wedding candle",
    "残灯": "dying lamp",
    "灯火": "lantern lights",
    "渔灯": "fishing lantern",

    # 人物补充
    "蓑笠翁": "old fisherman in straw cloak and bamboo hat",
    "披蓑": "wearing straw cloak",
    "独钓": "fishing alone",
    "钓鱼": "fishing",
    "牧牛": "tending cattle",
    "采菊": "picking chrysanthemums",
    "采莲": "picking lotus",
    "故人": "old friend",
    "亲人": "loved ones",
    "亲友": "kin and friends",
    "行人": "traveler on road",
    "游人": "wanderer",
    "归人": "returning traveler",
    "征人": "soldier on campaign",
    "戍人": "frontier guard",
    "老翁": "old man",
    "白发": "white-haired elder",
    "白头": "white-haired old age",
    "牧童": "shepherd boy",
    "渔翁": "old fisherman",

    # 时间补充
    "夕阳": "setting sun",
    "落日": "sinking sun",
    "斜阳": "slanting sun",
    "残阳": "fading sun",
    "白日": "bright daylight sun",
    "红日": "red sun",
    "旭日": "rising sun",
    "暮色": "twilight color",
    "夜色": "night colors",
    "黄昏": "dusk twilight",
    "黎明": "dawn light",
    "拂晓": "daybreak",
    "三月": "spring month March",
    "九月": "autumn ninth month",
    "中秋": "Mid-Autumn",
    "重阳": "Double Ninth festival",
    "新春": "new spring",
    "早春": "early spring",
    "暮春": "late spring",
    "深秋": "late autumn",
    "寒秋": "cold autumn",
    "金秋": "golden autumn",

    # 战争 / 边塞
    "烽火": "beacon fire of war",
    "战火": "war flames",
    "金戈": "metal halberd",
    "铁马": "iron-clad warhorse",
    "甲胄": "armor and helmet",
    "弓箭": "bow and arrow",

    # 情境 / 动作
    "把酒": "raising wine cup",
    "举杯": "raising the cup",
    "举头": "raising head",
    "低头": "lowering head",
    "回首": "turning back",
    "望月": "gazing at moon",
    "邀月": "inviting moon as friend",
    "对月": "facing the moon",
    "倚楼": "leaning on tower",
    "凭栏": "leaning on railing",
    "登楼": "climbing tower",
    "登高": "ascending the heights",
    "远望": "gazing afar",
    "凝望": "gazing intently",
    "独坐": "sitting alone",
    "独行": "walking alone",
    "独酌": "drinking alone",
    "醉卧": "drunk lying down",
    "沉吟": "deep contemplation",

    # 情感
    "思乡": "homesickness mood",
    "怀人": "longing for someone",
    "离别": "parting farewell",
    "送别": "sending off farewell",
    "重逢": "reunion",
    "断肠": "heartbroken sorrow",
    "肝肠": "deep sorrow",
    "愁绪": "tangled melancholy",
    "闲愁": "idle melancholy",
    "悠然": "carefree at ease",
    "婵娟": "beautiful moon goddess",
    "嫦娥": "moon goddess Chang'e",
    "玉兔": "jade rabbit moon",

    # 颜色 / 状态
    "翠绿": "emerald green",
    "苍翠": "deep emerald lush",
    "嫩绿": "tender new green",
    "金黄": "golden yellow",
    "鹅黄": "pale goose yellow",
    "嫣红": "rosy red",
    "殷红": "deep crimson",
    "朱红": "vermillion red",
    "粉白": "pale pink white",
    "蔚蓝": "azure blue",
    "碧绿": "jade green",
    "雪白": "snow white",
    "漆黑": "pitch black",
    "金光": "golden light",
    "银光": "silver light",
    "月光": "moonlight glow",
    "星光": "starlight",
    "霞光": "rosy cloud light",
    "灯光": "lamplight",
    "烛光": "candlelight",
    "波光": "rippling light",
    "湖光": "lake reflection",
    "山色": "mountain color",
    "水色": "water tones",
    "夜色": "night atmosphere",
    "春色": "spring colors",
    "秋色": "autumn colors",

    # 自然现象
    "接天": "stretching to the sky",
    "映日": "reflecting sunlight",
    "向日": "facing the sun",
    "对影": "facing one's shadow",
    "斜风": "slanting wind",
    "细雨": "fine drizzle",
    "微雨": "light rain",
    "暴雨": "heavy rainstorm",
    "骤雨": "sudden downpour",
    "飞雪": "drifting snow",
    "瑞雪": "auspicious snow",
    "微雪": "light snow",
    "霜雪": "frost and snow",
    "寒霜": "cold frost",
    "晨露": "morning dew",
    "白露": "white dew",
    "霜花": "frost crystals",
    "冰雪": "ice and snow",
    "冰封": "frozen over",
    "玉壶": "jade pot",
    "玉盘": "jade plate (moon metaphor)",
    "银盘": "silver plate (moon metaphor)",
    "瑶池": "jade pool of immortals",
}

# 单字意象（次优先）
SINGLE_IMAGERY: dict[str, str] = {
    # 天文 / 气象
    "月": "moon",
    "日": "sun",
    "星": "stars",
    "云": "clouds",
    "雾": "mist",
    "烟": "smoke mist",
    "霭": "mist",
    "霜": "frost",
    "露": "dew",
    "雨": "rain",
    "雪": "snow",
    "风": "wind",
    "雷": "thunder",
    "霞": "rosy clouds",

    # 山水
    "山": "mountain",
    "峰": "peak",
    "岭": "ridge",
    "丘": "hill",
    "崖": "cliff",
    "壑": "ravine",
    "谷": "valley",
    "江": "great river",
    "河": "river",
    "湖": "lake",
    "海": "sea",
    "潭": "pond",
    "渊": "deep pool",
    "溪": "brook",
    "泉": "spring water",
    "瀑": "waterfall",
    "波": "waves",
    "浪": "waves",
    "潮": "tide",
    "石": "rocks",
    "岩": "boulder",
    "岸": "shore",
    "滩": "sandy beach",

    # 植物
    "松": "pine tree",
    "竹": "bamboo",
    "梅": "plum blossom",
    "兰": "orchid",
    "菊": "chrysanthemum",
    "荷": "lotus",
    "莲": "lotus",
    "柳": "willow",
    "桃": "peach blossom",
    "杏": "apricot blossom",
    "桂": "osmanthus",
    "枫": "maple",
    "梧": "phoenix tree",
    "杨": "poplar",
    "树": "tree",
    "林": "forest",
    "草": "grass",
    "花": "flower",
    "叶": "leaves",
    "苔": "moss",

    # 动物
    "鸟": "bird",
    "鹤": "crane",
    "雁": "wild goose",
    "燕": "swallow",
    "莺": "oriole",
    "鹊": "magpie",
    "鸥": "seagull",
    "鱼": "fish",
    "鲤": "carp",
    "龙": "Chinese dragon",
    "凤": "phoenix",
    "马": "horse",
    "鹿": "deer",
    "虎": "tiger",

    # 建筑 / 物品
    "亭": "pavilion",
    "楼": "tower",
    "阁": "loft",
    "台": "terrace",
    "宫": "palace",
    "殿": "hall",
    "寺": "temple",
    "塔": "pagoda",
    "桥": "bridge",
    "舟": "boat",
    "船": "boat",
    "帆": "sail",
    "屋": "house",
    "亭": "pavilion",
    "墙": "wall",
    "门": "gate",
    "窗": "window",
    "灯": "lantern",
    "烛": "candle",
    "炉": "incense burner",
    "琴": "guqin zither",
    "棋": "go chess",
    "书": "scroll book",
    "画": "painting",
    "酒": "wine cup",
    "茶": "tea",

    # 时间
    "春": "spring",
    "夏": "summer",
    "秋": "autumn",
    "冬": "winter",
    "晨": "morning",
    "朝": "morning",
    "午": "noon",
    "暮": "dusk",
    "昏": "twilight",
    "夜": "night",
    "宵": "night",

    # 颜色 / 形容
    "红": "red",
    "白": "white",
    "青": "azure",
    "黑": "black",
    "黄": "yellow",
    "翠": "emerald green",
    "苍": "grey-green",
    "金": "golden",
    "银": "silver",
    "碧": "jade green",
    "墨": "ink black",
    "素": "plain white",

    # 情境
    "寒": "cold atmosphere",
    "暖": "warm",
    "幽": "secluded",
    "静": "tranquil",
    "空": "empty",
    "古": "ancient",
    "孤": "solitary",
    "独": "alone",
    "远": "distant",
    "深": "deep",
    "高": "high",
    "野": "wild",

    # 动作（少数几个对画面有视觉提示意义的）
    "照": "illuminating",
    "流": "flowing water",
    "飞": "flying",
    "落": "falling",
    "归": "returning home",
    "卧": "resting",
    "立": "standing",
    "游": "wandering",
    "啼": "bird calling",
    "鸣": "chirping calling",
    "醉": "drunken",
    "笑": "smiling",
    "舞": "dancing",
    "歌": "singing",
    "吟": "chanting verse",

    # 缺漏的常见单字
    "鸦": "crow",
    "鹂": "oriole",
    "鹭": "egret",
    "鸿": "swan goose",
    "鹊": "magpie",
    "雀": "sparrow",
    "莺": "oriole bird",
    "蝉": "cicada",
    "蛾": "moth",
    "笛": "bamboo flute",
    "笙": "sheng mouth organ",
    "箫": "vertical flute",
    "鼓": "drum",
    "钟": "temple bell",
    "杯": "cup",
    "壶": "wine pot",
    "盏": "small cup",
    "扇": "folding fan",
    "帘": "curtain",
    "帐": "tent canopy",
    "席": "mat",
    "蓑": "straw rain cloak",
    "笠": "bamboo hat",
    "杖": "walking staff",
    "鞭": "horse whip",
    "径": "narrow path",
    "渚": "small islet",
    "洲": "river island",
    "沙": "sand",
    "尘": "dust",
    "影": "shadow silhouette",
    "光": "light glow",
    "色": "color hue",
    "声": "sound",
    "香": "fragrance",
    "梦": "dream",
    "魂": "soul",
    "心": "heart",
    "情": "emotion",
    "愁": "melancholy",

    # 人物指示单字（关键：让 PEOPLE_KEYWORDS 检测能命中）
    "翁": "old man",
    "童": "young boy",
    "妇": "woman",
    "君": "noble lord",
    "妾": "lady",
    "客": "guest traveler",
    "僧": "Buddhist monk",
    "道": "Taoist priest",
    "士": "scholar",
    "钓": "fishing",
    "耕": "ploughing farmer",
    "织": "weaving woman",
}

# 跳过的虚词（语法字、连词、助词），不参与翻译，不报"未识别"。
# 注意：不要包含 ASCII 空格/制表符等，否则会破坏英文多词短语（如 "misty mountain"）。
SKIP_CHARS = set("，。、；：！？""''《》（）()【】「」"
                 "之乎者也以与而则于在间上下中前后里外内"
                 "是为有可不无非又来去到从向何处时此那这"
                 "其矣兮焉哉乎了的得着过吗呢吧啊啦呀"
                 "已当但然即如若使虽只就还都也"
                 "知觉闻见看思想欲愿能可应需"
                 "几多少几许些"
                 "我你他她它谁您们"
                 "一二三四五六七八九十百千万")

# 中文字符判定
_CHINESE_RE = re.compile(r"[一-鿿]")


def contains_chinese(text: str) -> bool:
    """是否含中文字符（汉字）。"""
    return bool(_CHINESE_RE.search(text or ""))


def translate_imagery(text: str) -> Tuple[str, list[str]]:
    """把含中文古诗意象的文本翻译为英文关键词列表（逗号分隔）。

    非中文字符（英文 / 数字 / 空格）原样保留并加入结果。
    内部走 LRU 缓存（同一 prompt 重复请求时 0 开销）。

    Returns:
        (translated_text, untranslated_chars):
            translated_text — 翻译后的英文 prompt 片段，逗号分隔
            untranslated_chars — 字典里没找到、且不在 SKIP_CHARS 里的中文字
    """
    if not text:
        return "", []
    translated, untranslated_tuple = _translate_imagery_cached(text)
    return translated, list(untranslated_tuple)


@lru_cache(maxsize=512)
def _translate_imagery_cached(text: str) -> Tuple[str, tuple]:
    """缓存友好的内部实现 — 返回元组以便 lru_cache 哈希。"""

    # 编译多字词表（按长度倒序，最长优先匹配）
    compound_sorted = sorted(COMPOUND_IMAGERY.keys(), key=len, reverse=True)

    keywords: list[str] = []
    untranslated: list[str] = []

    # 把连续的非中文片段累积起来作为整体保留
    eng_buffer: list[str] = []

    def flush_eng():
        if eng_buffer:
            s = "".join(eng_buffer).strip(" ,，;；")
            if s:
                keywords.append(s)
            eng_buffer.clear()

    i = 0
    n = len(text)
    while i < n:
        ch = text[i]

        # 非中文：累积到 buffer
        if not _CHINESE_RE.match(ch):
            if ch in SKIP_CHARS:
                # 中文标点视为分隔符
                flush_eng()
            else:
                eng_buffer.append(ch)
            i += 1
            continue

        # 中文：先 flush 英文 buffer
        flush_eng()

        # 尝试多字词最长匹配（在 skip 之前，否则会把"春风"这种以"春"开头的 compound 误跳）
        matched = False
        for word in compound_sorted:
            if text.startswith(word, i):
                keywords.append(COMPOUND_IMAGERY[word])
                i += len(word)
                matched = True
                break
        if matched:
            continue

        # 单字匹配
        if ch in SINGLE_IMAGERY:
            keywords.append(SINGLE_IMAGERY[ch])
            i += 1
            continue

        # 单字虚词：silently 跳过
        if ch in SKIP_CHARS:
            i += 1
            continue

        # 字典里没有且非虚词：记录为 untranslated
        untranslated.append(ch)
        i += 1

    flush_eng()

    # 去重保留顺序
    seen = set()
    deduped = []
    for kw in keywords:
        kw_norm = kw.strip().lower()
        if kw_norm and kw_norm not in seen:
            seen.add(kw_norm)
            deduped.append(kw)

    return ", ".join(deduped), tuple(untranslated)
