# IELTS Master Django+Vue3 项目启动指南

## 📋 项目状态

**当前完成度**: 约 50%

### ✅ 已完成模块
- 认证模块 (完整的 API)
- 词汇模块 (完整的 API + 间隔重复算法)
- 阅读模块 (完整的 API + 自动评分)
- 写作模块 (完整的 API + AI评分引擎)
- 数据库迁移 (所有9个应用)
- 种子数据 (词汇、阅读、写作示例)

### ⏳ 待完成模块
- 口语模块 API
- 听力模块 API
- 社交模块 API
- 游戏化模块 API
- 进度追踪模块 API
- Vue3 前端

---

## 🚀 快速启动

### 1. 启动 Django 后端

```bash
cd backend

# 激活虚拟环境
source venv/bin/activate

# 启动开发服务器
python manage.py runserver 8000
```

服务器将在 `http://localhost:8000` 启动

### 2. 访问管理后台

- URL: http://localhost:8000/admin/
- 用户名: `admin`
- 密码: `admin123456`

### 3. 访问 API 文档

- Swagger UI: http://localhost:8000/api/docs/
- OpenAPI Schema: http://localhost:8000/api/schema/

---

## 🔑 超级用户信息

已创建的管理员账户：

```
用户名: admin
邮箱: admin@ielts-master.com
密码: admin123456
```

---

## 📊 种子数据

已创建以下测试数据：

### 词汇 (5个)
- significant (重要的)
- facilitate (促进)
- ambiguous (模棱两可的)
- collaborate (合作)
- resilient (有韧性的)

### 阅读文章 (1篇)
- "The Impact of Climate Change on Polar Bears"
- 包含3道练习题（选择题、判断题、简答题）

### 写作任务 (2个)
- Task 2: 大学生是否应该强制上课
- Task 2: 科技对沟通的影响

---

## 🌐 API 端点总览

### 认证模块 `/api/auth/`

| 方法 | 端点 | 功能 | 需要认证 |
|------|------|------|----------|
| POST | `/register/` | 用户注册 | ❌ |
| POST | `/login/` | 用户登录 | ❌ |
| POST | `/logout/` | 用户登出 | ✅ |
| GET | `/me/` | 获取当前用户信息 | ✅ |
| PUT | `/profile/` | 更新用户资料 | ✅ |
| PUT | `/profile/gamification/` | 更新游戏化资料 | ✅ |
| POST | `/change-password/` | 修改密码 | ✅ |
| POST | `/refresh/` | 刷新令牌 | ❌ |

### 词汇模块 `/api/vocabulary/`

| 方法 | 端点 | 功能 | 需要认证 |
|------|------|------|----------|
| GET | `/words/` | 词汇列表 | ❌ |
| GET | `/words/{id}/` | 词汇详情 | ❌ |
| GET | `/words/today_learning/` | 今日学习任务 | ✅ |
| POST | `/words/{id}/learn/` | 学习/复习单词 | ✅ |
| GET | `/words/stats/` | 学习统计 | ✅ |
| GET | `/words/my_progress/` | 我的学习进度 | ✅ |

### 阅读模块 `/api/reading/`

| 方法 | 端点 | 功能 | 需要认证 |
|------|------|------|----------|
| GET | `/passages/` | 文章列表 | ❌ |
| GET | `/passages/{id}/` | 文章详情 | ❌ |
| GET | `/passages/random/` | 随机文章 | ❌ |
| POST | `/passages/{id}/submit_practice/` | 提交练习 | ✅ |
| GET | `/passages/my_practices/` | 我的练习记录 | ✅ |
| GET | `/passages/stats/` | 阅读统计 | ✅ |

### 写作模块 `/api/writing/`

| 方法 | 端点 | 功能 | 需要认证 |
|------|------|------|----------|
| GET | `/tasks/` | 任务列表 | ❌ |
| GET | `/tasks/{id}/` | 任务详情 | ❌ |
| GET | `/tasks/random/` | 随机任务 | ❌ |
| POST | `/submissions/` | 提交写作 (自动AI评分) | ✅ |
| GET | `/submissions/` | 我的提交列表 | ✅ |
| GET | `/submissions/stats/` | 写作统计 | ✅ |
| GET | `/submissions/{id}/feedback/` | 详细AI反馈 | ✅ |

---

## 🧪 API 测试示例

### 1. 用户注册

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password2": "TestPass123!",
    "full_name": "测试用户",
    "target_band": 7.5
  }'
```

### 2. 用户登录

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123!"
  }'
```

返回示例：
```json
{
  "user": {
    "id": "...",
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "测试用户"
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1...",
    "access": "eyJ0eXAiOiJKV1..."
  },
  "message": "登录成功"
}
```

### 3. 获取词汇列表

```bash
curl http://localhost:8000/api/vocabulary/words/
```

### 4. 学习单词 (需要认证)

