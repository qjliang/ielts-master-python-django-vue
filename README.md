# IELTS Master - Django + Vue3 完整实现指南

## 项目概述

这是一个基于Django 4.2 + Vue 3 + TypeScript的雅思学习全栈系统，完全重构自原Node.js Koa项目。

### 核心技术栈

**后端:**
- Django 4.2.26
- Django REST Framework 3.16
- PostgreSQL / SQLite
- Redis (缓存)
- Celery (异步任务)

**前端:**
- Vue 3.4
- TypeScript 5.3
- Vite 5.0
- Pinia (状态管理)
- Vue Router 4
- TailwindCSS 3

## 项目结构

```
ielts-master-python-django-vue/
├── backend/                    # Django后端
│   ├── config/                # Django配置
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── apps/                  # Django应用
│   │   ├── core/             # 核心功能
│   │   ├── authentication/    # 用户认证
│   │   ├── vocabulary/        # 词汇模块
│   │   ├── reading/          # 阅读模块
│   │   ├── writing/          # 写作模块
│   │   ├── speaking/         # 口语模块
│   │   ├── listening/        # 听力模块
│   │   ├── progress/         # 进度追踪
│   │   ├── social/           # 社交功能
│   │   └── gamification/     # 游戏化系统
│   ├── utils/                 # 工具函数
│   │   ├── ai_scoring.py     # AI评分引擎
│   │   ├── spaced_repetition.py  # 间隔重复算法
│   │   └── helpers.py
│   ├── manage.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/                   # Vue3前端
│   ├── src/
│   │   ├── views/            # 页面组件 (11个)
│   │   ├── components/       # 共用组件
│   │   ├── stores/          # Pinia stores
│   │   ├── router/          # 路由配置
│   │   ├── api/             # API服务
│   │   ├── types/           # TypeScript类型
│   │   └── utils/           # 工具函数
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── docs/                       # 文档
│   ├── API.md               # API文档
│   ├── DATABASE.md          # 数据库设计
│   ├── DEPLOYMENT.md        # 部署指南
│   └── DEVELOPMENT.md       # 开发指南
│
├── .gitignore
└── README.md
```

## 项目状态

**当前完成度**: 约 50%
**最后更新**: 2025-11-25

### ✅ 已完成模块 (8个)

1. **认证模块** (100%)
   - Models: User, UserProfile, SkillProgress
   - Serializers: 8个完整序列化器
   - Views: 8个API端点 (注册、登录、登出、用户信息、资料更新等)
   - URLs: 完整路由配置

2. **词汇模块** (100%)
   - Models: Vocabulary, UserVocabulary
   - Serializers: 5个序列化器 (集成间隔重复算法)
   - Views: 2个ViewSet，6个主要端点
   - 核心功能: 今日学习任务、学习统计、进度追踪
   - 算法: SuperMemo-2 简化版间隔重复算法

3. **阅读模块** (100%)
   - Models: ReadingPassage, ReadingPractice
   - Serializers: 2个序列化器 (含自动评分)
   - Views: 1个ViewSet，6个端点
   - 核心功能: 随机文章、练习提交、自动评分、统计分析

4. **写作模块** (100%)
   - Models: WritingTask, WritingSubmission
   - Serializers: 4个序列化器 (集成AI评分引擎)
   - Views: 2个ViewSet，7个端点
   - 核心功能: AI四维评分、详细反馈、分数趋势分析
   - 算法: 完整的IELTS写作评分引擎

5. **口语模块** (模型完成)
   - Models: SpeakingTopic, SpeakingPractice
   - 状态: 数据模型已定义，API待开发

6. **听力模块** (模型完成)
   - Models: ListeningMaterial, ListeningPractice
   - 状态: 数据模型已定义，API待开发

7. **社交模块** (模型完成)
   - Models: 11个模型 (好友、学习小组、帖子、通知、活动流等)
   - 状态: 数据模型已定义，API待开发

8. **游戏化模块** (模型完成)
   - Models: 18个模型 (成就、任务、奖励、商店、排行榜等)
   - 状态: 数据模型已定义，API待开发

9. **进度追踪模块** (模型完成)
   - Models: 3个模型 (每日计划、学习会话、学习统计)
   - 状态: 数据模型已定义，API待开发

