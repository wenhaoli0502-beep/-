from database import engine, SessionLocal, Base
from models import GalleryPoem, User, Artwork, Comment, Like, Favorite, HistoryRecord
import json

def init_database():
    print("创建数据库表...")
    # 创建所有表（包括 HistoryRecord）
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")
    
    db = SessionLocal()
    try:
        print("检查是否已有演示数据...")
        if db.query(GalleryPoem).count() == 0:
            print("添加演示数据...")
            add_demo_data(db)
            print("演示数据添加完成！")
        else:
            print("演示数据已存在，跳过添加。")
    finally:
        db.close()

def add_demo_data(db):
    demo_poems = [
        {
            "title": "静夜思",
            "author": "李白",
            "content": "床前明月光，疑是地上霜。",
            "description": "以室内月色和含蓄的思乡情绪为主体，整体气氛宁静克制。通过窗前明月的意象，表达诗人对故乡的深切思念。月光如霜般清冷，营造出静谧而略带忧伤的夜晚氛围。",
            "style": "ink",
            "mood": "思乡",
            "curator": "月色档案",
            "year": "2026 渲染",
            "accent": "rgba(212, 165, 116, 0.45)",
            "background": "radial-gradient(circle at top, rgba(246, 226, 197, 0.95), rgba(79, 70, 65, 0.18) 40%, rgba(23, 23, 23, 0.92) 100%)",
            "tags": ["月夜", "思乡", "静谧"],
            "likes": 328,
            "collects": 156
        },
        {
            "title": "望庐山瀑布",
            "author": "李白",
            "content": "飞流直下三千尺，疑是银河落九天。",
            "description": "强化瀑布垂落与云雾层叠，突出山体纵深与大开大合的气势。以壮观的瀑布景象展现诗人豪迈的情怀，运用夸张手法将自然景观与天上银河相连。",
            "style": "classical",
            "mood": "壮阔",
            "curator": "云岚工作室",
            "year": "2026 渲染",
            "accent": "rgba(123, 173, 201, 0.38)",
            "background": "linear-gradient(160deg, rgba(221, 235, 240, 0.98), rgba(135, 169, 186, 0.85) 45%, rgba(37, 58, 76, 0.96))",
            "tags": ["瀑布", "山水", "豪迈"],
            "likes": 512,
            "collects": 243
        },
        {
            "title": "春晓",
            "author": "孟浩然",
            "content": "春眠不觉晓，处处闻啼鸟。",
            "description": "画面更轻、更新，以鸟鸣、晨雾和花影来表达春晓的流动感。捕捉春天清晨的生机与活力，通过听觉意象（鸟鸣）与视觉意象（落花）的结合，展现春日的美好与短暂。",
            "style": "modern",
            "mood": "清新",
            "curator": "春序实验室",
            "year": "2026 渲染",
            "accent": "rgba(140, 172, 119, 0.35)",
            "background": "linear-gradient(145deg, rgba(241, 236, 200, 0.98), rgba(186, 212, 175, 0.9) 48%, rgba(95, 133, 98, 0.98))",
            "tags": ["春天", "清晨", "生机"],
            "likes": 287,
            "collects": 198
        },
        {
            "title": "江雪",
            "author": "柳宗元",
            "content": "孤舟蓑笠翁，独钓寒江雪。",
            "description": "用大量留白、冷色和单人主体，构建出寒意与孤独并存的空间。画面呈现出一种超然物外的孤独感，渔翁独钓的画面蕴含着诗人仕途失意的落寞与不甘。",
            "style": "abstract",
            "mood": "孤寂",
            "curator": "寒意工坊",
            "year": "2026 渲染",
            "accent": "rgba(160, 172, 187, 0.42)",
            "background": "radial-gradient(circle at 20% 20%, rgba(255, 255, 255, 0.92), rgba(195, 205, 219, 0.9) 35%, rgba(80, 96, 116, 0.94) 100%)",
            "tags": ["雪景", "孤独", "超然"],
            "likes": 445,
            "collects": 221
        },
        {
            "title": "登鹳雀楼",
            "author": "王之涣",
            "content": "白日依山尽，黄河入海流。",
            "description": "以壮阔的日落景象和黄河奔流的画面，展现诗人登高望远的胸襟。夕阳西下、黄河东流的景象，寓意时光流逝与宇宙无穷，反衬出人生的短暂与渺小。",
            "style": "classical",
            "mood": "壮阔",
            "curator": "山河画廊",
            "year": "2026 渲染",
            "accent": "rgba(212, 165, 116, 0.4)",
            "background": "linear-gradient(170deg, rgba(255, 200, 150, 0.95), rgba(180, 130, 80, 0.85) 40%, rgba(60, 40, 30, 0.95))",
            "tags": ["日落", "黄河", "登高"],
            "likes": 398,
            "collects": 187
        },
        {
            "title": "相思",
            "author": "王维",
            "content": "红豆生南国，春来发几枝。",
            "description": "以红豆为意象，表达深深的思念之情。画面以红豆为主体，背景是南国春景，通过小小的红豆寄托绵绵的情思，含蓄而深沉。",
            "style": "ink",
            "mood": "婉约",
            "curator": "红豆诗社",
            "year": "2026 渲染",
            "accent": "rgba(180, 80, 80, 0.35)",
            "background": "radial-gradient(circle at center, rgba(255, 200, 200, 0.9), rgba(200, 100, 100, 0.8) 40%, rgba(80, 40, 40, 0.95))",
            "tags": ["红豆", "相思", "爱情"],
            "likes": 356,
            "collects": 234
        },
        {
            "title": "鸟鸣涧",
            "author": "王维",
            "content": "人闲桂花落，夜静春山空。",
            "description": "描绘春夜山涧的静谧景象，桂花飘落、鸟儿啼鸣，以动衬静，表现诗人内心的闲适与宁静。画面以夜色中的山林为主体，点缀桂花与飞鸟。",
            "style": "abstract",
            "mood": "闲适",
            "curator": "空山诗语",
            "year": "2026 渲染",
            "accent": "rgba(150, 200, 150, 0.4)",
            "background": "radial-gradient(circle at top, rgba(200, 240, 200, 0.9), rgba(100, 180, 100, 0.7) 35%, rgba(30, 60, 30, 0.95))",
            "tags": ["春夜", "山林", "静谧"],
            "likes": 289,
            "collects": 167
        },
        {
            "title": "出塞",
            "author": "王昌龄",
            "content": "秦时明月汉时关，万里长征人未还。",
            "description": "以苍凉的边塞景象，表达对戍边将士的同情和对和平的渴望。画面以古关、明月、荒漠为主体，营造出雄浑悲壮的氛围。",
            "style": "modern",
            "mood": "悲愤",
            "curator": "边塞诗廊",
            "year": "2026 渲染",
            "accent": "rgba(180, 160, 140, 0.4)",
            "background": "linear-gradient(155deg, rgba(200, 180, 160, 0.95), rgba(140, 120, 100, 0.85) 45%, rgba(60, 50, 40, 0.96))",
            "tags": ["边塞", "明月", "战争"],
            "likes": 423,
            "collects": 198
        }
    ]
    
    for poem_data in demo_poems:
        # 将 tags 数组转换为 JSON 字符串
        if "tags" in poem_data and isinstance(poem_data["tags"], list):
            poem_data["tags"] = json.dumps(poem_data["tags"], ensure_ascii=False)
        poem = GalleryPoem(**poem_data)
        db.add(poem)
    
    db.commit()

if __name__ == "__main__":
    init_database()