```bash
curl -X POST http://localhost:8000/api/vocabulary/words/{word_id}/learn/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {your_access_token}" \
  -d '{
    "correct": true,
    "difficulty_rating": 2
  }'
```

### 5. 提交阅读练习 (需要认证)

```bash
curl -X POST http://localhost:8000/api/reading/passages/{passage_id}/submit_practice/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {your_access_token}" \
  -d '{
    "user_answers": {
      "q1": "Loss of sea ice due to climate change",
      "q2": "True",
      "q3": "seals"
    },
    "duration": 600
  }'
```

### 6. 提交写作 (自动AI评分，需要认证)

```bash
curl -X POST http://localhost:8000/api/writing/submissions/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer {your_access_token}" \
  -d '{
    "task_id": "{task_id}",
    "content": "Your essay content here...",
    "duration": 2400
  }'
```

---

## 📁 项目结构

```
backend/
├── apps/
│   ├── authentication/      ✅ 完成 (Serializers + Views + URLs)
│   ├── vocabulary/          ✅ 完成 (Serializers + Views + URLs)
│   ├── reading/            ✅ 完成 (Serializers + Views + URLs)
│   ├── writing/            ✅ 完成 (Serializers + Views + URLs)
│   ├── speaking/           ⏳ 模型完成，API待开发
│   ├── listening/          ⏳ 模型完成，API待开发
│   ├── social/             ⏳ 模型完成，API待开发
│   ├── gamification/       ⏳ 模型完成，API待开发
│   └── progress/           ⏳ 模型完成，API待开发
├── utils/
│   ├── ai_scoring.py       ✅ AI写作评分引擎
│   └── spaced_repetition.py ✅ 间隔重复算法
├── config/
│   ├── settings.py         ✅ Django配置
│   └── urls.py            ✅ 主路由配置
├── db.sqlite3             ✅ 数据库 (已迁移)
├── manage.py
├── create_superuser.py    ✅ 超级用户创建脚本
└── create_seeds.py        ✅ 种子数据脚本
```

---

## 🎯 核心功能亮点

### 1. 间隔重复算法 (Spaced Repetition)

词汇学习使用 SuperMemo-2 简化版算法：
- 复习间隔：1天 → 3天 → 7天 → 14天 → 30天 → 60天
- 学习状态：new → learning → reviewing → mastered
- 自动计算下次复习时间
- 智能每日学习目标

### 2. AI 写作评分引擎

IELTS 写作四维评分系统：
- **Task Achievement** (任务完成度)
- **Coherence & Cohesion** (连贯性)
- **Lexical Resource** (词汇资源)
- **Grammar Accuracy** (语法准确性)

### 3. 自动阅读评分

- 支持多种题型（选择题、判断题、填空题）
- 自动计算准确率和分数
- 生成个性化反馈

### 4. 游戏化系统

- 经验值和等级系统
- 学习打卡和连续天数
- 成就和徽章系统
- 虚拟货币和商店

---

## 🔧 开发工具

### 重新创建迁移

```bash
python manage.py makemigrations
python manage.py migrate
```

### 创建新的超级用户

```bash
python create_superuser.py
```

### 重新创建种子数据

```bash
python create_seeds.py
```

### Django Shell

```bash
python manage.py shell
```

### 检查项目配置

```bash
python manage.py check
```

---

## 📝 待完成任务

### 优先级 ★★★★★ (高优先级)

1. **完成剩余模块 API**
   - 口语模块 (Serializers + Views + URLs)
   - 听力模块 (Serializers + Views + URLs)
   - 社交模块 (Serializers + Views + URLs)
   - 游戏化模块 (Serializers + Views + URLs)
   - 进度追踪模块 (Serializers + Views + URLs)

2. **添加更多种子数据**
   - 至少50个词汇
   - 10篇阅读文章
   - 20个写作任务
   - 口语话题
   - 听力材料

### 优先级 ★★★☆☆ (中等优先级)

3. **API 测试**
   - 编写单元测试
   - API 端到端测试
   - 性能测试

4. **创建 Vue3 前端**
   - 项目初始化
   - 路由配置
   - 状态管理 (Pinia)
   - 页面组件
   - API 集成

### 优先级 ★★☆☆☆ (低优先级)

5. **优化和部署**
   - PostgreSQL 配置
   - Redis 缓存
   - Celery 异步任务
   - Docker 容器化
   - 生产环境部署

---

## 📞 技术支持

如需继续开发或遇到问题，请参考：
- Django 官方文档: https://docs.djangoproject.com/
- DRF 官方文档: https://www.django-rest-framework.org/
- Vue 3 官方文档: https://vuejs.org/

---

**版本**: v1.0
**更新时间**: 2025-11-25
**完成度**: 约 50%
**状态**: 核心模块API已完成，可进行前后端联调测试

🚀 祝开发顺利！
