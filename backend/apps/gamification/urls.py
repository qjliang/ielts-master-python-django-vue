"""Gamification URLs"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.gamification import views

app_name = 'gamification'

router = DefaultRouter()

# Achievement System
router.register(r'achievement-categories', views.AchievementCategoryViewSet, basename='achievement-categories')
router.register(r'achievements', views.AchievementViewSet, basename='achievements')
router.register(r'user-achievements', views.UserAchievementViewSet, basename='user-achievements')

# Quest System
router.register(r'quests', views.QuestViewSet, basename='quests')
router.register(r'user-quests', views.UserQuestViewSet, basename='user-quests')

# Reward & Inventory
router.register(r'reward-items', views.RewardItemViewSet, basename='reward-items')
router.register(r'inventory', views.UserInventoryViewSet, basename='inventory')
router.register(r'active-boosts', views.ActiveBoostViewSet, basename='active-boosts')

# Daily Rewards
router.register(r'daily-rewards', views.DailyRewardViewSet, basename='daily-rewards')

# Streak System
router.register(r'streak-history', views.StreakHistoryViewSet, basename='streak-history')

# Skill Path System
router.register(r'skill-paths', views.SkillPathViewSet, basename='skill-paths')
router.register(r'user-skill-paths', views.UserSkillPathViewSet, basename='user-skill-paths')

# Store System
router.register(r'store', views.StoreItemViewSet, basename='store')
router.register(r'purchase-history', views.PurchaseHistoryViewSet, basename='purchase-history')

# Activity Logs
router.register(r'activity-logs', views.ActivityLogViewSet, basename='activity-logs')

urlpatterns = [
    path('', include(router.urls)),
]

# 生成的 URL 路由:
#
# ==================== Achievement System ====================
# GET    /api/gamification/achievement-categories/         - 成就分类列表
# GET    /api/gamification/achievement-categories/{id}/    - 成就分类详情
#
# GET    /api/gamification/achievements/                   - 成就列表（可过滤：category, rarity）
# GET    /api/gamification/achievements/{id}/              - 成就详情
#
# GET    /api/gamification/user-achievements/              - 我的成就列表
# GET    /api/gamification/user-achievements/{id}/         - 我的成就详情
#
# ==================== Quest System ====================
# GET    /api/gamification/quests/                         - 任务列表（可过滤：type, difficulty）
# GET    /api/gamification/quests/{id}/                    - 任务详情
#
# GET    /api/gamification/user-quests/                    - 我的任务列表
# GET    /api/gamification/user-quests/{id}/               - 我的任务详情
# POST   /api/gamification/user-quests/activate/           - 激活任务
# POST   /api/gamification/user-quests/{id}/complete/      - 完成任务
#
# ==================== Reward & Inventory ====================
# GET    /api/gamification/reward-items/                   - 奖励物品列表（可过滤：type）
# GET    /api/gamification/reward-items/{id}/              - 奖励物品详情
#
# GET    /api/gamification/inventory/                      - 我的库存列表
# GET    /api/gamification/inventory/{id}/                 - 库存物品详情
# POST   /api/gamification/inventory/{id}/equip/           - 装备物品
# POST   /api/gamification/inventory/{id}/unequip/         - 卸下物品
#
# GET    /api/gamification/active-boosts/                  - 我的有效增益列表
# GET    /api/gamification/active-boosts/{id}/             - 增益详情
#
# ==================== Daily Rewards ====================
# GET    /api/gamification/daily-rewards/                  - 每日奖励列表
# GET    /api/gamification/daily-rewards/{id}/             - 每日奖励详情
# POST   /api/gamification/daily-rewards/claim/            - 领取今日奖励
#
# ==================== Streak System ====================
# GET    /api/gamification/streak-history/                 - 我的打卡历史
# POST   /api/gamification/streak-history/                 - 创建打卡记录
# GET    /api/gamification/streak-history/{id}/            - 打卡记录详情
# GET    /api/gamification/streak-history/current_streak/  - 当前连续打卡天数
#
# ==================== Skill Path System ====================
# GET    /api/gamification/skill-paths/                    - 技能路径列表（可过滤：skill）
# GET    /api/gamification/skill-paths/{id}/               - 技能路径详情
#
# GET    /api/gamification/user-skill-paths/               - 我的技能路径进度
# GET    /api/gamification/user-skill-paths/{id}/          - 技能路径进度详情
#
# ==================== Store System ====================
# GET    /api/gamification/store/                          - 商店商品列表（可过滤：type）
# GET    /api/gamification/store/{id}/                     - 商品详情
# POST   /api/gamification/store/purchase/                 - 购买商品
#
# GET    /api/gamification/purchase-history/               - 我的购买历史
# GET    /api/gamification/purchase-history/{id}/          - 购买记录详情
#
# ==================== Activity Logs ====================
# GET    /api/gamification/activity-logs/                  - 我的活动日志
# GET    /api/gamification/activity-logs/{id}/             - 活动日志详情
# GET    /api/gamification/activity-logs/summary/          - 活动汇总统计
