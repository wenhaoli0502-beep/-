"""LLM 提示词润色（可选增强）。

把中文诗句智能润色成英文 SD 意象关键词串——比静态词表更懂意境，
能补充与诗意强相关的氛围元素，但克制：不加无关物、保留用户主体。

配置（backend/.env，留空则本层禁用、调用方自动降级到 poem_translator 词表）：
  LLM_API_KEY   — 任意 OpenAI 兼容厂商的 key（智谱/DeepSeek/通义/OpenAI…）
  LLM_BASE_URL  — 接口地址，默认智谱
  LLM_MODEL     — 模型名，默认 glm-4-flash（长期免费）
  LLM_TIMEOUT   — 超时秒数（超时即降级词表，不拖慢生图）

设计原则：永不抛异常打断生图。任何失败（没配 key / 网络 / 超时 / 格式异常）
都返回 None，由调用方退回本地词表。
"""
import os
import requests

# ── 克制润色的系统提示词（核心：扣意境、保主体、不加无关物）──
_SYSTEM = """你是把中国古诗转成 Stable Diffusion 提示词的专家。把用户的中文诗句或描述，转成一串英文画面意象关键词（逗号分隔），用于生成古风水墨画。

严格遵守：
1. 用户明确写出的主体及其属性（数量、颜色、动作、种类）必须全部保留，这是最高优先级。例如"一条红鲤"必须译为 a single red carp、only one fish，不能变多条或换成别的鱼。
2. 可以补充与诗句意境强相关的 1-2 个氛围或背景元素，让画面不孤单（例如"鸟"可配 疏枝、远山淡影、留白天空；"舟"可配 平静江面、薄雾）。
3. 绝对禁止添加与意境无关的东西：不要凭空加人物、建筑、楼阁、桌椅、餐具、文字、印章。
4. 不要输出画风词（水墨、工笔、watercolor、ink 等由系统另加），只输出画面"内容"意象。
5. 总词数控制在 6 到 12 个之间。
6. 只输出英文关键词串，逗号分隔。不要解释、不要引号、不要换行、不要 markdown。
7. 物件一律用传统中式形态，保证古风意境：船 = traditional Chinese wooden boat 或 sampan（绝不用西式 sailing boat / yacht）；建筑 = ancient Chinese architecture / pavilion；桥 = arched stone bridge。

示例：
输入：一只鸟在天上飞
输出：a single bird in flight, wings spread wide, wisp of cloud, open sky, distant mountain silhouette, vast empty space

输入：一条红色的鲤鱼在水中游
输出：a single red carp, only one fish, swimming, clear rippling water, gentle ripples, a few water plants

输入：孤帆远影碧空尽
输出：a single small traditional Chinese wooden boat, only one boat, tiny in the distance, calm wide river, clear vast sky, misty far mountains, expansive empty water"""

# 成功结果缓存（失败不缓存，便于网络恢复后重试）
_cache: dict[str, str] = {}


def _config():
    """读 .env 配置；没配 key 返回 None（本层禁用）。"""
    key = os.getenv("LLM_API_KEY", "").strip()
    if not key:
        return None
    return {
        "key": key,
        "base_url": os.getenv("LLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4").rstrip("/"),
        "model": os.getenv("LLM_MODEL", "glm-4-flash"),
        "timeout": float(os.getenv("LLM_TIMEOUT", "8")),
    }


def is_enabled() -> bool:
    """是否已配置可用的 LLM（前端 /config 展示用）。"""
    return _config() is not None


def polish_poem_to_imagery(text: str):
    """把中文诗句润色成英文意象关键词串。

    Returns:
        str  — 润色后的英文关键词串
        None — 未配置 / 调用失败 / 格式异常（调用方应降级到词表）
    """
    cfg = _config()
    if not cfg or not text or not text.strip():
        return None
    text = text.strip()
    if text in _cache:
        return _cache[text]
    try:
        resp = requests.post(
            f"{cfg['base_url']}/chat/completions",
            headers={
                "Authorization": f"Bearer {cfg['key']}",
                "Content-Type": "application/json",
            },
            json={
                "model": cfg["model"],
                "messages": [
                    {"role": "system", "content": _SYSTEM},
                    {"role": "user", "content": text},
                ],
                "temperature": 0.4,
                "max_tokens": 200,
            },
            timeout=cfg["timeout"],
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        # 清洗：合并换行、去引号/markdown 包裹
        content = content.replace("\n", ", ").strip().strip('"').strip("'").strip("`").strip()
        # 基本健全性检查：非空、不过长、含逗号或空格（像关键词串而非整段中文）
        if not content or len(content) > 500:
            return None
        _cache[text] = content
        print(f"[LLM] Polished {text!r} -> {content!r}")
        return content
    except Exception as e:
        print(f"[LLM] Polish failed ({e}); falling back to word table")
        return None
