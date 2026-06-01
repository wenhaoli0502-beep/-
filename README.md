# 诗词绘画辅助系统 - 技术文档

## 📋 目录
1. [项目概述](#项目概述)
2. [快速开始](#快速开始)
3. [系统架构](#系统架构)
4. [技术栈](#技术栈)
5. [功能特性](#功能特性)
6. [AI 生图系统](#ai-生图系统)
7. [UI/UX 设计系统](#uiux-设计系统)
8. [项目结构](#项目结构)
9. [安全策略](#安全策略)
10. [最近更新](#最近更新)
11. [常见问题](#常见问题)
12. [项目总结](#项目总结)

---

## 项目概述

### 🎯 项目介绍
诗词绘画辅助系统是一个完整的全栈 Web 应用，旨在帮助用户将中国古典诗词通过 AI 可视化。项目采用前后端分离架构，展示了从概念设计到完整实现的全流程开发能力。

### 🌟 核心价值
- **文化传承**：将古典诗词与现代 AI 技术相结合，为传统文化注入新活力
- **艺术创作**：提供专业的画板工具和 AI 生图功能，支持用户创作独特的古风艺术作品
- **教育学习**：内置诗词学习模块，帮助用户理解诗词意境和意象
- **技术展示**：展示了完整的全栈开发能力，包括前端、后端、AI 集成等多个技术领域

---

## 快速开始

### 📋 前置条件
- Python 3.10+（必须）
- Node.js 18+
- NVIDIA GPU（RTX 3060+ 推荐，6GB+ VRAM）
- 已安装 [SD WebUI Forge](https://github.com/lllyasviel/stable-diffusion-webui-forge)

---

### 🎁 接手安装（首次拿到完整压缩包时走这个）

如果你**从网盘下载了 poem-prompt-full.zip**：

1. **解压到 ASCII 路径**（如 `D:\poem-prompt\`，避免中文路径出问题）
2. **安装 SD WebUI Forge**（如果还没装）：参考 https://github.com/lllyasviel/stable-diffusion-webui-forge
3. **右键 `scripts\setup.ps1` → 用 PowerShell 运行**
   - 自动装 npm 依赖、Python venv、拷模型到 SD WebUI、初始化数据库
4. **双击根目录 `一键启动.bat`** → 等 SD 加载完（首次 ~3 分钟）
5. 浏览器自动打开 http://127.0.0.1:5173

> 如果 PowerShell 拒绝执行，先以管理员开 PowerShell 跑一次：
> `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`

---

### 🚀 已经装好后的日常启动

#### 1. 一键启动（推荐）
项目根目录下有方便的启动脚本：
- 双击 `一键启动.bat` - 一键同时启动 SD WebUI、后端、前端

#### 2. 手动启动（备选）

##### 启动后端服务
```bash
cd backend
# 首次运行需要激活虚拟环境并安装依赖
pip install -r requirements.txt
# 初始化数据库（仅首次运行，自动创建表和种子数据）
python init_db.py
# 启动后端服务
python main.py
```

##### 启动前端服务
```bash
# 首次运行需要安装依赖
npm install
# 启动前端开发服务器
npm run dev
```

#### 3. 访问应用
- 前端应用：http://localhost:5173/
- 后端 API 文档：http://localhost:8000/docs

### ⚙️ 配置 AI 服务（完全免费，本地运行）

本项目使用 **Stable Diffusion WebUI** 作为 AI 绘图引擎。

#### 第一步：安装 SD WebUI Forge
```powershell
.\scripts\install_sd_webui.ps1
```

#### 第二步：下载古风模型（❗必须安装）

**SD1.5 原生模型完全不懂中国水墨画**，必须安装专用古风模型才能生成合格作品。

下载模型文件（`.safetensors`），放入 SD WebUI 的 `models\Stable-diffusion\` 目录：

| 模型 | 文件大小 | 最佳用途 | 下载站 |
|------|---------|---------|--------|
| **国风3 (GuoFeng3)** ⭐ | ~2GB | **首选推荐**，文生图/图生图通用 | [LibLibAI](https://www.liblib.art/) |
| 墨心 (Moxin) | ~2GB | 水墨风格专用，ControlNet 草图生图 | [Civitai](https://civitai.com/) |
| 2.5D 国风 | ~2GB | 工笔写实融合风格 | [LibLibAI](https://www.liblib.art/) |

> ⚠️ **验证模型是否加载**：启动本项目后，访问 http://localhost:8000/api/ai/config，查看 `current_model` 字段。如果显示 `⚠️ 未检测到古风专用模型`，说明模型未正确加载。

#### 第三步：启动 SD WebUI 并**切换到古风模型**
```powershell
cd $env:USERPROFILE\sd-webui-forge
python webui.py --api
```
启动后在 SD WebUI 网页界面（http://127.0.0.1:7860）左上角下拉框**切换到国风3或墨心**。

#### 第四步：启动本项目
```powershell
.\scripts\launcher.ps1
```

> 💡 **ControlNet 草图生图**：首次启动 SD WebUI 时自动下载 `control_v11p_sd15_scribble` 模型。推荐搭配「墨心」模型使用。

---

## 系统架构

### 🏗️ 整体架构
```mermaid
flowchart TD
    A[前端应用<br>Vue 3 + Vite + Pinia] -->|HTTP/REST API| B[后端服务<br>FastAPI]
    B -->|数据持久化| C[数据库<br>SQLite/PostgreSQL]
    B -->|AI 生图请求| D[AI 服务层]
    D -->|txt2img / img2img| E[SD WebUI 本地引擎<br>完全免费]
    E -->|ControlNet| F[草图生图]
    E -->|基模型 + LoRA| G[古风文生图]
```

### 🎨 前端架构（v2.0 组件化重构）
```mermaid
flowchart TD
    A[App.vue] -->|路由管理| B[Vue Router]
    A -->|状态管理| C[Pinia Store]
    A -->|全局 Toast| T[ToastContainer]
    B -->|创作室| D[Studio.vue]
    B -->|画廊| E[Gallery.vue]
    B -->|学习| F[Learning.vue]
    B -->|资源库| G[Resources.vue]
    B -->|历史| H[History.vue]
    B -->|首页| I[Home.vue]
    D -->|子组件| D1[ChatMode.vue]
    D -->|子组件| D2[HistoryPanel.vue]
    D -->|子组件| D3[EditModal.vue]
    D -->|子组件| D4[ImagePreview.vue]
    D -->|画布逻辑| J[useCanvas]
    D -->|生成逻辑| K[useGeneration]
    D -->|对话逻辑| L[useChat]
```

### 🖥️ 后端架构
```mermaid
flowchart TD
    A[main.py<br>应用入口 + 日志] -->|路由注册| B[routers/]
    B -->|认证（含限速）| C[auth.py]
    B -->|用户| D[users.py]
    B -->|作品| E[artworks.py]
    B -->|画廊| F[gallery.py]
    B -->|社区| G[community.py]
    B -->|AI 服务（含限速）| H[ai.py]
    B -->|历史| I[history.py]
    A -->|数据库连接| J[database.py]
    A -->|安全认证| K[security.py]
    H -->|服务实现| L[services/ai_service.py]
```

---

## 技术栈

### 前端技术栈
| 技术 | 版本 | 应用场景 | 说明 |
|------|------|----------|------|
| **Vue 3** | 3.5+ | 前端框架 | Composition API，现代前端开发最佳实践 |
| **Vue Router** | 4.6+ | 路由管理 | SPA 路由管理，路由懒加载优化首屏性能 |
| **Pinia** | 2.x | 状态管理 | Vue 3 官方推荐的状态管理库，支持 devtools |
| **Vite** | 6.4+ | 构建工具 | 新一代构建工具，terser 压缩 + 代码分包 |
| **GSAP** | 3.14+ | 动画库 | 专业动画库，实现流畅的页面过渡 |
| **Canvas API** | 原生 | 画板功能 | 画笔、橡皮擦、颜色选择、DPR 高清适配 |
| **CSS 变量** | 原生 | 设计系统 | 60+ 设计令牌，统一色彩/圆角/阴影/间距管理 |
| **IntersectionObserver** | 原生 | 无限滚动 | 画廊渐进加载，200px rootMargin 预加载 |

### 后端技术栈
| 技术 | 版本 | 应用场景 | 说明 |
|------|------|----------|------|
| **FastAPI** | 0.115+ | Web 框架 | 高性能异步 Python Web 框架 |
| **SQLAlchemy** | 2.0+ | ORM | 企业级 ORM，复合索引优化查询 |
| **SQLite** | 3.40+ | 开发数据库 | 轻量级嵌入式数据库 |
| **JWT** | - | 认证系统 | 无状态用户认证，自动拒绝示例密钥 |
| **bcrypt** | 4.0+ | 密码加密 | 安全的密码加密算法 |
| **Pydantic** | 2.5+ | 数据验证 | 数据验证和序列化 |
| **logging** | 标准库 | 日志系统 | 结构化日志输出，替代 print() |

---

## 功能特性

### 1. 创作室 - 画板与 AI 生成
- **双模式切换**：画板模式（手绘草图 + ControlNet 生图）+ 对话模式（自然语言描述生图）
- **在线画板**：完整 Canvas 实现，画笔/橡皮擦/颜色选择/粗细调节/撤销功能
- **DPR 高清适配**：修复设备像素比导致的光标错位，requestAnimationFrame 防抖缩放
- **风格选择**：4 种预设古风风格（水墨风、古典长卷、现代拼贴、氛围抽象）
- **参数调节**：步数/CFG/降噪强度可调，快速预览/平衡质量/极致质量三档预设
- **AI 生成**：自动检测 SD WebUI 状态，支持 txt2img/img2img/ControlNet Scribble
- **历史记录**：登录用户的创作自动保存到后端，支持搜索和恢复

### 2. 画廊 - 作品展示与筛选
- **多维度筛选**：关键词搜索、作者筛选、风格筛选、情感筛选
- **后端驱动**：优先从 API 获取数据，网络异常时自动降级为本地 mock 数据
- **无限滚动**：IntersectionObserver 实现渐进加载，骨架屏占位
- **作品卡片**：诗词、作者、风格、情感标签、互动数据展示
- **详情模态框**：作品描述、元信息、点赞/收藏、跳转创作

### 3. 学习模块
- **学习路径**：4 个学习等级，进度可视化
- **诗词解析**：逐行展示、阅读提示、意象分析
- **互动测验**：选择题快速测验，即时答案反馈

### 4. 资源库
- **资源分类**：提示词写法、诗词解读、模型理解、社区讨论
- **多条件筛选**：搜索、分类、难度级别、热门标签、排序

### 5. 用户系统
- **手机号登录**：验证码登录（开发模式打印到控制台），自动注册
- **JWT 认证**：Pinia 状态管理，自动检测登录状态
- **安全限速**：认证接口每分钟 5 次/每小时 20 次限制
- **历史记录**：自动保存/搜索/恢复创作记录

### 6. UI/UX 设计系统
- **CSS 变量体系**：60+ 设计令牌统一管理色彩、圆角、阴影、间距、字体、层级
- **Toast 通知**：替代原生 alert()，支持 success/error/warning/info，进出动画
- **统一组件**：BgVideo（移动端自动降级）、ImagePreview（全屏预览）、骨架屏加载
- **响应式设计**：完美适配桌面和移动设备

---

## AI 生图系统

### 📊 系统架构
```mermaid
flowchart TD
    A[前端请求] -->|API 调用| B[后端 AI 服务层]
    B -->|健康检查 + 限速| C{SD WebUI 就绪?}
    C -->|是| D[SD WebUI Forge]
    C -->|否| E[返回错误提示]
    D -->|txt2img| F[文生图]
    D -->|img2img| G[风格迁移]
    D -->|ControlNet| H[草图生图]
    F & G & H --> I[返回生图结果]
    I --> J[前端展示]
```

### 🔧 提示词系统结构
```
[质量标签] + [风格描述] + [画面内容] + [诗词意境] + [艺术修饰]
```

### 📐 生成参数预设
| 预设 | 步数 | CFG | 降噪 | 采样器 | 适用场景 |
|------|------|-----|------|--------|---------|
| 快速预览 | 15 | 7.0 | 0.65 | Euler a | 快速迭代 |
| 平衡质量 | 30 | 7.5 | 0.75 | DPM++ 2M Karras | 日常创作 |
| 极致质量 | 50 | 8.5 | 0.85 | DPM++ 2M Karras | 最终输出 |

---

## UI/UX 设计系统

### 🎨 CSS 变量（设计令牌）
项目使用 60+ CSS 自定义属性统一管理视觉风格：

| 类别 | 变量前缀 | 示例 | 数量 |
|------|---------|------|------|
| 主色调 | `--color-primary` | `#c68a3c` | 9 个 |
| 文本色 | `--color-text-` | `#1f1914` | 8 个 |
| 边框色 | `--border-color` | `rgba(143,117,87,0.12)` | 6 个 |
| 背景色 | `--bg-` | `#faf9f7` | 12 个 |
| 圆角 | `--radius-` | `6px ~ 999px` | 8 个 |
| 阴影 | `--shadow-` | 多种层级 | 7 个 |
| 间距 | `--space-` | `0.25rem ~ 3rem` | 6 个 |
| 过渡 | `--transition-` | `0.15s ~ 0.35s` | 5 个 |
| 层级 | `--z-` | `20 ~ 1000` | 4 个 |

### 🔔 Toast 通知系统
- 全局挂载：`window.$toast.success()` / `.error()` / `.warning()` / `.info()`
- 自动消失：success 3.5s / error 6s / warning 4.5s
- 进出动画：从右侧滑入/滑出
- 所有 `alert()` 已替换为 Toast

---

## 项目结构

### 前端结构
```
src/
├── api/                    # API 调用封装
│   ├── client.js           # API 客户端（超时/401/错误处理）
│   ├── auth.js             # 认证 API
│   ├── ai.js               # AI 生图 API
│   ├── gallery.js          # 🆕 画廊 API
│   ├── history.js          # 历史记录 API
│   ├── config.js           # API 配置
│   └── index.js            # 统一导出
├── assets/
│   └── images/             # 图片/视频资源
├── components/             # 可复用组件（v2.0 大幅扩展）
│   ├── AppNavbar.vue       # 统一导航栏
│   ├── AuthModal.vue       # 登录/注册模态框
│   ├── AuthNavButton.vue   # 头像按钮（含上传）
│   ├── ToastContainer.vue  # 🆕 全局 Toast 通知
│   ├── ChatMode.vue        # 🆕 对话模式组件
│   ├── HistoryPanel.vue    # 🆕 历史记录滑出面板
│   ├── EditModal.vue       # 🆕 二次编辑模态框
│   ├── ImagePreview.vue    # 🆕 全屏图片预览
│   └── BgVideo.vue         # 🆕 视频背景（移动端降级）
├── composables/            # 组合式函数
│   ├── useCanvas.js        # 画板逻辑（DPR/防抖优化）
│   ├── useGeneration.js    # AI 生成逻辑
│   ├── useChat.js          # 对话模式逻辑
│   └── useStudioHistory.js # 历史记录逻辑
├── router/
│   └── index.js            # 路由配置（懒加载）
├── stores/
│   └── user.js             # Pinia 用户状态管理
├── utils/
│   ├── index.js            # 工具函数（防抖/节流/日期/clipboard）
│   └── imageUtils.js       # 图片验证/压缩/转换
├── views/                  # 页面组件
│   ├── Home.vue            # 首页
│   ├── Studio.vue          # 创作室（v2.0 组件化重构）
│   ├── Gallery.vue         # 画廊（API 驱动 + 无限滚动）
│   ├── Learning.vue        # 学习模块
│   ├── Resources.vue       # 资源库
│   └── History.vue         # 历史记录页
├── App.vue                 # 根组件
├── main.js                 # 应用入口（Pinia 安装）
└── style.css               # 全局样式 + 设计令牌
```

### 后端结构
```
backend/
├── routers/                # 路由模块
│   ├── ai.py               # AI 服务路由
│   ├── artworks.py         # 作品路由
│   ├── auth.py             # 认证路由（含限速）
│   ├── community.py        # 社区路由
│   ├── gallery.py          # 画廊路由
│   ├── history.py          # 历史记录路由
│   └── users.py            # 用户路由
├── services/
│   └── ai_service.py       # AI 服务实现（SD WebUI）
├── database.py             # 数据库配置
├── init_db.py              # 数据库初始化 + 种子数据
├── main.py                 # 应用入口（CSP/全局异常/logging）
├── models.py               # SQLAlchemy 模型（含复合索引）
├── schemas.py              # Pydantic 模式
├── security.py             # JWT 安全（自动拒绝示例密钥）
├── requirements.txt        # Python 依赖
└── .env.example            # 环境变量示例
```

---

## 安全策略

### 🔒 已实施的安全措施

| 类别 | 措施 | 实现位置 |
|------|------|---------|
| **认证** | JWT + bcrypt，自动检测并拒绝示例 SECRET_KEY | `security.py` |
| **限速** | AI 生成：30次/分钟 + 300次/小时；认证：5次/分钟 + 20次/小时 | `ai_service.py` / `auth.py` |
| **CSP** | `script-src 'self'`（已移除 unsafe-inline），限制 connect-src | `main.py` |
| **安全头** | X-Content-Type-Options / X-Frame-Options / X-XSS-Protection | `main.py` |
| **CORS** | 白名单域名，不允许 `*` origin | `main.py` |
| **输入验证** | Pydantic 模型验证所有请求参数 | `schemas.py` |
| **密码** | bcrypt 哈希存储，从不明文 | `security.py` |
| **环境变量** | `.env` 文件已加入 `.gitignore`，不提交敏感配置 | `.gitignore` |

### ⚠️ 生产环境建议
1. 将 Nginx/反向代理的 CSP 设为更严格的策略
2. 使用 PostgreSQL 替代 SQLite
3. 配置 HTTPS 证书
4. 将 `ACCESS_TOKEN_EXPIRE_MINUTES` 设为 15-30 分钟
5. 使用 Redis 替代内存中的速率限制
6. 接入真实的短信验证码服务

---

## 最近更新

### v2.0 — 全面优化（2026-05）

#### 架构重构
- **Studio.vue 拆分**：从 1943 行拆为 ChatMode / HistoryPanel / EditModal / ImagePreview 四个子组件
- **Pinia 状态管理**：useUserStore 改为标准 Pinia store，支持 devtools
- **画廊 API 对接**：Gallery.vue 接入后端 API，网络异常自动降级为本地数据

#### 性能优化
- Canvas 缩放双阶段防抖（setTimeout + requestAnimationFrame）
- 画廊无限滚动（IntersectionObserver + 骨架屏）
- Vite 构建：terser 压缩、移除 console/debugger、资源内联
- 视频背景：移动端自动降级为静态渐变背景

#### 安全加固
- CSP 移除 `script-src 'unsafe-inline'`
- SECRET_KEY 自动检测示例值并生成随机密钥
- 认证接口增加速率限制
- 新建 `.gitignore` 排除 `.env`、`*.db`、`uploads/`

#### 代码质量
- CSS 设计系统：60+ 变量统一管理
- Toast 通知组件：全部 12 处 `alert()` 替换为零
- 全局异常日志：`logging` 模块替代 `print()`
- 后端 API 客户端完善：gallery API、错误静默降级

#### 新增文件（8 个）
`ToastContainer.vue` `ChatMode.vue` `HistoryPanel.vue` `EditModal.vue` `ImagePreview.vue` `BgVideo.vue` `api/gallery.js` `.gitignore`

---

## 常见问题

### Q: SD WebUI 启动很慢？
A: 首次启动需要下载依赖，耐心等待 5-10 分钟。

### Q: 生成时提示 CUDA 错误？
A: 确保显卡驱动最新，显存充足（推荐 6GB+）。不足时降低分辨率和步数。

### Q: 后端连接不上 SD WebUI？
A: 确保 SD WebUI 正在运行，且使用了 `--api` 参数。访问 http://127.0.0.1:7860 确认。

### Q: 没有 GPU 怎么办？
A: 设置 `AI_SERVICE_TYPE=third_party` 即可使用云 API，无需 GPU。

### Q: 画廊显示空白？
A: 首次使用需运行 `python init_db.py` 初始化种子数据。如果 API 不可用，前端会自动降级为本地数据。

---

## 项目总结

### 🎯 项目成果
- **完整的全栈应用**：Vue 3 + FastAPI + SQLite + Stable Diffusion，功能完整
- **组件化架构**：Studio 子组件拆分、Pinia 状态管理、设计令牌系统
- **可扩展 AI 框架**：支持 txt2img / img2img / ControlNet Scribble，可扩展第三方 API
- **优雅的 UI/UX**：古风设计 + Toast 通知 + 骨架屏 + 无限滚动 + 移动端适配

### 📚 经验教训
- **组件拆分时机**：2000 行的单文件组件需要尽早拆分，否则维护成本指数增长
- **设计令牌的重要性**：CSS 变量消除了 100+ 处重复的颜色/圆角/阴影声明
- **API 降级策略**：前端应始终保留 mock 降级，避免后端不可用时页面无法展示
- **alert() 是 UX 杀手**：Toast 通知系统显著提升用户体验

### 🚀 未来方向
1. 提示词自动生成：基于诗词内容智能构建 SD 提示词
2. 批量生成：支持一次生成多张图片并横向对比
3. 图像后处理：更多古风滤镜和画质增强
4. 移动端 PWA：Service Worker 离线支持
5. TypeScript 迁移：类型安全保障
6. 单元测试 & E2E 测试覆盖

---

**感谢使用诗词绘画辅助系统！** 🎨✨