### ✅ 核心算法实现

1. **间隔重复算法** (backend/utils/spaced_repetition.py)
   - SuperMemo-2 简化版实现
   - 复习间隔: 1天 → 3天 → 7天 → 14天 → 30天 → 60天
   - 学习状态管理: new → learning → reviewing → mastered
   - 智能每日学习目标计算

2. **AI写作评分引擎** (backend/utils/ai_scoring.py)
   - IELTS四维评分系统
   - Task Achievement (任务完成度)
   - Coherence & Cohesion (连贯性)
   - Lexical Resource (词汇资源)
   - Grammar Accuracy (语法准确性)
   - 详细反馈和改进建议生成

### ✅ 数据库和数据

- **数据库迁移**: 已创建并应用所有9个应用的迁移文件
- **超级用户**: 已创建 (admin/admin123456)
- **种子数据**:
  - 5个词汇示例
  - 1篇阅读文章
  - 2个写作任务

### ✅ API文档

- Swagger UI: http://localhost:8000/api/docs/
- OpenAPI Schema: http://localhost:8000/api/schema/

---

## 快速启动

详细启动指南请查看 [STARTUP_GUIDE.md](./STARTUP_GUIDE.md)

### 后端启动 (3步)

```bash
cd backend
source venv/bin/activate
python manage.py runserver
```

### 访问管理后台

- URL: http://localhost:8000/admin/
- 用户名: `admin`
- 密码: `admin123456`

### API测试

使用 Swagger UI 测试 API:
http://localhost:8000/api/docs/

---

## 待实现功能清单

### 优先级 ★★★★★ (高优先级)

#### 1. 完成剩余模块 API (预计 3-5天)
- 口语模块 API (Serializers + Views + URLs)
- 听力模块 API (Serializers + Views + URLs)
- 社交模块 API (Serializers + Views + URLs)
- 游戏化模块 API (Serializers + Views + URLs)
- 进度追踪模块 API (Serializers + Views + URLs)

#### 2. 添加更多种子数据 (预计 1天)
- 至少50个词汇
- 10篇阅读文章
- 20个写作任务
- 口语话题和听力材料

### 优先级 ★★★☆☆ (中等优先级)

#### 3. API 测试 (预计 2-3天)
- 单元测试
- 集成测试
- API 端到端测试

#### 4. Vue3 前端开发 (预计 7-10天)
- 项目初始化和配置
- 路由和状态管理
- 页面组件开发
- API 集成

### 优先级 ★★☆☆☆ (低优先级)

#### 5. 性能优化和部署 (预计 3-5天)
- PostgreSQL 配置
- Redis 缓存
- Celery 异步任务
- Docker 容器化
- 云平台部署

---

## 后端 - API 端点详细列表

### 已完成的 API 端点 (30+)

#### 认证模块 `/api/auth/` ✅
- POST `/register/` - 用户注册
- POST `/login/` - 用户登录
- POST `/logout/` - 用户登出
- GET `/me/` - 获取当前用户信息
- PUT `/profile/` - 更新用户基本资料
- PUT `/profile/gamification/` - 更新游戏化资料
- POST `/change-password/` - 修改密码
- POST `/refresh/` - 刷新访问令牌

#### 词汇模块 `/api/vocabulary/` ✅
- GET `/words/` - 词汇列表 (支持过滤、搜索、分页)
- GET `/words/{id}/` - 词汇详情
- GET `/words/today_learning/` - 获取今日学习任务 (新词+复习词)
- POST `/words/{id}/learn/` - 学习/复习单词 (自动计算间隔)
- GET `/words/stats/` - 词汇学习统计
- GET `/words/my_progress/` - 我的学习进度

#### 阅读模块 `/api/reading/` ✅
- GET `/passages/` - 阅读文章列表
- GET `/passages/{id}/` - 文章详情
- GET `/passages/random/` - 获取随机文章
- POST `/passages/{id}/submit_practice/` - 提交阅读练习
- GET `/passages/my_practices/` - 我的练习记录
- GET `/passages/stats/` - 阅读统计

