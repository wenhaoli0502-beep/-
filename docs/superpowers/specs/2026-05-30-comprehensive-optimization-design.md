# 全面优化设计文档

**日期：** 2026-05-30  
**项目：** AI 古风诗词绘画助手  
**方案：** B — 全面优化（删死代码 + BgVideo 统一 + Gallery/Learning/Resources 真实数据 + 安全修复）

---

## 一、删除死代码

### 后端删除

| 文件 | 操作 | 原因 |
|------|------|------|
| `backend/routers/artworks.py` | 整个文件删除 | 前端零调用，社交投稿功能未实现 |
| `backend/routers/community.py` | 整个文件删除 | 前端零调用，评论/点赞功能未实现 |
| `backend/main.py` | 移除 artworks/community 路由注册和 import | 清理入口 |
| `backend/models.py` | 删除 `Artwork`、`Comment`、`Like`、`Favorite` 四个模型类 | 对应路由已删 |
| `backend/schemas.py` | 删除对应的 Artwork/Comment/Like/Favorite schemas | 对应模型已删 |

**数据库策略：** 不主动 DROP 现有表（保留历史数据），仅在重建时不再创建。

### 安全修复

- `backend/routers/users.py` `GET /`：删除"获取所有用户"端点（无鉴权暴露全部用户数据）
- `backend/routers/gallery.py` 点赞/收藏端点：改为幂等，同一 IP 同一诗词 30 分钟内只计一次（内存 set 实现）

---

## 二、BgVideo 组件统一

### 修复 BgVideo.vue

- 添加 `onBeforeUnmount` 清理 resize 监听器（修复内存泄漏）
- 新增 `overlayClass` prop，由各页面传入自己的 overlay class name
- 组件内部渲染 overlay div，类名由 prop 控制

### 6 个视图文件替换

受影响文件：`Home.vue`、`Studio.vue`、`Gallery.vue`、`Learning.vue`、`Resources.vue`、`History.vue`

每个文件：
1. 删除内联 `<video>` 标签（4 行）
2. 删除对应 overlay `<div>`（1 行）
3. 添加 `import BgVideo from '../components/BgVideo.vue'`
4. 模板中改为 `<BgVideo overlay-class="xxx-overlay" />`
5. 删除各自 CSS 中重复的 `.bg-video { position: fixed ... }` 规则（约 8 行）

---

## 三、Gallery 真实数据

### 新建 backend/seed_gallery.py

- 写入 24 首精选古诗种子数据
- 四种风格各 6 首：水墨(ink)、古典(classical)、现代(modern)、抽象(abstract)
- 覆盖情感标签：思乡、壮阔、清新、孤寂、豪放、婉约、闲适、悲愤
- 每首包含：`title`、`author`、`content`（名句）、`description`（画面解析100字）、`style`、`mood`、`year`、`accent`（RGBA强调色）、`background`（CSS渐变）、`tags`
- 幂等执行：按 title+author 去重，已存在则跳过

### Gallery.vue 微调

- 保留 mock 数据作为后端不可用时的兜底
- 后端返回真实数据时不显示"使用示例数据"提示

---

## 四、Learning & Resources 连接后端

### Learning

**新模型 `LearningPoem`（`backend/models.py` 追加）：**
```
id, title, author, dynasty, lines (JSON文本), reading_tip (Text),
visual_tips (JSON文本), imagery (JSON文本), sort_order (Integer)
```

**新路由 `backend/routers/learning.py`：**
- `GET /api/learning/poems` → 返回全部学习诗词列表（按 sort_order 排序）
- `GET /api/learning/poems/{id}` → 返回单首诗详情

**种子数据 `backend/seed_learning.py`：** 10 首精选诗，每首含逐句解析和 3-5 个核心意象。

**Learning.vue 改动：**
- 新增 `import { learningApi } from '../api'`（新建 `src/api/learning.js`）
- `onMounted` 从 API 加载替换硬编码 `poems` 数组
- 加载失败时降级为当前硬编码数据

### Resources

**新模型 `Resource`（`backend/models.py` 追加）：**
```
id, title, description, category (String), url (String),
tags (JSON文本), difficulty (String), is_free (Boolean), sort_order (Integer)
```

**新路由 `backend/routers/resources.py`：**
- `GET /api/resources` → 支持 `category` 筛选参数
- 分类：`tool`、`tutorial`、`example`、`model`

**种子数据 `backend/seed_resources.py`：** 20 条资源。

**Resources.vue 改动：**
- 新增 `import { resourcesApi } from '../api'`（新建 `src/api/resources.js`）
- `onMounted` 从 API 加载替换硬编码数据
- 加载失败时降级为当前本地数组

---

## 五、影响范围汇总

| 类别 | 文件数 | 净增/减行数 |
|------|--------|-------------|
| 删除文件 | 2 | -约500行 |
| 修改后端文件 | 4 | -约200行 |
| 新增后端文件 | 6 | +约400行（含种子数据） |
| 修改前端视图 | 6 | -约80行重复代码 |
| 新增前端 API | 2 | +约40行 |

**净效果：** 删除约280行死代码，消除6处重复，Gallery/Learning/Resources 连接真实后端数据。

---

## 六、不在本次范围内

- 诗词→SD提示词中英翻译映射层（列为下一期）
- 用户个人主页/作品集（社交功能已确认不需要）
- 移动端适配深度优化
