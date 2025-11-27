"""
Spaced Repetition Algorithm
SuperMemo-2 simplified implementation for IELTS vocabulary learning
"""

from datetime import date, timedelta
from typing import Tuple


class SpacedRepetition:
    """间隔重复算法类 - SuperMemo-2 简化版"""

    # 复习间隔天数 (按答对次数)
    INTERVALS = [1, 3, 7, 14, 30, 60]

    # 学习状态定义
    STATUS_NEW = 'new'
    STATUS_LEARNING = 'learning'
    STATUS_REVIEWING = 'reviewing'
    STATUS_MASTERED = 'mastered'

    @staticmethod
    def calculate_next_review_date(correct: bool, review_count: int, current_date: date = None) -> Tuple[date, str]:
        """
        计算下次复习日期

        Args:
            correct: 是否答对
            review_count: 已复习次数 (连续答对次数)
            current_date: 当前日期 (默认今天)

        Returns:
            (下次复习日期, 新的学习状态)

        Examples:
            第1次正确 → 1天后
            第2次正确 → 3天后
            第3次正确 → 7天后
            第4次正确 → 14天后
            第5次正确 → 30天后
            第6次正确 → 60天后
            答错 → 1天后 (重新开始)
        """
        if current_date is None:
            current_date = date.today()

        # 如果答错，重置为1天后，状态回到learning
        if not correct:
            next_date = current_date + timedelta(days=1)
            new_status = SpacedRepetition.STATUS_LEARNING
            return next_date, new_status

        # 如果答对，根据复习次数确定间隔
        index = min(review_count, len(SpacedRepetition.INTERVALS) - 1)
        interval_days = SpacedRepetition.INTERVALS[index]
        next_date = current_date + timedelta(days=interval_days)

        # 确定新的状态
        if review_count == 0:
            new_status = SpacedRepetition.STATUS_LEARNING
        elif review_count < 3:
            new_status = SpacedRepetition.STATUS_REVIEWING
        else:
            new_status = SpacedRepetition.STATUS_MASTERED

        return next_date, new_status

    @staticmethod
    def get_due_vocabulary(user_vocabulary_list: list, current_date: date = None) -> Tuple[list, list, list]:
        """
        获取到期需要复习的词汇

        Args:
            user_vocabulary_list: 用户词汇列表 (每个词汇应包含 next_review 和 status 字段)
            current_date: 当前日期 (默认今天)

        Returns:
            (新词列表, 学习中的词, 复习的词)
        """
        if current_date is None:
            current_date = date.today()

        new_words = []
        learning_words = []
        review_words = []

        for vocab in user_vocabulary_list:
            status = vocab.get('status', SpacedRepetition.STATUS_NEW)
            next_review = vocab.get('next_review')

            if status == SpacedRepetition.STATUS_NEW:
                new_words.append(vocab)
            elif next_review and next_review <= current_date:
                if status == SpacedRepetition.STATUS_LEARNING:
                    learning_words.append(vocab)
                else:
                    review_words.append(vocab)

        return new_words, learning_words, review_words

    @staticmethod
    def calculate_daily_target(new_words_count: int = 20, review_multiplier: float = 1.5) -> dict:
        """
        计算每日学习目标

        Args:
            new_words_count: 每日新词数量
            review_multiplier: 复习倍数 (通常复习词数是新词的1.5倍)

        Returns:
            包含每日目标的字典
        """
        review_words_count = int(new_words_count * review_multiplier)

        return {
            'new_words': new_words_count,
            'review_words': review_words_count,
            'total': new_words_count + review_words_count
        }

    @staticmethod
    def get_retention_rate(correct_count: int, total_count: int) -> float:
        """
        计算记忆保持率

        Args:
            correct_count: 答对��量
            total_count: 总数量

        Returns:
            记忆保持率 (0-1之间)
        """
        if total_count == 0:
            return 0.0
        return correct_count / total_count

    @staticmethod
    def should_review_today(last_review_date: date, review_count: int, current_date: date = None) -> bool:
        """
        判断今天是否应该复习

        Args:
            last_review_date: 上次复习日期
            review_count: 复习次数
            current_date: 当前日期 (默认今天)

        Returns:
            是否应该复习
        """
        if current_date is None:
            current_date = date.today()

        index = min(review_count, len(SpacedRepetition.INTERVALS) - 1)
        interval_days = SpacedRepetition.INTERVALS[index]
        next_review_date = last_review_date + timedelta(days=interval_days)

        return current_date >= next_review_date


# 便捷函数
def calculate_next_review(correct: bool, review_count: int) -> Tuple[date, str]:
    """
    便捷的计算下次复习日期函数

    Args:
        correct: 是否答对
        review_count: 已复习次数

    Returns:
        (下次复习日期, 新的学习状态)
    """
    return SpacedRepetition.calculate_next_review_date(correct, review_count)


def get_daily_target(new_words: int = 20) -> dict:
    """
    便捷的获取每日学习目标函数

    Args:
        new_words: 每日新词数量

    Returns:
        包含每日目标的字典
    """
    return SpacedRepetition.calculate_daily_target(new_words)