#### 写作模块 `/api/writing/` ✅
- GET `/tasks/` - 写作任务列表
- GET `/tasks/{id}/` - 任务详情
- GET `/tasks/random/` - 获取随机任务
- POST `/submissions/` - 提交写作 (自动AI评分)
- GET `/submissions/` - 我的提交列表
- GET `/submissions/stats/` - 写作统计
- GET `/submissions/{id}/feedback/` - 获取详细AI反馈

### 待开发的 API 端点 (50+)

#### 口语模块 `/api/speaking/` ⏳
- GET `/topics/` - 口语话题列表
- GET `/topics/{id}/` - 话题详情
- GET `/topics/random/` - 随机话题
- POST `/practices/` - 提交口语练习
- GET `/practices/` - 我的练习记录
- GET `/stats/` - 口语统计

#### 听力模块 `/api/listening/` ⏳
- GET `/materials/` - 听力材料列表
- GET `/materials/{id}/` - 材料详情
- POST `/practices/` - 提交听力练习
- GET `/stats/` - 听力统计

#### 社交模块 `/api/social/` ⏳
- **好友管理**
  - GET `/users/search/` - 搜索用户
  - GET `/friends/` - 好友列表
  - POST `/friends/request/` - 发送好友请求
  - GET `/friends/requests/` - 好友请求列表
  - POST `/friends/requests/{id}/respond/` - 响应好友请求
  - DELETE `/friends/{id}/` - 删除好友

- **学习小组**
  - POST `/groups/` - 创建小组
  - GET `/groups/` - 浏览小组
  - GET `/groups/my/` - 我的小组
  - GET `/groups/{id}/` - 小组详情
  - POST `/groups/{id}/join/` - 加入小组
  - POST `/groups/{id}/leave/` - 退出小组
  - GET `/groups/{id}/members/` - 小组成员

- **小组讨论**
  - GET `/groups/{id}/posts/` - 小组帖子
  - POST `/groups/{id}/posts/` - 发布帖子
  - POST `/posts/{id}/like/` - 点赞帖子
  - GET `/posts/{id}/comments/` - 帖子评论
  - POST `/posts/{id}/comments/` - 发表评论

- **通知和动态**
  - GET `/leaderboard/` - 排行榜
  - GET `/notifications/` - 通知列表
  - GET `/activity-feed/` - 活动流

#### 游戏化模块 `/api/gamification/` ⏳
- **任务系统**
  - GET `/quests/` - 任务列表
  - POST `/quests/{id}/start/` - 开始任务
  - POST `/quests/{id}/progress/` - 更新任务进度

- **商店系统**
  - GET `/shop/items/` - 商店商品
  - POST `/shop/purchase/` - 购买商品

- **库存系统**
  - GET `/inventory/` - 我的库存
  - POST `/inventory/{id}/equip/` - 装备物品

- **每日奖励**
  - GET `/daily-reward/status/` - 每日奖励状态
  - POST `/daily-reward/claim/` - 领取每日奖励

- **���就系统**
  - GET `/achievements/` - 成就列表

#### 进度追踪模块 `/api/progress/` ⏳
- GET `/overview/` - 进度总览
- GET `/streak/` - 打卡记录
- GET `/plans/daily/` - 每日计划

---

## 核心算法实现详解
    - title
    - type (academic/general)
    - level (1-3)
    - content (text)
    - word_count
    - topics (JSON)
    - questions (JSON)
    - answers (JSON)
    - time_limit (默认20分钟)

class ReadingPractice(models.Model):
    """阅读练习记录"""
    - id (UUID)
    - user (FK)
    - passage (FK)
    - score (0-9)
    - correct_answers
    - total_questions
    - duration (秒)
    - user_answers (JSON)
    - feedback (JSON)
```

#### 2. 写作模块 (apps/writing/models.py)
```python
class WritingTask(models.Model):
    """写作任务"""
    - task_type (1: Task 1, 2: Task 2)
    - category (opinion/problem-solution/discussion)
    - prompt
    - requirements (JSON)
    - sample_answer (JSON)
    - key_vocabulary (JSON)
    - grammar_patterns (JSON)
    - time_limit (40分钟)

class WritingSubmission(models.Model):
    """写作提交"""
    - user (FK)
    - task (FK)
    - content (text)
    - word_count
    - duration
    - ai_feedback (JSON)
    - overall_score (0-9)
    - task_achievement_score
    - coherence_cohesion_score
    - lexical_resource_score
    - grammar_accuracy_score
    - suggestions (JSON)
