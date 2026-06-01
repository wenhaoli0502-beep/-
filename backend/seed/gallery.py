"""Gallery 诗词种子数据（24首）—— 幂等执行，已存在则跳过。"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models import GalleryPoem

Base.metadata.create_all(bind=engine)

POEMS = [
    # ── 水墨风 (ink) ──
    dict(title="静夜思", author="李白", content="床前明月光，疑是地上霜。", style="ink", mood="思乡",
         description="以室内月色和含蓄的思乡情绪为主体，整体气氛宁静克制。通过窗前明月的意象，表达诗人对故乡的深切思念。",
         curator="月色档案", year="唐", accent="rgba(212,165,116,0.35)",
         background="radial-gradient(circle at top, rgba(246,226,197,0.95), rgba(79,70,65,0.18) 40%, rgba(23,23,23,0.92) 100%)"),
    dict(title="相思", author="王维", content="红豆生南国，春来发几枝。", style="ink", mood="婉约",
         description="以红豆为意象表达深深思念之情。画面以红豆为主体，背景是南国春景，含蓄而深沉地寄托绵绵情思。",
         curator="红豆诗社", year="唐", accent="rgba(180,80,80,0.35)",
         background="radial-gradient(circle at center, rgba(255,200,200,0.9), rgba(200,100,100,0.8) 40%, rgba(80,40,40,0.95))"),
    dict(title="枫桥夜泊", author="张继", content="月落乌啼霜满天，江枫渔火对愁眠。", style="ink", mood="孤寂",
         description="以夜色、霜气、渔火构成层次丰富的夜景，冷暖对比中透出羁旅愁绪，静中有动，情景交融。",
         curator="夜泊画室", year="唐", accent="rgba(150,160,180,0.4)",
         background="radial-gradient(circle at 30% 70%, rgba(20,30,50,0.95), rgba(60,80,110,0.85) 40%, rgba(180,160,130,0.9))"),
    dict(title="鸟鸣涧", author="王维", content="人闲桂花落，夜静春山空。", style="ink", mood="闲适",
         description="描绘春夜山涧的静谧景象，桂花飘落、鸟儿啼鸣，以动衬静，表现诗人内心的闲适与宁静。",
         curator="空山诗语", year="唐", accent="rgba(150,200,150,0.4)",
         background="radial-gradient(circle at top, rgba(200,240,200,0.9), rgba(100,180,100,0.7) 35%, rgba(30,60,30,0.95))"),
    dict(title="江雪", author="柳宗元", content="孤舟蓑笠翁，独钓寒江雪。", style="ink", mood="孤寂",
         description="用大量留白、冷色和单人主体，构建出寒意与孤独并存的空间。渔翁独钓的画面蕴含着诗人仕途失意的落寞与不甘。",
         curator="寒意工坊", year="唐", accent="rgba(160,172,187,0.4)",
         background="radial-gradient(circle at 20% 20%, rgba(255,255,255,0.92), rgba(195,205,219,0.9) 35%, rgba(80,96,116,0.94) 100%)"),
    dict(title="春晓", author="孟浩然", content="春眠不觉晓，处处闻啼鸟。", style="ink", mood="清新",
         description="画面以鸟鸣、晨雾和花影来表达春晓的流动感，捕捉春天清晨的生机与活力。",
         curator="春序实验室", year="唐", accent="rgba(140,172,119,0.35)",
         background="linear-gradient(145deg, rgba(241,236,200,0.98), rgba(186,212,175,0.9) 48%, rgba(95,133,98,0.98))"),
    # ── 古典长卷 (classical) ──
    dict(title="望庐山瀑布", author="李白", content="飞流直下三千尺，疑是银河落九天。", style="classical", mood="壮阔",
         description="强化瀑布垂落与云雾层叠，突出山体纵深与大开大合的气势，以壮观的瀑布景象展现诗人豪迈的情怀。",
         curator="云岚工作室", year="唐", accent="rgba(123,173,201,0.35)",
         background="linear-gradient(160deg, rgba(221,235,240,0.98), rgba(135,169,186,0.85) 45%, rgba(37,58,76,0.96))"),
    dict(title="登鹳雀楼", author="王之涣", content="白日依山尽，黄河入海流。", style="classical", mood="壮阔",
         description="以壮阔的日落景象和黄河奔流的画面，展现诗人登高望远的胸襟与豪情。",
         curator="山河画廊", year="唐", accent="rgba(212,165,116,0.4)",
         background="linear-gradient(170deg, rgba(255,200,150,0.95), rgba(180,130,80,0.85) 40%, rgba(60,40,30,0.95))"),
    dict(title="春江花月夜", author="张若虚", content="春江潮水连海平，海上明月共潮生。", style="classical", mood="壮阔",
         description="春江、明月、潮水三景交融，画面浩渺开阔，月光倒映水面，呈现出宏大而柔美的意境。",
         curator="江月诗集", year="唐", accent="rgba(180,200,220,0.4)",
         background="linear-gradient(160deg, rgba(200,220,240,0.95), rgba(100,140,180,0.85) 45%, rgba(20,40,80,0.96))"),
    dict(title="凉州词", author="王翰", content="葡萄美酒夜光杯，欲饮琵琶马上催。", style="classical", mood="豪放",
         description="琵琶声、夜光杯、葡萄酒，色彩鲜艳浓烈，营造出边塞军营中慷慨悲歌的独特氛围。",
         curator="边塞酒宴", year="唐", accent="rgba(180,80,60,0.4)",
         background="linear-gradient(145deg, rgba(240,180,140,0.95), rgba(180,80,60,0.85) 40%, rgba(60,20,20,0.96))"),
    dict(title="水调歌头", author="苏轼", content="但愿人长久，千里共婵娟。", style="classical", mood="婉约",
         description="月圆之夜，望月思人，画面以皎洁明月为中心，周围云气流动，远山朦胧，寄托对亲人的深切思念。",
         curator="婵娟诗社", year="宋", accent="rgba(200,180,220,0.4)",
         background="radial-gradient(circle at center, rgba(240,235,255,0.95), rgba(180,160,220,0.85) 40%, rgba(60,40,80,0.95))"),
    dict(title="念奴娇·赤壁怀古", author="苏轼", content="大江东去，浪淘尽，千古风流人物。", style="classical", mood="壮阔",
         description="滚滚大江奔腾向东，浪花翻涌，赤壁江岸乱石嶙峋，豪迈之气与历史沧桑感扑面而来。",
         curator="赤壁画院", year="宋", accent="rgba(150,100,50,0.4)",
         background="linear-gradient(155deg, rgba(220,180,130,0.95), rgba(150,100,50,0.85) 40%, rgba(40,25,10,0.96))"),
    # ── 现代拼贴 (modern) ──
    dict(title="出塞", author="王昌龄", content="秦时明月汉时关，万里长征人未还。", style="modern", mood="悲愤",
         description="以苍凉的边塞景象表达对戍边将士的同情和对和平的渴望，古今交错的历史感跃然画面。",
         curator="边塞诗廊", year="唐", accent="rgba(180,160,140,0.4)",
         background="linear-gradient(155deg, rgba(200,180,160,0.95), rgba(140,120,100,0.85) 45%, rgba(60,50,40,0.96))"),
    dict(title="题西林壁", author="苏轼", content="不识庐山真面目，只缘身在此山中。", style="modern", mood="闲适",
         description="从多角度观察庐山，画面采用重叠透视构图，展现山体的多变姿态，暗含认识论的哲学意蕴。",
         curator="观山工作室", year="宋", accent="rgba(100,150,120,0.4)",
         background="linear-gradient(150deg, rgba(180,220,200,0.95), rgba(100,150,120,0.85) 40%, rgba(30,60,40,0.96))"),
    dict(title="游山西村", author="陆游", content="山重水复疑无路，柳暗花明又一村。", style="modern", mood="清新",
         description="山路迂回、柳绿花红，画面充满生机与希望，于峰回路转处展现豁然开朗的意外之喜。",
         curator="山村诗路", year="宋", accent="rgba(120,180,100,0.4)",
         background="linear-gradient(145deg, rgba(200,240,180,0.95), rgba(120,180,100,0.85) 40%, rgba(40,80,30,0.96))"),
    dict(title="破阵子", author="辛弃疾", content="醉里挑灯看剑，梦回吹角连营。", style="modern", mood="豪放",
         description="灯光与刀剑的光泽交映，军营晨号响彻画面，壮志未酬的豪情与悲凉在现代构图中激荡。",
         curator="剑影诗馆", year="宋", accent="rgba(160,120,60,0.4)",
         background="linear-gradient(160deg, rgba(220,180,100,0.95), rgba(160,100,40,0.85) 40%, rgba(40,20,10,0.96))"),
    dict(title="青玉案·元夕", author="辛弃疾", content="众里寻他千百度，蓦然回首，那人却在灯火阑珊处。", style="modern", mood="婉约",
         description="元宵灯会的热闹繁华与孤独等待的身影形成对比，灯火阑珊处那抹孤影成为画面的情感核心。",
         curator="灯火画廊", year="宋", accent="rgba(200,150,80,0.4)",
         background="radial-gradient(circle at 70% 70%, rgba(255,200,100,0.9), rgba(200,140,60,0.8) 40%, rgba(40,20,10,0.95))"),
    dict(title="接天莲叶", author="杨万里", content="接天莲叶无穷碧，映日荷花别样红。", style="modern", mood="清新",
         description="碧绿莲叶铺满水面直至天际，红艳荷花在阳光下分外鲜亮，色彩对比强烈，画面充满生命力。",
         curator="荷塘色彩", year="宋", accent="rgba(80,160,100,0.4)",
         background="linear-gradient(145deg, rgba(150,220,160,0.95), rgba(80,160,100,0.85) 40%, rgba(20,80,40,0.96))"),
    # ── 氛围抽象 (abstract) ──
    dict(title="大漠孤烟直", author="王维", content="大漠孤烟直，长河落日圆。", style="abstract", mood="壮阔",
         description="大漠的辽阔与孤烟的笔直形成强烈的几何张力，落日的圆与长河的横线构成极简而壮美的抽象构图。",
         curator="大漠画意", year="唐", accent="rgba(220,160,80,0.4)",
         background="linear-gradient(180deg, rgba(255,180,80,0.95), rgba(220,140,60,0.85) 40%, rgba(80,40,20,0.96))"),
    dict(title="登高", author="杜甫", content="无边落木萧萧下，不尽长江滚滚来。", style="abstract", mood="悲愤",
         description="落叶与江水的双重流动感构成层叠的抽象意象，萧瑟秋意与奔腾水势共同呈现诗人的壮志悲怀。",
         curator="秋声画室", year="唐", accent="rgba(150,120,80,0.4)",
         background="linear-gradient(160deg, rgba(200,170,120,0.95), rgba(140,100,60,0.85) 45%, rgba(40,25,10,0.96))"),
    dict(title="将进酒", author="李白", content="君不见黄河之水天上来，奔流到海不复回。", style="abstract", mood="豪放",
         description="黄河从天而降，奔涌入海，以抽象的流动线条和渐变色调呈现宏大的宇宙时间感与诗人的豪迈洒脱。",
         curator="豪情诗酒", year="唐", accent="rgba(180,130,60,0.4)",
         background="linear-gradient(170deg, rgba(240,200,120,0.95), rgba(180,120,40,0.85) 40%, rgba(60,30,10,0.96))"),
    dict(title="声声慢", author="李清照", content="寻寻觅觅，冷冷清清，凄凄惨惨戚戚。", style="abstract", mood="孤寂",
         description="叠字构成的语言节奏化为画面中反复出现的柔和形态，冷灰色调与流动的雾气传递出无尽的愁绪与孤寂。",
         curator="愁绪诗社", year="宋", accent="rgba(160,160,180,0.4)",
         background="radial-gradient(circle at center, rgba(220,220,240,0.95), rgba(160,160,190,0.85) 40%, rgba(60,60,80,0.96))"),
    dict(title="如梦令", author="李清照", content="争渡，争渡，惊起一滩鸥鹭。", style="abstract", mood="清新",
         description="荷塘深处，小舟争渡，鸥鹭惊飞，动感与静美交织，以流动的抽象线条捕捉那一刹那的生动与惊喜。",
         curator="荷塘意境", year="宋", accent="rgba(100,160,180,0.4)",
         background="linear-gradient(145deg, rgba(180,220,240,0.95), rgba(100,160,190,0.85) 40%, rgba(20,60,80,0.96))"),
    dict(title="钗头凤", author="陆游", content="东风恶，欢情薄，一怀愁绪，几年离索。", style="abstract", mood="孤寂",
         description="东风卷落花，离愁如薄纸，画面以冷暖色调的撕裂感表达难以言说的遗憾与惆怅。",
         curator="离索画苑", year="宋", accent="rgba(180,140,160,0.4)",
         background="radial-gradient(circle at 30% 30%, rgba(240,210,220,0.95), rgba(180,130,150,0.85) 40%, rgba(60,30,40,0.96))"),
]


def seed():
    db = SessionLocal()
    try:
        existing = {(p.title, p.author) for p in db.query(GalleryPoem.title, GalleryPoem.author).all()}
        added = 0
        for data in POEMS:
            key = (data["title"], data["author"])
            if key not in existing:
                db.add(GalleryPoem(**data))
                added += 1
        db.commit()
        print(f"[seed_gallery] 新增 {added} 首，跳过 {len(POEMS) - added} 首（已存在）")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
