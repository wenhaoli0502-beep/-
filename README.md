# 诗词绘画辅助系统

把中国古典诗词 / 手绘草图，通过本地 Stable Diffusion 生成古风水墨画的全栈 Web 应用。

- **前端**：Vue 3 + Vite
- **后端**：FastAPI（Python）
- **AI 引擎**：Stable Diffusion WebUI Forge（本地，完全免费）
- **可选**：智谱 GLM-4-Flash 做中文诗句意境润色（免费）

---

## 一、系统要求（拿到项目先对照这张表）

| 项目 | 要求 | 不满足的后果 |
|------|------|------|
| 操作系统 | Windows 10 / 11 | — |
| **显卡** | **NVIDIA 独显，显存 ≥ 6GB** | ❌ 没独显**根本无法生图**，这是硬门槛 |
| Python | 3.10（安装时勾选 "Add to PATH"） | 后端起不来 |
| Node.js | 18 或更高（含 npm） | 前端起不来 |
| **SD WebUI** | 需单独装（用秋叶整合包，见下方安装步骤第 2 步） | ❌ 无法生图 |
| 磁盘 | 预留 ≥ 15GB（SD + 模型 + 依赖） | 装不下 |

> ⚠️ 如果你没有 NVIDIA 独显，这个项目对你无法使用——AI 生图必须靠显卡。请先确认这一点再往下走。

---

## 二、安装步骤（第一次拿到项目）