```

#### 3. 口语模块 (apps/speaking/models.py)
```python
class SpeakingTopic(models.Model):
    """口语话题"""
    - part (1/2/3)
    - title
    - description
    - sample_answer
    - key_vocabulary (JSON)

class SpeakingPractice(models.Model):
    """口语练习记录"""
    - user (FK)
    - topic (FK)
    - transcription (text)
    - audio_url
    - duration
    - scores (JSON)
    - feedback (JSON)
```

#### 4. 听力模块 (apps/listening/models.py)
```python
class ListeningMaterial(models.Model):
    """听力材料"""
    - title
    - type (conversation/lecture/news)
    - level
    - accent (British/American/Australian)
    - audio_url
    - transcript
    - duration
    - questions (JSON)
    - answers (JSON)

class ListeningPractice(models.Model):
    """听力练习记录"""
    - user (FK)
    - material (FK)
    - score
    - user_answers (JSON)
    - duration
```

#### 5. 社交功能 (apps/social/models.py)
```python
class Friendship(models.Model):
    """好友关系"""
    - user (FK)
    - friend (FK)
    - status (pending/accepted/blocked)

class StudyGroup(models.Model):
    """学习小组"""
    - name
    - description
    - creator (FK)
    - avatar_url
    - max_members (默认50)
    - is_public
    - invite_code (unique)
    - tags (JSON)
    - goals (JSON)

class GroupMember(models.Model):
    """小组成员"""
    - group (FK)
    - user (FK)
    - role (member/moderator/admin)

class GroupPost(models.Model):
    """小组帖子"""
    - group (FK)
    - user (FK)
    - content
    - attachments (JSON)
    - likes_count
    - comments_count
    - is_pinned

class PostComment(models.Model):
    """帖子评论"""
    - post (FK)
    - user (FK)
    - content

class Notification(models.Model):
    """通知"""
    - user (FK)
    - type (friend_request/friend_accepted/group_invite等)
    - title
    - message
    - data (JSON)
    - is_read
    - action_url

class ActivityFeed(models.Model):
    """活动流"""
    - user (FK)
    - activity_type
    - description
    - metadata (JSON)
    - is_public
```

#### 6. 游戏化系统 (apps/gamification/models.py)
```python
class Achievement(models.Model):
    """成就"""
    - user (FK)
    - achievement_type
    - title
    - description
    - badge_icon
    - reward_xp
    - reward_coins

class Quest(models.Model):
    """任务"""
    - user (FK)
    - quest_type (daily/weekly/story)
    - title
    - description
    - objectives (JSON)
    - progress
    - progress_target
    - reward_xp
    - reward_coins

class RewardItem(models.Model):
    """奖励物品"""
    - name
    - type (consumable/boost/badge/title/avatar_frame/theme)
    - price (coins)
    - description
    - icon_url

class UserInventory(models.Model):
    """用户库存"""
    - user (FK)
    - item (FK)
    - quantity
    - is_equipped

class LeaderboardEntry(models.Model):
    """排行榜条目"""
    - user (FK)
    - category (overall_xp/vocabulary_master等)
    - rank
    - score
    - period (2024-W01/2024-01/all-time)

class StudySession(models.Model):
    """学习会话"""
    - group (FK)
    - host (FK)
    - title
    - description
    - scheduled_at
    - duration_minutes
    - meeting_link
    - status (scheduled/in_progress/completed/cancelled)

class SessionParticipant(models.Model):
    """会话参与者"""
    - session (FK)
    - user (FK)
    - status (registered/attended/missed)
```

#### 7. 进度追踪 (apps/progress/models.py)
```python
class DailyPlan(models.Model):
    """每日计划"""
    - user (FK)
    - date
    - vocabulary_goal
    - reading_goal
    - writing_goal
    - speaking_goal
    - listening_goal
    - is_completed

class LearningSession(models.Model):
    """学习会话记录"""
    - user (FK)
    - session_type
    - start_time
    - end_time
    - duration
    - xp_earned
    - coins_earned
