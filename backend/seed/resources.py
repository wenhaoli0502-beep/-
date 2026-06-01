"""Resources 种子数据（20条）—— 幂等执行。"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models import Resource

Base.metadata.create_all(bind=engine)

RESOURCES = [
    # ── 提示词写法 ──
    dict(title="水墨留白提示词模板", category="提示词写法", level="入门", sort_order=1, is_free=True,
         icon_key="edit",
         background="linear-gradient(145deg, rgba(248,228,196,0.98), rgba(191,150,104,0.88) 45%, rgba(92,66,41,0.95))",
         tags=["水墨风", "提示词", "留白", "构图"], downloads=328, favorites=156,
         description="适用于表现空寂、清冷意境的提示词写法，包含留白与晕染控制。",
         full_description="一套专门为水墨风格设计的提示词模板，通过控制留白比例、墨色浓淡和晕染程度生成具有东方美学特质的画面。适用于表现孤独、静谧、超脱等主题。",
         content="风格：传统水墨画\n留白：60-70%\n墨色：淡墨为主，浓墨点缀\n晕染：边缘柔和，层次分明\n构图：大面积留白，主体偏于一隅\n情绪：静谧、孤寂、超脱"),
    dict(title="如何控制画面构图", category="提示词写法", level="进阶", sort_order=2, is_free=True,
         icon_key="edit",
         background="linear-gradient(170deg, rgba(255,200,150,0.95), rgba(180,130,80,0.85) 40%, rgba(60,40,30,0.95))",
         tags=["构图", "空间", "技巧", "视角"], downloads=356, favorites=223,
         description="从诗词中提取空间信息，转化为画面构图的实用技巧。",
         full_description="从诗词中提取空间信息，讲解如何转化为画面构图，包括视角选择、主体位置、留白处理等，帮助你更精准地控制生成效果。",
         content="远景：表现壮阔、辽远\n中景：表现层次、关系\n近景：表现细节、情感\n留白：营造意境、呼吸感\n主体位置：黄金分割、三分法\n视角：俯视、平视、仰视"),
    dict(title="四季意境提示词速查表", category="提示词写法", level="入门", sort_order=3, is_free=True,
         icon_key="edit",
         background="linear-gradient(145deg, rgba(200,240,200,0.95), rgba(100,180,100,0.85) 40%, rgba(30,80,30,0.96))",
         tags=["四季", "意境", "速查", "提示词"], downloads=412, favorites=287,
         description="春夏秋冬四季的核心意象与对应提示词关键词整理。",
         full_description="系统整理四季典型意象及其在提示词中的表达方式，包括色彩、植物、天气、情绪等维度，是快速构建季节性画面的必备参考。",
         content="春：桃花、柳絮、细雨、嫩绿、生机\n夏：荷花、蝉鸣、烈日、浓绿、炎热\n秋：枫叶、落叶、金黄、萧瑟、思念\n冬：白雪、枯枝、寒风、孤寂、清冷"),
    dict(title="情感词汇到视觉元素的映射", category="提示词写法", level="进阶", sort_order=4, is_free=True,
         icon_key="edit",
         background="linear-gradient(155deg, rgba(220,200,240,0.95), rgba(160,130,200,0.85) 40%, rgba(60,40,80,0.96))",
         tags=["情感", "视觉", "映射", "高级"], downloads=289, favorites=198,
         description="将诗词中的情感词汇转化为具体视觉元素的方法论。",
         full_description="深度解析如何将「愁」「喜」「壮」「幽」等情感词汇转化为色调、线条、构图等视觉语言，提升生图精准度。",
         content="愁：冷色调、低饱和度、大留白\n喜：暖色调、高饱和度、明亮光线\n壮：宏大构图、对角线、强对比\n幽：深色背景、柔光、迷离氛围"),
    # ── 诗词解读 ──
    dict(title="山水诗常见意象速查", category="诗词解读", level="进阶", sort_order=5, is_free=True,
         icon_key="book",
         background="linear-gradient(160deg, rgba(221,235,240,0.98), rgba(135,169,186,0.85) 45%, rgba(37,58,76,0.96))",
         tags=["山水", "意象", "速查", "唐诗"], downloads=245, favorites=198,
         description="整理山水诗中高频出现的意象及其视觉化要点，帮助快速构建画面。",
         full_description="整理唐宋山水诗中最常见的意象，包括山、水、云、雾、松、竹等，每个意象配有视觉化建议和提示词写法。",
         content="山：高远、稳重、青色/褐色\n水：流动、倒影、蓝色/绿色\n云：轻盈、白色、动态\n雾：朦胧、灰色、氛围感\n松：挺拔、常青、墨绿色\n竹：清雅、节节高、翠绿色"),
    dict(title="李白诗歌视觉风格指南", category="诗词解读", level="高级", sort_order=6, is_free=True,
         icon_key="book",
         background="radial-gradient(circle at 20% 20%, rgba(255,255,255,0.92), rgba(195,205,219,0.9) 35%, rgba(80,96,116,0.94))",
         tags=["李白", "豪放", "风格指南", "浪漫主义"], downloads=189, favorites=134,
         description="分析李白诗歌的视觉特征，提供针对性的创作建议。",
         full_description="李白的诗歌以豪放、飘逸著称，本指南分析其视觉元素，包括色彩偏好、构图特点、意象选择等，帮助你精准复现太白风格。",
         content="色彩：偏爱明亮、对比强烈的色调\n构图：大开大合，气势磅礴\n意象：酒、月、剑、山水\n风格：浪漫主义，想象力丰富\n情绪：豪放、洒脱、不羁"),
    dict(title="杜甫沉郁顿挫风格解析", category="诗词解读", level="高级", sort_order=7, is_free=True,
         icon_key="book",
         background="linear-gradient(160deg, rgba(200,180,150,0.95), rgba(140,110,80,0.85) 40%, rgba(50,35,20,0.96))",
         tags=["杜甫", "沉郁", "现实主义", "风格"], downloads=167, favorites=112,
         description="解析杜甫诗歌的沉郁顿挫风格及其视觉化表达方式。",
         full_description="杜甫诗歌以沉郁顿挫著称，通过对其代表作的分析，总结出视觉化时的色调、构图和氛围营造方法。",
         content="色调：深沉、厚重、低饱和\n构图：对比强烈，张力明显\n氛围：悲凉、苍劲、历史感\n意象：落叶、孤舟、战火、离乱\n情绪：忧国忧民，沧桑感"),
    dict(title="宋词婉约派意境图解", category="诗词解读", level="进阶", sort_order=8, is_free=True,
         icon_key="book",
         background="radial-gradient(circle at center, rgba(240,220,240,0.95), rgba(180,150,200,0.85) 40%, rgba(70,40,80,0.96))",
         tags=["宋词", "婉约", "李清照", "意境"], downloads=231, favorites=178,
         description="宋词婉约派的核心意境与视觉化技巧，以李清照为主要案例。",
         full_description="婉约派词人以细腻的情感和精致的意象著称，本指南以李清照为核心，解析婉约风格的视觉化要素。",
         content="色调：淡雅、柔和、偏冷\n构图：精巧，注重细节\n意象：帘、镜、花、月、泪\n氛围：幽怨、细腻、柔美\n技巧：以小见大，情景交融"),
    # ── 模型理解 ──
    dict(title="色彩情绪对照表", category="模型理解", level="入门", sort_order=9, is_free=True,
         icon_key="model",
         background="linear-gradient(145deg, rgba(241,236,200,0.98), rgba(186,212,175,0.9) 48%, rgba(95,133,98,0.98))",
         tags=["色彩", "情绪", "视觉化", "基础"], downloads=412, favorites=267,
         description="不同色调在古诗视觉化中的情绪暗示与使用建议。",
         full_description="色彩是视觉化诗词的重要元素，详细列出各种颜色在古诗词中的象征意义和情绪暗示，帮助精准控制画面情感。",
         content="青色：宁静、深远、忧郁\n白色：纯洁、空寂、清冷\n红色：热情、喜庆、危险\n黄色：温暖、光明、皇家\n黑色：庄重、神秘、深沉\n绿色：生机、希望、清新"),
    dict(title="Stable Diffusion 古风模型选择指南", category="模型理解", level="进阶", sort_order=10, is_free=True,
         icon_key="model",
         background="linear-gradient(155deg, rgba(200,190,220,0.95), rgba(140,120,180,0.85) 40%, rgba(50,40,70,0.96))",
         tags=["SD", "模型", "国风3", "墨心", "推荐"], downloads=534, favorites=389,
         description="主流古风 Stable Diffusion 模型对比与使用建议。",
         full_description="系统对比国风3、墨心、2.5D国风等主流古风 SD 模型的风格特点、适用场景和参数建议，帮助选择最合适的模型。",
         content="国风3（GuoFeng3）：通用古典美学，人物与山水均衡\n墨心（Moxin）：水墨风格专用，笔触感强\n2.5D国风：写实与绘画风格融合\n\n参数建议：\nCFG Scale: 7-9\nSteps: 30-50\nSampler: DPM++ 2M Karras"),
    dict(title="ControlNet Scribble 草图生图技巧", category="模型理解", level="高级", sort_order=11, is_free=True,
         icon_key="model",
         background="linear-gradient(150deg, rgba(180,220,240,0.95), rgba(100,160,200,0.85) 40%, rgba(20,60,90,0.96))",
         tags=["ControlNet", "草图", "技巧", "高级"], downloads=298, favorites=201,
         description="使用 ControlNet Scribble 将手绘草图精确转化为古风画作的完整指南。",
         full_description="详细讲解 ControlNet Scribble 的工作原理、草图预处理方法、权重调节技巧，以及与不同古风模型的最佳搭配方案。",
         content="草图准备：线条清晰，减少杂点\n预处理：推荐使用 scribble_hed 模式\nControlNet权重：0.8-1.0\nGuidance End: 0.8-0.9\n\n注意：草图越简洁，生成结果越精准"),
    # ── 工具推荐 ──
    dict(title="SD WebUI Forge 安装配置指南", category="工具推荐", level="入门", sort_order=12, is_free=True,
         icon_key="tool",
         background="linear-gradient(145deg, rgba(220,240,220,0.95), rgba(140,200,140,0.85) 40%, rgba(40,80,40,0.96))",
         tags=["SD WebUI", "安装", "配置", "Forge"], downloads=678, favorites=423,
         description="从零开始安装配置 Stable Diffusion WebUI Forge 的完整步骤。",
         full_description="详细的 SD WebUI Forge 安装教程，包括环境准备、模型下载、基础配置和常见问题解决方案，适合零基础用户。",
         content="1. 安装 Python 3.10 和 Git\n2. 克隆 SD WebUI Forge 仓库\n3. 运行 webui.bat 自动安装依赖\n4. 下载古风模型放入 models/Stable-diffusion\n5. 启动命令：webui.bat --api\n\n常见问题：VRAM不足时添加 --medvram 参数"),
    dict(title="ComfyUI 古风工作流模板", category="工具推荐", level="进阶", sort_order=13, is_free=True,
         icon_key="tool",
         background="linear-gradient(155deg, rgba(240,220,180,0.95), rgba(200,160,100,0.85) 40%, rgba(70,50,20,0.96))",
         tags=["ComfyUI", "工作流", "模板", "进阶"], downloads=345, favorites=256,
         description="专为古风诗词图像生成优化的 ComfyUI 节点工作流模板。",
         full_description="提供经过优化的 ComfyUI 工作流 JSON 文件，包含文生图、图生图和 ControlNet Scribble 三个完整流程。",
         content="工作流包含：\n- 文生图基础流程（txt2img）\n- ControlNet 草图控制流程\n- 图生图风格迁移流程\n\n推荐搭配：国风3模型 + DPM++ 2M Karras"),
    dict(title="Photoshop 古风后期处理技巧", category="工具推荐", level="进阶", sort_order=14, is_free=True,
         icon_key="tool",
         background="linear-gradient(160deg, rgba(220,200,180,0.95), rgba(160,130,100,0.85) 40%, rgba(60,40,20,0.96))",
         tags=["Photoshop", "后期", "调色", "水墨"], downloads=289, favorites=167,
         description="AI 生图后用 PS 增强古风质感的实用后期处理方法。",
         full_description="系统讲解如何用 Photoshop 对 AI 生成的古风图像进行后期优化，包括色调调整、纹理叠加、水墨质感增强等技巧。",
         content="基础调色：降低饱和度，增加暗角\n水墨质感：叠加纸张纹理图层\n色调统一：使用色相/饱和度统一色调\n整体氛围：添加云雾效果，柔化边缘\n输出：导出为 PNG，保留透明通道"),
    # ── 社区讨论 ──
    dict(title="社区精选作品赏析", category="社区讨论", level="全部", sort_order=15, is_free=True,
         icon_key="chat",
         background="radial-gradient(circle at center, rgba(255,200,200,0.9), rgba(200,100,100,0.8) 40%, rgba(80,40,40,0.95))",
         tags=["社区", "赏析", "精选", "案例"], downloads=567, favorites=389,
         description="社区用户投票选出的优秀AI诗词画作赏析与创作思路。",
         full_description="收集社区用户投票选出的优秀作品，每幅作品配有创作思路、提示词分享和技巧解析，是学习优秀实践的最好方式。",
         content="《静夜思》·月色水墨\n提示词：bed moon light, Chinese ink painting, misty\n技巧：大面积留白，冷色调\n\n《江雪》·极简孤独\n提示词：lone fisherman, snow, minimalist\n技巧：前景虚化，主体居中"),
    dict(title="新手最常见的十个错误", category="社区讨论", level="入门", sort_order=16, is_free=True,
         icon_key="chat",
         background="linear-gradient(145deg, rgba(255,220,180,0.95), rgba(200,150,80,0.85) 40%, rgba(80,50,20,0.96))",
         tags=["新手", "错误", "经验", "避坑"], downloads=892, favorites=567,
         description="社区总结的生成古风图像时新手最容易踩的坑及解决方案。",
         full_description="根据社区反馈整理的十个高频问题，包括提示词冲突、参数设置不当、模型选择错误等，每个问题都有详细的解决方案。",
         content="1. 提示词中中英文混用导致理解混乱\n2. CFG值过高导致图像失真\n3. 步数不足导致细节粗糙\n4. 未安装古风专用模型\n5. 草图太复杂ControlNet无法识别\n\n（共10个问题，点击查看完整内容）"),
    dict(title="古风生图参数速查卡", category="社区讨论", level="入门", sort_order=17, is_free=True,
         icon_key="chat",
         background="linear-gradient(150deg, rgba(240,230,200,0.95), rgba(190,170,120,0.85) 40%, rgba(70,55,30,0.96))",
         tags=["参数", "速查", "收藏", "入门"], downloads=1023, favorites=678,
         description="一张卡搞定古风生图的所有关键参数设置，适合收藏备用。",
         full_description="汇总了生成高质量古风图像的所有关键参数，按质量等级给出推荐值，适合打印出来放在桌边随时查阅。",
         content="快速预览：Steps 15, CFG 7.0, Sampler: Euler a\n平衡质量：Steps 30, CFG 7.5, Sampler: DPM++ 2M Karras\n极致质量：Steps 50, CFG 8.5, Sampler: DPM++ 2M Karras\n\n分辨率：推荐 768×768 或 1024×1024"),
    dict(title="从零到作品：完整创作流程", category="社区讨论", level="入门", sort_order=18, is_free=True,
         icon_key="chat",
         background="linear-gradient(155deg, rgba(200,230,220,0.95), rgba(120,180,160,0.85) 40%, rgba(30,70,60,0.96))",
         tags=["流程", "入门", "完整", "教程"], downloads=756, favorites=445,
         description="从选诗、分析意象到生成图像的完整创作流程教程。",
         full_description="手把手教你从一首古诗出发，分析意象、构建提示词、选择参数、生成并优化，最终完成一幅满意的古风画作。",
         content="Step 1：选诗——挑选意象鲜明的诗句\nStep 2：分析——识别核心意象（山/水/人/物）\nStep 3：提示词——中文意象转英文关键词\nStep 4：风格——选择水墨/工笔/现代/抽象\nStep 5：生成——调节参数，多次尝试\nStep 6：优化——后期微调，保存满意版本"),
    dict(title="常用古风英文提示词词库", category="提示词写法", level="入门", sort_order=19, is_free=True,
         icon_key="edit",
         background="linear-gradient(145deg, rgba(248,235,210,0.98), rgba(200,170,120,0.88) 45%, rgba(80,55,30,0.95))",
         tags=["词库", "中英对照", "提示词", "收藏"], downloads=1245, favorites=834,
         description="200+ 古风场景、意象、风格的中英文对照提示词词库。",
         full_description="收录200余个常用古风相关提示词，按场景（山水/人物/器物）和风格（水墨/工笔/写意）分类，附带使用说明和搭配建议。",
         content="山水类：\n山 mountain/peaks | 水 water/river\n云 clouds/mist | 雾 fog/haze\n\n人物类：\n仕女 ancient beauty | 文人 scholar\n武士 warrior | 道士 Taoist monk\n\n风格类：\n水墨 ink wash painting\n工笔 gongbi/meticulous\n写意 xieyi/freehand"),
    dict(title="古风画面负向提示词大全", category="提示词写法", level="进阶", sort_order=20, is_free=True,
         icon_key="edit",
         background="linear-gradient(160deg, rgba(220,210,230,0.95), rgba(160,140,180,0.85) 40%, rgba(55,40,65,0.96))",
         tags=["负向提示词", "质量", "避免", "进阶"], downloads=678, favorites=423,
         description="防止生成现代感、卡通感、低质量画面的负向提示词完整列表。",
         full_description="系统整理应对各种不理想生成结果的负向提示词，包括防现代感、防卡通化、防低质量等多个维度，可按需组合使用。",
         content="通用负向：low quality, worst quality, blurry, bad anatomy\n防现代感：modern, western, contemporary, photorealistic\n防卡通：cartoon, anime, 3d render, comic\n防低质量：jpeg artifacts, watermark, signature, text\n防失真：disfigured, deformed, extra limbs"),
]


def seed():
    db = SessionLocal()
    try:
        existing = {r.title for r in db.query(Resource.title).all()}
        added = 0
        for data in RESOURCES:
            if data["title"] not in existing:
                tags = data.pop("tags", [])
                resource = Resource(
                    **data,
                    tags=json.dumps(tags, ensure_ascii=False)
                )
                db.add(resource)
                added += 1
            else:
                data.pop("tags", None)
        db.commit()
        print(f"[seed_resources] 新增 {added} 条，跳过 {len(RESOURCES) - added} 条（已存在）")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