### 1. 装 Python 和 Node.js
- [Python 3.10](https://www.python.org/downloads/release/python-31011/)（安装界面**务必勾选 Add python.exe to PATH**）
- [Node.js LTS](https://nodejs.org/)（一路下一步即可，自带 npm）

### 2. 装 AI 引擎 SD WebUI（秋叶整合包，按显卡选版本）

本项目的 AI 生图靠 Stable Diffusion WebUI。**推荐用秋叶整合包**——解压即用、新手友好、已适配新显卡：

- **下载**：https://pan.quark.cn/s/2c832199b09b
- **解压密码**：`bilibili-秋葉aaaki`
- **官方图文教程**（从下载到出图）：https://bxel2m5tvh.feishu.cn/wiki/I5qCwlPXMiFOn7khNZScAOTCnoc

**① 先查显卡型号**：`Win + R` → 输 `dxdiag` → 回车 →「显示」选项卡看显卡名（如 RTX 4060）

**② 按显卡下对应版本**（认文件名里的 `cuXXX`，下错会报"显卡太新/不匹配"）：

| 你的显卡 | 下哪个包 |
|---|---|
| **RTX 50 系**（5060/5070/5080/5090） | 文件名带 **`cu128`** 的 |
| **RTX 40 / 30 / 20 系、GTX 16 / 10 系** | **`cu121`** 普通/推荐版 |
| **AMD 显卡**（RX 系列） | **「AMD 显卡」**专版 |
| 只有核显、无独显 | ❌ 装不了，必须 NVIDIA 独显 |

> 拿不准就下 `cu128` 版最保险，但**显卡驱动要先更新到最新**（NVIDIA 官网下）。

**③ 解压**：必须用 **Bandizip / 7-Zip** 右键解压（**别用 Windows 自带解压**，会报"灾难性故障"），填密码 `bilibili-秋葉aaaki`。

**④ 验证**：先装整合包里的 `dotnet` 依赖，再双击「**绘世启动器.exe**」→ 点「一键启动」→ 浏览器能打开 SD 界面（http://127.0.0.1:7860）就成功。SD 装在哪都行，端口固定 7860，后端按这个连。

### 3. 把本项目解压到纯英文路径
例如 `D:\poem-prompt\`。**不要放在含中文或空格的路径**，否则部分脚本会出错。

### 4. 放置 AI 模型
把 3 个模型拷到 **SD WebUI 的 `models` 文件夹**下对应的子目录里：

| 模型文件 | 放到 `models\` 下的 |
|---------|------------------|
| `GuoFeng3.4.safetensors`（主模型，~2.2GB） | `Stable-diffusion\` 子文件夹 |
| `control_v11p_sd15_scribble.pth`（草图，~1.4GB） | `ControlNet\` 子文件夹 |
| `MoXinV1.safetensors`（墨心笔触，~145MB） | `Lora\` 子文件夹 |

> **`models` 文件夹在哪？** 在 SD WebUI 的安装目录里。
> 秋叶整合包用户最快的找法：打开「**绘世启动器**」→ 点中间的「**根目录**」按钮 → 自动打开 SD 文件夹 → 进 `models`,里面就有 `Stable-diffusion`、`ControlNet`、`Lora` 这几个子文件夹,对号入座放进去。

**这 3 个模型从哪来：**
- 如果你拿到的是**完整压缩包**：模型就在项目里的 `external_models\` 文件夹，直接按上表拷。
- 如果你是**从 GitHub clone 的**：仓库里**不含**这 3 个模型（共 ~3.7GB，超出 GitHub 限制没上传），请从网盘下载：
  - **模型网盘**：https://pan.baidu.com/s/16Uoq6zSn9IfCm2lMQXVueQ?pwd=1111 （提取码 `1111`）
  - 或各自从来源下载：GuoFeng3.4（[LibLib](https://www.liblib.art/)）、control_v11p_sd15_scribble（[HuggingFace](https://huggingface.co/lllyasviel/ControlNet-v1-1)）、MoXinV1（[Civitai](https://civitai.com/)）

> 放好后，在 SD WebUI 左上角把主模型切换到 **GuoFeng3.4**。

### 5. 装项目依赖
在项目文件夹地址栏输 `powershell` 回车，执行：
```powershell
npm install                              # 前端依赖
python -m pip install -r backend\requirements.txt   # 后端依赖
```

---

## 三、启动与访问

**启动顺序很重要:先开 SD,再开本项目。**

1. **先启动 SD WebUI**:
   - 用**秋叶整合包**的:双击「**绘世启动器.exe**」→ 点「一键启动」,等浏览器打开 SD 界面(7860)
   - 用**标准 Forge** 且装在 `D:\sd-webui-forge` 的:可跳过本步,让下一步的 bat 自动起
2. **再双击项目根目录的 `一键启动.bat`**:它检测到 SD 已在运行会**自动跳过启动 SD**,只起后端 + 前端,约 60 秒后浏览器打开 http://127.0.0.1:5173

> ⚠️ `一键启动.bat` 里启动 SD 的路径写死为 `D:\sd-webui-forge`(标准 Forge)。**如果你用秋叶整合包(路径不同),按上面"先手动开 SD"即可**,bat 会自动跳过那步——不用改 bat。

| 服务 | 地址 | 首次启动 |
|------|------|---------|
| 前端应用 | http://127.0.0.1:5173 | 几秒 |
| 后端 API | http://127.0.0.1:8000/docs | 几秒 |
| SD WebUI | http://127.0.0.1:7860 | **1–2 分钟**（耐心等） |

> SD WebUI 窗口首次启动会刷一大堆日志、可能出现一段红色的 `ControlNet ... KeyError`——**这是正常的非致命日志**，等它显示 `Running on local URL: http://127.0.0.1:7860` 就绪即可。

---

## 四、功能与使用

### 创作室（核心）
- **对话模式**：输入一句诗或描述（如「孤帆远影碧空尽」），直接生成画面。
- **画板模式**：手绘草图（如画一只鸟）+ 文字描述，AI 沿着草图构图生成（ControlNet 引导）。
- **4 种风格**：水墨风（青蓝水彩）、古典长卷（青绿重彩）、现代拼贴（扁平插画）、氛围抽象（泼墨写意）。
- **3 档质量**：快速预览 / 平衡质量 / 极致质量（步数与精度递增）。

### 其他页面
- **画廊**：作品展示与多维筛选。
- **学习**：诗词意象解析、互动测验。
- **资源库**：提示词写法、诗词解读等资料。

---

## 五、配置说明（`backend\.env`）

后端所有配置都在 `backend\.env`（首次由 setup 从 `.env.example` 生成）。常用项：

```ini
# SD WebUI 地址（默认即可）
SD_WEBUI_URL=http://127.0.0.1:7860

# ControlNet 草图生图参数（已调好，一般不用动）
CONTROLNET_MODULE=scribble_hed     # 粗描边，松散引导出水墨味
CONTROLNET_WEIGHT=0.6              # 0.45~0.65 甜点区；过高会死描草图、背景发黑

# 可选：AI 意境润色（留空则用本地词表，不影响生图）
LLM_API_KEY=                       # 填智谱 key 即开启更懂意境的润色
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
LLM_MODEL=glm-4-flash              # 长期免费
```

**开启 AI 润色（强烈推荐，免费且明显提升）**：
1. 去 https://open.bigmodel.cn 注册，控制台创建 API Key
2. 填到 `backend\.env` 的 `LLM_API_KEY=`（**注意是 backend 目录下的 .env，不是项目根**）
3. 重启后端

> GLM-4-Flash 是智谱长期免费的模型，不限量，放心用。没填 key 时系统自动退回本地词表，照常能生图。

---

## 六、常见问题排查（出错先看这里）

### 启动类

**Q：双击 `一键启动.bat` 满屏报 `'xxx' 不是内部命令` 或乱码？**
A：bat 文件编码被改坏了（UTF-8/GBK 冲突）。本项目的 bat 已是纯英文版不会有此问题；若你自己改过它并存成 UTF-8，请改回纯英文或存成 ANSI/GBK。

**Q：后端窗口报 `ModuleNotFoundError: No module named 'fastapi'`？**
A：后端依赖没装，或装到了别的 Python。执行 `python -m pip install -r backend\requirements.txt`，确认用的 `python` 和 bat 里一致（都是系统 PATH 的 python）。

**Q：后端报 `address already in use` / 端口 8000 被占？**
A：已有一个后端在跑。任务管理器结束多余的 `python.exe`，或重启电脑后再启动。

**Q：PowerShell 不让运行 `setup.ps1`（执行策略限制）？**
A：管理员 PowerShell 跑一次 `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`。

### 生图类

**Q：生成时提示「无法连接 SD WebUI」/ 502 / 网络错误？**
A：SD WebUI 没启动或没加 `--api`。浏览器访问 http://127.0.0.1:7860 确认它在运行；`一键启动.bat` 启动 SD 时已带 `--api`，手动启动请用 `webui.bat --api`。

**Q：画板模式生成的图忽略了我的草图 / 提示「已切换为 img2img」？**
A：ControlNet 草图模型缺失或损坏。检查 `D:\sd-webui-forge\models\ControlNet\control_v11p_sd15_scribble.pth` 是否存在且约 **1.4GB**（小于这个值说明下载不完整）。

**Q：生成的图全是仕女 / 不像水墨 / 偏写实照片？**
A：① 确认 SD WebUI 左上角加载的模型是 **GuoFeng3.4**；② 本项目已对四种风格做了强力风格锚定，若仍偏写实，多半是 SD 加载了别的底模。

**Q：生成时 CUDA / 显存不足报错？**
A：显存不够。把分辨率降到 1024×1024、用「快速预览」档、并关掉其他占显存的程序（浏览器、游戏）。

**Q：「一只鸟」却画出好几只 / 数量不准？**
A：这是 SD 1.5 底座对数量不敏感的固有限制，提示词已写明数量但模型不总遵守，**重新生成一张**通常即可。

### 页面类

**Q：画廊 / 学习 / 资源页空白？**
A：后端没启动，或首次启动还在自动建数据库。等后端窗口出现 `Application startup complete` 后刷新页面。数据库会在后端首次启动时自动创建并灌入示例数据，无需手动初始化。

**Q：AI 润色没生效（中文诗句翻译还是很生硬）？**
A：`LLM_API_KEY` 没填或填错位置。必须填在 **`backend\.env`**，填完重启后端。后端日志出现 `[LLM] Polished ...` 才说明生效。

---

## 七、技术栈

| 层 | 技术 |
|----|------|
| 前端 | Vue 3（Composition API）、Vue Router、Vite、GSAP、Canvas API |
| 后端 | FastAPI、SQLAlchemy、SQLite、Pydantic、Pillow、requests |
| AI | Stable Diffusion WebUI Forge、GuoFeng3.4 底模、MoXinV1 LoRA、ControlNet Scribble |
| 润色 | 智谱 GLM-4-Flash（OpenAI 兼容，可换 DeepSeek / 通义） |

### 三个 AI 模型的分工
- **GuoFeng3.4**（主模型）：唯一的「画家」，负责全部生成。
- **MoXinV1**（LoRA 插件）：给画家叠加水墨笔触，水墨风 / 氛围抽象风格挂载。
- **ControlNet Scribble**（引导网络）：画板模式下让画面跟随你的草图构图。

---

## 八、项目结构

```
poem-prompt/
├── 一键启动.bat            # 一键启动三个服务（主入口）
├── index.html             # 前端入口
├── package.json           # 前端依赖与脚本
├── vite.config.js         # Vite 配置
├── src/                   # 前端源码
│   ├── views/             #   页面（Home/Studio/Gallery/Learning/Resources）
│   ├── components/        #   组件
│   ├── composables/       #   逻辑（useCanvas/useGeneration/useChat）
│   ├── api/               #   后端接口封装
│   └── assets/            #   图片/视频资源
├── backend/               # 后端源码
│   ├── main.py            #   应用入口（启动时自动建库）
│   ├── routers/           #   路由（ai/gallery/learning/resources）
│   ├── services/          #   服务（ai_service 生图 / poem_translator 词表 / prompt_polish 润色）
│   ├── seed/              #   示例数据
│   ├── .env               #   配置（含 SD 地址、ControlNet 参数、LLM key）
│   └── requirements.txt   #   后端依赖
├── scripts/               # 安装/打包/启动脚本
│   ├── setup.ps1          #   一键安装（接手者用）
│   └── pack-for-distribution.ps1  # 打包发布（含模型）
└── external_models/       # 分发用的 3 个 AI 模型（拷到 SD WebUI 后即可删）
```

---

## 九、把项目发给别人（打包）

双击 `scripts\pack-for-distribution.ps1`，会生成含模型的 `poem-prompt-full.zip`（约 4GB），上传网盘发给对方。对方按「第二节 安装步骤」操作即可。

> ✅ 打包会自动排除你的 `backend\.env`，**你的 LLM key 不会泄露**。对方需自己填 key 才能用 AI 润色。