```

### 后端 - API实现 (80+端点)

#### 认证API (apps/authentication/views.py)
```python
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/refresh
POST   /api/auth/logout
GET    /api/auth/me
PUT    /api/auth/profile
```

#### 词汇API (apps/vocabulary/views.py)
```python
GET    /api/vocabulary/
GET    /api/vocabulary/{id}/
GET    /api/vocabulary/today/learning/
POST   /api/vocabulary/{id}/learn/
GET    /api/vocabulary/stats/
```

#### 阅读API (apps/reading/views.py)
```python
GET    /api/reading/passages/
GET    /api/reading/passages/{id}/
GET    /api/reading/practice/random/
POST   /api/reading/practice/
GET    /api/reading/stats/
```

#### 写作API (apps/writing/views.py)
```python
GET    /api/writing/tasks/
GET    /api/writing/tasks/{id}/
GET    /api/writing/practice/random/
POST   /api/writing/submit/
GET    /api/writing/submissions/
GET    /api/writing/stats/
```

#### 口语API (apps/speaking/views.py)
```python
GET    /api/speaking/topics/
GET    /api/speaking/practice/random/
POST   /api/speaking/practice/
GET    /api/speaking/stats/
```

#### 听力API (apps/listening/views.py)
```python
GET    /api/listening/materials/
POST   /api/listening/practice/
GET    /api/listening/stats/
```

#### 社交API (apps/social/views.py)
```python
# 好友管理
GET    /api/social/users/search/
GET    /api/social/friends/
POST   /api/social/friends/request/
GET    /api/social/friends/requests/
POST   /api/social/friends/requests/{id}/respond/
DELETE /api/social/friends/{friendId}/

# 学习小组
POST   /api/social/groups/
GET    /api/social/groups/
GET    /api/social/groups/my/
GET    /api/social/groups/{id}/
POST   /api/social/groups/{id}/join/
POST   /api/social/groups/{id}/leave/
GET    /api/social/groups/{id}/members/

# 小组讨论
GET    /api/social/groups/{id}/posts/
POST   /api/social/groups/{id}/posts/
POST   /api/social/posts/{id}/like/
GET    /api/social/posts/{id}/comments/
POST   /api/social/posts/{id}/comments/

# 通知和动态
GET    /api/social/leaderboard/
GET    /api/social/notifications/
GET    /api/social/activity-feed/
```

#### 游戏化API (apps/gamification/views.py)
```python
GET    /api/gamification/quests/
POST   /api/gamification/quests/{id}/start/
POST   /api/gamification/quests/{id}/progress/

GET    /api/gamification/shop/items/
POST   /api/gamification/shop/purchase/

GET    /api/gamification/inventory/
POST   /api/gamification/inventory/{id}/equip/

GET    /api/gamification/daily-reward/status/
POST   /api/gamification/daily-reward/claim/

GET    /api/gamification/achievements/
```

#### 进度API (apps/progress/views.py)
```python
GET    /api/progress/overview/
GET    /api/progress/streak/
GET    /api/plans/daily/
```

### 核心算法实现

#### 1. 间隔重复算法 (utils/spaced_repetition.py)
```python
def calculate_next_review_date(correct: bool, review_count: int) -> date:
    """
    计算下次复习日期

    第1次正确 → 1天后
    第2次正��� → 3天后
    第3次正确 → 7天后
    第4次正确 → 14天后
    第5次正确 → 30天后
    第6次正确 → 60天后
    错误 → 1天后（重新开始）
    """
    if not correct:
        return date.today() + timedelta(days=1)

    intervals = [1, 3, 7, 14, 30, 60]
    index = min(review_count, len(intervals) - 1)
    return date.today() + timedelta(days=intervals[index])
```

#### 2. AI写作评分引擎 (utils/ai_scoring.py)
```python
def score_writing(content: str, task: WritingTask, task_type: int) -> dict:
    """
    AI写作评分 - 四维评分体系

    1. Task Achievement (任务完成度) 0-9分
       - 字数检查
       - 段落结构
       - 关键词覆盖度

    2. Coherence & Cohesion (连贯性) 0-9分
       - 过渡词使用
       - 段落组织
       - 句子长度多样性

    3. Lexical Resource (词汇资源) 0-9分
       - 词汇多样性
       - 平均词长
       - 复杂词汇比例

    4. Grammatical Range & Accuracy (语法准确性) 0-9分
       - 句型多样性
       - 被动语态检测
       - 条件句检测
       - 复杂句识别

    返回:
    {
        'overall_score': float,
        'task_achievement_score': float,
        'coherence_cohesion_score': float,
        'lexical_resource_score': float,
        'grammar_accuracy_score': float,
        'feedback': dict,
        'suggestions': list
    }
    """
