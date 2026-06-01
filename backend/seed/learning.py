"""Learning 诗词种子数据（10首）—— 幂等执行。"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models import LearningPoem

Base.metadata.create_all(bind=engine)

POEMS = [
    dict(
        title="江雪", author="柳宗元", dynasty="唐", sort_order=1,
        lines=["千山鸟飞绝，", "万径人踪灭。", "孤舟蓑笠翁，", "独钓寒江雪。"],
        translation="用极致的空寂来衬托一个人的存在感，重点不在动作，而在寒意与孤绝。整首诗构建了一个没有声音、没有生命的世界，唯有那孤独的渔翁。",
        analysis=[
            {"term": "千山", "description": "广阔的空间感，强调孤独"},
            {"term": "鸟飞绝", "description": "生命迹象消失，营造死寂"},
            {"term": "孤舟", "description": "微小个体与宏大背景对比"},
            {"term": "寒江雪", "description": "冷色调，强化孤寂氛围"}
        ],
        imagery_items=[
            {"id": "river", "title": "寒江", "description": "冷、远、空寂",
             "image": "https://images.unsplash.com/photo-1516466723877-e4ec1d736c8a?auto=format&fit=crop&q=80&w=1200",
             "tags": ["冷色调", "水平线", "空旷"],
             "detailDescription": "寒江呈现深邃的蓝色调，水面平静如镜，反射天空的灰暗，营造时间静止的感觉。"},
            {"id": "mountain", "title": "雪山", "description": "大面积留白与疏离感",
             "image": "https://images.unsplash.com/photo-1483921020237-2ff51e8e4b22?auto=format&fit=crop&q=80&w=1200",
             "tags": ["白色", "高耸", "静默"],
             "detailDescription": "雪山以大面积白色为主，与灰暗天空形成对比，山峰轮廓简洁有力。"},
            {"id": "fisherman", "title": "渔翁", "description": "以小见大的主体焦点",
             "image": "https://images.unsplash.com/photo-1534067783941-51c9c23ecefd?auto=format&fit=crop&q=80&w=1200",
             "tags": ["人物", "孤独", "静止"],
             "detailDescription": "渔翁作为画面中唯一的人物，以极小比例呈现却成为视觉焦点。"}
        ],
        quiz_question='《江雪》中"千山鸟飞绝"主要表达了什么？',
        quiz_options=["春天鸟类迁徙", "极度的空寂与孤独", "山中无鸟居住", "冬天鸟类冬眠"],
        correct_answer="极度的空寂与孤独",
        explanation='诗人用"绝"字强调彻底的消失，配合万径无人，构建出一个极致空寂的世界，烘托主角的孤独处境。'
    ),
    dict(
        title="静夜思", author="李白", dynasty="唐", sort_order=2,
        lines=["床前明月光，", "疑是地上霜。", "举头望明月，", "低头思故乡。"],
        translation="简单的四句话，却将思乡情绪表达得淋漓尽致。月光如霜的错觉，是深夜孤独中一种特有的心理感受。",
        analysis=[
            {"term": "明月光", "description": "清冷的光线，象征离别与思念"},
            {"term": "疑是霜", "description": "错觉暗示心境的迷离与孤寂"},
            {"term": "举头/低头", "description": "动作对比，情感的起伏变化"},
            {"term": "故乡", "description": "诗眼，全诗情感指向"}
        ],
        imagery_items=[
            {"id": "moon", "title": "明月", "description": "清冷、圆满、思念",
             "image": "https://images.unsplash.com/photo-1509773896068-7fd415d91e2e?auto=format&fit=crop&q=80&w=1200",
             "tags": ["月光", "夜晚", "清冷"],
             "detailDescription": "月光洒在床前，清冷而柔和，如薄霜铺地，营造出深夜独处的寂寞氛围。"},
            {"id": "frost", "title": "地上霜", "description": "错觉与孤寂",
             "image": "https://images.unsplash.com/photo-1551582045-6ec9c11d8697?auto=format&fit=crop&q=80&w=1200",
             "tags": ["白色", "清晨", "寒意"],
             "detailDescription": "晨霜覆地的画面与月光相互呼应，清冷的白色调强化了思乡的愁绪。"}
        ],
        quiz_question='诗中"疑是地上霜"用了什么修辞手法？',
        quiz_options=["比喻", "拟人", "排比", "夸张"],
        correct_answer="比喻",
        explanation="将月光比作地上的霜，形象地描绘了月光的清冷与皎洁，同时以霜的寒意烘托离乡的凄清心境。"
    ),
    dict(
        title="望庐山瀑布", author="李白", dynasty="唐", sort_order=3,
        lines=["日照香炉生紫烟，", "遥看瀑布挂前川。", "飞流直下三千尺，", "疑是银河落九天。"],
        translation="李白以夸张的笔法描绘庐山瀑布，将自然奇景升华为神话般的壮丽意象，展现其豪放的浪漫主义风格。",
        analysis=[
            {"term": "紫烟", "description": "日光与云雾的神秘交融"},
            {"term": "挂前川", "description": "静态化的瀑布，如画卷悬挂"},
            {"term": "三千尺", "description": "夸张手法，强调瀑布的壮观"},
            {"term": "银河", "description": "瀑布与天河的浪漫联想"}
        ],
        imagery_items=[
            {"id": "waterfall", "title": "飞瀑", "description": "垂直力量与动感",
             "image": "https://images.unsplash.com/photo-1432405972618-c60b0225b8f9?auto=format&fit=crop&q=80&w=1200",
             "tags": ["白色", "动感", "垂直"],
             "detailDescription": "瀑布从高处飞泻而下，白色水流与深绿山体形成强烈对比，展现磅礴的自然力量。"},
            {"id": "mist", "title": "紫烟", "description": "朦胧神秘的氛围",
             "image": "https://images.unsplash.com/photo-1470115636492-6d2b56f9146d?auto=format&fit=crop&q=80&w=1200",
             "tags": ["紫色", "朦胧", "神秘"],
             "detailDescription": "阳光照射下山间云雾呈现紫色调，为整幅画面增添了神秘而壮美的色彩层次。"}
        ],
        quiz_question='"飞流直下三千尺"中"三千尺"运用了什么手法？',
        quiz_options=["比喻", "拟人", "夸张", "对偶"],
        correct_answer="夸张",
        explanation='用"三千尺"极度夸大瀑布的高度，突出瀑布飞流而下的壮观气势，是李白浪漫主义风格的典型体现。'
    ),
    dict(
        title="春望", author="杜甫", dynasty="唐", sort_order=4,
        lines=["国破山河在，", "城春草木深。", "感时花溅泪，", "恨别鸟惊心。"],
        translation="国家破败而山河依旧，对比中蕴含着深沉的悲痛。杜甫以花鸟有情来衬托自己忧国思家的情怀。",
        analysis=[
            {"term": "国破山河在", "description": "兴亡对比，历史的沉重感"},
            {"term": "草木深", "description": "荒芜之景，暗示战乱破败"},
            {"term": "花溅泪", "description": "以乐景写哀情，移情于物"},
            {"term": "鸟惊心", "description": "以动衬静，内心的惶恐不安"}
        ],
        imagery_items=[
            {"id": "ruins", "title": "残城春景", "description": "荒芜与生机并存",
             "image": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?auto=format&fit=crop&q=80&w=1200",
             "tags": ["废墟", "春色", "对比"],
             "detailDescription": "断壁残垣间野草丛生，破败中透出春的绿意，生与死、荣与衰的对比令人动容。"},
            {"id": "flower", "title": "泪湿春花", "description": "以乐景写哀情",
             "image": "https://images.unsplash.com/photo-1490750967868-88df5691cc0f?auto=format&fit=crop&q=80&w=1200",
             "tags": ["花朵", "水珠", "忧郁"],
             "detailDescription": "花瓣上的水珠如泪，在春光中折射出忧国忧民的深重情怀。"}
        ],
        quiz_question='"感时花溅泪"中花溅泪表达了什么？',
        quiz_options=["下雨了花上有雨水", "诗人因感伤时事而落泪", "花朵因为露水而闪光", "春天花朵开放的喜悦"],
        correct_answer="诗人因感伤时事而落泪",
        explanation="这里用拟人手法，实际上是诗人自己因感伤国事而落泪，借花来表达，情感更为含蓄深沉。"
    ),
    dict(
        title="钱塘湖春行", author="白居易", dynasty="唐", sort_order=5,
        lines=["孤山寺北贾亭西，", "水面初平云脚低。", "几处早莺争暖树，", "谁家新燕啄春泥。"],
        translation="早春时节的西湖，莺燕初归，水面平阔，一派生机勃勃的景象。诗人用细腻的笔触描绘出早春特有的韵味。",
        analysis=[
            {"term": "水面初平", "description": "春水初涨，湖面宽阔平静"},
            {"term": "云脚低", "description": "云层低垂，与水面相接"},
            {"term": "争暖树", "description": "莺儿争相占据向阳枝头"},
            {"term": "啄春泥", "description": "燕子衔泥筑巢，生机盎然"}
        ],
        imagery_items=[
            {"id": "lake", "title": "平湖云低", "description": "水天一色的开阔感",
             "image": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&q=80&w=1200",
             "tags": ["水面", "天空", "宁静"],
             "detailDescription": "湖面与天空相接，云层低垂，呈现出早春特有的空旷与清新。"},
            {"id": "swallow", "title": "新燕春泥", "description": "生机与活力",
             "image": "https://images.unsplash.com/photo-1444464666168-49d633b86797?auto=format&fit=crop&q=80&w=1200",
             "tags": ["燕子", "动感", "春天"],
             "detailDescription": "燕子低飞啄泥，象征春天的到来与生命的复苏，充满动感与生机。"}
        ],
        quiz_question="诗中描述的是哪个季节的西湖？",
        quiz_options=["初春", "暮春", "夏天", "秋天"],
        correct_answer="初春",
        explanation='莺争暖树、燕啄春泥都是早春的典型景象，"初平""云脚低"也描绘出早春湖水微涨的特征。'
    ),
    dict(
        title="山居秋暝", author="王维", dynasty="唐", sort_order=6,
        lines=["空山新雨后，", "天气晚来秋。", "明月松间照，", "清泉石上流。"],
        translation="雨后空山清新，秋天傍晚的宁静之美。松间月光与石上清泉，构成了一幅动静结合的山水画卷。",
        analysis=[
            {"term": "空山", "description": "空旷而宁静，禅意十足"},
            {"term": "新雨后", "description": "清新的气息，洗涤尘埃"},
            {"term": "明月松间照", "description": "光影交错，静谧之美"},
            {"term": "清泉石上流", "description": "流水声，打破静默，以动写静"}
        ],
        imagery_items=[
            {"id": "pine_moon", "title": "松间明月", "description": "光影交织的静谧",
             "image": "https://images.unsplash.com/photo-1475274047050-1d0c0975c63e?auto=format&fit=crop&q=80&w=1200",
             "tags": ["月光", "松树", "夜晚"],
             "detailDescription": "月光穿透松林，在地面投下斑驳光影，营造出深山夜晚特有的静谧与神秘。"},
            {"id": "spring", "title": "石上清泉", "description": "流动的生命力",
             "image": "https://images.unsplash.com/photo-1504198453319-5ce911bafcde?auto=format&fit=crop&q=80&w=1200",
             "tags": ["流水", "石头", "清澈"],
             "detailDescription": "清澈的泉水在青石上流淌，水声潺潺，是山中最动人的自然音符。"}
        ],
        quiz_question='王维的诗被称为"诗中有画"，以下哪句最能体现这一特点？',
        quiz_options=["空山新雨后", "天气晚来秋", "明月松间照，清泉石上流", "随意春芳歇"],
        correct_answer="明月松间照，清泉石上流",
        explanation="这两句以视觉（月光松影）和听觉（泉水声）相结合，构成了一幅完整的山水画面，最能体现王维诗画合一的境界。"
    ),
    dict(
        title="水调歌头·明月几时有", author="苏轼", dynasty="宋", sort_order=7,
        lines=["明月几时有？", "把酒问青天。", "不知天上宫阙，", "今夕是何年。"],
        translation='中秋之夜，对月把酒，发出"明月几时有"的千古一问，将人间情感与天上仙境融为一体。',
        analysis=[
            {"term": "把酒问青天", "description": "豪放的姿态，对天地的追问"},
            {"term": "天上宫阙", "description": "仙境的想象，超越凡俗"},
            {"term": "今夕是何年", "description": "时间的迷离，醉意与哲思"},
            {"term": "明月", "description": "思念与团圆的永恒意象"}
        ],
        imagery_items=[
            {"id": "moon_wine", "title": "举杯邀月", "description": "人与月的对话",
             "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?auto=format&fit=crop&q=80&w=1200",
             "tags": ["月亮", "酒杯", "夜空"],
             "detailDescription": "举杯望月，月光与酒光交相辉映，人与天地的对话感在这一刻达到极致。"},
            {"id": "palace", "title": "天上宫阙", "description": "仙境的想象",
             "image": "https://images.unsplash.com/photo-1548013146-72479768bada?auto=format&fit=crop&q=80&w=1200",
             "tags": ["宫殿", "云海", "神秘"],
             "detailDescription": "云海之上的宫殿若隐若现，既是诗人对仙境的想象，也是他飘逸不羁性格的体现。"}
        ],
        quiz_question="苏轼写《水调歌头》时怀念的是谁？",
        quiz_options=["杜甫", "李白", "他的弟弟苏辙", "他的妻子"],
        correct_answer="他的弟弟苏辙",
        explanation="苏轼在中秋夜与弟弟苏辙分离，借月寄情，写下了这首千古名篇，末句《但愿人长久，千里共婵娟》表达了对亲人的深切思念。"
    ),
    dict(
        title="如梦令·常记溪亭日暮", author="李清照", dynasty="宋", sort_order=8,
        lines=["常记溪亭日暮，", "沉醉不知归路。", "兴尽晚回舟，", "误入藕花深处。"],
        translation="少女时代的一次游玩经历，欢快的回忆中带着淡淡的迷失感，词人以轻快的笔调写出了年轻时的无忧无虑。",
        analysis=[
            {"term": "日暮", "description": "黄昏时分，时间的流逝感"},
            {"term": "沉醉", "description": "不是真的醉酒，是沉浸于美景"},
            {"term": "误入", "description": "迷路的惊喜，意外的发现"},
            {"term": "藕花深处", "description": "荷花丛中，自然的包围与庇护"}
        ],
        imagery_items=[
            {"id": "lotus", "title": "藕花深处", "description": "绿意包围的惊喜",
             "image": "https://images.unsplash.com/photo-1508193638397-1c4234db14d8?auto=format&fit=crop&q=80&w=1200",
             "tags": ["荷花", "绿色", "清新"],
             "detailDescription": "荷叶层叠，荷花摇曳，小舟误入其中，构成一幅生动活泼的夏日水上风情画。"},
            {"id": "sunset_boat", "title": "溪亭归舟", "description": "黄昏中的流动",
             "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?auto=format&fit=crop&q=80&w=1200",
             "tags": ["夕阳", "小舟", "溪流"],
             "detailDescription": "夕阳余晖中，小舟悠然而归，溪水映照橙红色天空，充满诗情画意。"}
        ],
        quiz_question="词中《争渡，争渡》表达了怎样的情绪？",
        quiz_options=["紧张害怕", "欢快慌乱", "平静悠然", "悲伤难过"],
        correct_answer="欢快慌乱",
        explanation="误入荷花深处后，急着划船出来，却惊起了鸥鹭，整个场景充满了欢快的慌乱感，展现了少女天真活泼的性格。"
    ),
    dict(
        title="破阵子·为陈同甫赋壮词以寄之", author="辛弃疾", dynasty="宋", sort_order=9,
        lines=["醉里挑灯看剑，", "梦回吹角连营。", "八百里分麾下炙，", "五十弦翻塞外声。"],
        translation="醉中仍念念不忘沙场征战，梦里军营号角声声，这是一个壮志未酬的英雄在和平年代的梦与痛。",
        analysis=[
            {"term": "挑灯看剑", "description": "夜深不寐，英雄情结难忘"},
            {"term": "梦回吹角", "description": "梦境与现实的交织"},
            {"term": "连营", "description": "大规模军事场面的壮观"},
            {"term": "塞外声", "description": "边塞的雄浑与苍凉"}
        ],
        imagery_items=[
            {"id": "sword_light", "title": "挑灯看剑", "description": "英雄情怀的象征",
             "image": "https://images.unsplash.com/photo-1578328819058-b69f3a3b0f6b?auto=format&fit=crop&q=80&w=1200",
             "tags": ["灯光", "剑", "深夜"],
             "detailDescription": "昏黄的灯光映照着寒光闪闪的宝剑，是英雄迟暮却壮心不已的最真实写照。"},
            {"id": "camp", "title": "吹角连营", "description": "军旅气势的画面感",
             "image": "https://images.unsplash.com/photo-1464037866556-6812c9d1c72e?auto=format&fit=crop&q=80&w=1200",
             "tags": ["营帐", "旌旗", "晨曦"],
             "detailDescription": "晨雾中连绵的军营，号角声唤醒千军万马，壮阔的军旅场面令人热血沸腾。"}
        ],
        quiz_question="辛弃疾是哪个时代的词人？",
        quiz_options=["唐朝", "宋朝", "元朝", "明朝"],
        correct_answer="宋朝",
        explanation='辛弃疾（1140-1207）是南宋著名词人，与苏轼并称"苏辛"，以豪放词著称，一生渴望收复中原却壮志难酬。'
    ),
    dict(
        title="登高", author="杜甫", dynasty="唐", sort_order=10,
        lines=["风急天高猿啸哀，", "渚清沙白鸟飞回。", "无边落木萧萧下，", "不尽长江滚滚来。"],
        translation="秋天登高，看万木凋零，江水滚滚，诗人将个人的漂泊之感与宇宙的壮阔融合，写出了沉郁顿挫的千古悲歌。",
        analysis=[
            {"term": "风急天高", "description": "秋天肃杀的氛围营造"},
            {"term": "猿啸哀", "description": "悲凉的音效，情感铺垫"},
            {"term": "落木萧萧", "description": "生命凋零的意象"},
            {"term": "长江滚滚", "description": "时间的永恒流逝，个人的渺小"}
        ],
        imagery_items=[
            {"id": "falling_leaves", "title": "落木萧萧", "description": "生命与时间的哲思",
             "image": "https://images.unsplash.com/photo-1508739773434-c26b3d09e071?auto=format&fit=crop&q=80&w=1200",
             "tags": ["落叶", "秋天", "萧瑟"],
             "detailDescription": "漫天落叶随风飘零，在秋阳下呈现出金黄与褐红的色调，渲染出生命凋零的悲凉之美。"},
            {"id": "yangtze", "title": "长江滚滚", "description": "宏大的时间感",
             "image": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?auto=format&fit=crop&q=80&w=1200",
             "tags": ["江水", "滚滚", "壮阔"],
             "detailDescription": "长江水奔涌向前，气势磅礴，永不停歇，象征着时间的无尽流逝与宇宙的宏大。"}
        ],
        quiz_question='《登高》被称为"古今七言律第一"，它属于哪种体裁？',
        quiz_options=["绝句", "律诗", "词", "曲"],
        correct_answer="律诗",
        explanation="《登高》是一首七言律诗，共八句，严格遵守律诗的格律要求，对仗工整，被誉为古今七言律诗之冠。"
    ),
]


def seed():
    db = SessionLocal()
    try:
        existing = {p.title for p in db.query(LearningPoem.title).all()}
        added = 0
        for data in POEMS:
            if data["title"] not in existing:
                poem = LearningPoem(
                    title=data["title"],
                    author=data["author"],
                    dynasty=data.get("dynasty"),
                    sort_order=data.get("sort_order", 0),
                    lines=json.dumps(data["lines"], ensure_ascii=False),
                    translation=data.get("translation"),
                    analysis=json.dumps(data.get("analysis", []), ensure_ascii=False),
                    imagery_items=json.dumps(data.get("imagery_items", []), ensure_ascii=False),
                    quiz_question=data.get("quiz_question"),
                    quiz_options=json.dumps(data.get("quiz_options", []), ensure_ascii=False),
                    correct_answer=data.get("correct_answer"),
                    explanation=data.get("explanation"),
                )
                db.add(poem)
                added += 1
        db.commit()
        print(f"[seed_learning] 新增 {added} 首，跳过 {len(POEMS) - added} 首（已存在）")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