```

### 前端实现

#### Vue3项目结构
```
frontend/
├── src/
│   ├── views/              # 11个页面组件
│   │   ├── auth/
│   │   │   ├── Login.vue
│   │   │   └── Register.vue
│   │   ├── Dashboard.vue
│   │   ├── Vocabulary.vue
│   │   ├── Reading.vue
│   │   ├── Writing.vue
│   │   ├── Speaking.vue
│   │   ├── Listening.vue
│   │   ├── Progress.vue
│   │   ├── Games.vue
│   │   └── Profile.vue
│   │
│   ├── components/         # 共用组件
│   │   ├── layout/
│   │   │   ├── AppHeader.vue
│   │   │   ├── AppSidebar.vue
│   │   │   └── AppFooter.vue
│   │   ├── common/
│   │   │   ├── Button.vue
│   │   │   ├── Card.vue
│   │   │   └── Loading.vue
│   │   └── features/
│   │       ├── VocabularyCard.vue
│   │       ├── ProgressChart.vue
│   ���       └── LeaderboardTable.vue
│   │
│   ├── stores/             # Pinia状态管理
│   │   ├── auth.ts
│   │   ├── vocabulary.ts
│   │   ├── progress.ts
│   │   └── gamification.ts
│   │
│   ├── router/             # Vue Router
│   │   └── index.ts
│   │
│   ├── api/                # API服务层
│   │   ├── client.ts       # Axios配置
│   │   ├── auth.ts
│   │   ├── vocabulary.ts
│   │   ├── reading.ts
│   │   ├── writing.ts
│   │   ├── speaking.ts
│   │   ├── listening.ts
│   │   ├── social.ts
│   │   ├── gamification.ts
│   │   └── progress.ts
│   │
│   ├── types/              # TypeScript类型定义
│   │   ├── user.ts
│   │   ├── vocabulary.ts
│   │   ├── reading.ts
│   │   ├── writing.ts
│   │   └── api.ts
│   │
│   ├── utils/              # 工具函数
│   │   ├── storage.ts
│   │   ├── format.ts
│   │   └── validation.ts
│   │
│   ├── App.vue
│   └── main.ts
│
├── public/
├── package.json
├── vite.config.ts
├── tsconfig.json
└── tailwind.config.js
```

## 快速开始

### 前置要求
- Python 3.9+
- Node.js 18+
- PostgreSQL 14+ (或使用SQLite开发)
- Redis 6+ (可选)

### 后端安装

```bash
cd backend

# 1. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 4. 运行迁移
python manage.py makemigrations
python manage.py migrate

# 5. 创建超级用户
python manage.py createsuperuser

# 6. 启动开发服务器
python manage.py runserver
```

### 前端安装

```bash
cd frontend

# 1. 安装依赖
npm install

# 2. 启动开发服务器
npm run dev
```

## 下一步工作

1. **完成所有Django模型** (优先级:高)
2. **实现所有API端点** (优先级:高)
3. **实现AI评分引擎** (优先级:中)
4. **实现间隔重复算法** (优先级:高)
5. **创建Vue3前端项目** (优先级:高)
6. **实现前端页面组件** (优先级:中)
7. **集成测试和部署** (优先级:低)

## 开发建议

1. **使用代码生成器**：由于项目规模大，建议使用脚本批量生成模型、序列化器和视图
2. **模块化开发**：优先完成认证→词汇→阅读→写作等核心模块
3. **API测试**：使用Django REST Framework的浏览器界面或Postman测试
4. **前后端联调**：后端API完成后再开始前端开发
5. **数据库设计审查**：确保所有外键关系和索引正确

## 资源和文档

- Django文档: https://docs.djangoproject.com/
- DRF文档: https://www.django-rest-framework.org/
- Vue 3文档: https://vuejs.org/
- Pinia文档: https://pinia.vuejs.org/
- TypeScript文档: https://www.typescriptlang.org/

---

**版本**: v1.0
**最后更新**: 2025-11-17
**状态**: 开发中
