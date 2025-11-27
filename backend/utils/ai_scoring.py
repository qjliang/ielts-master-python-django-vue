"""
AI-powered Writing and Speaking Scoring System
This module provides intelligent scoring for IELTS writing and speaking tasks
"""

import re
from typing import Dict, List, Any


class AIScoring:
    """AI评分引擎类"""

    # 过渡词列表
    TRANSITION_WORDS = {
        'however', 'moreover', 'furthermore', 'nevertheless', 'therefore',
        'thus', 'consequently', 'additionally', 'similarly', 'alternatively',
        'meanwhile', 'nonetheless', 'hence', 'accordingly', 'besides',
        'conversely', 'likewise', 'otherwise', 'namely', 'indeed'
    }

    # 复杂词汇判断长度
    COMPLEX_WORD_LENGTH = 7

    @staticmethod
    def score_writing(content: str, task: Dict[str, Any], task_type: int) -> Dict[str, Any]:
        """
        评分写作作品

        Args:
            content: 文章内容
            task: 写作任务详情
            task_type: 任务类型 (1 或 2)

        Returns:
            包含详细评分和反馈的字典
        """
        word_count = len(content.strip().split())
        required_words = 150 if task_type == 1 else 250

        # 分析指标
        metrics = AIScoring._calculate_metrics(content, word_count)

        # 四维评分 (0-9分制)
        scores = {
            'task_achievement': AIScoring._score_task_achievement(content, task, task_type, metrics),
            'coherence_cohesion': AIScoring._score_coherence_cohesion(content, metrics),
            'lexical_resource': AIScoring._score_lexical_resource(content, metrics),
            'grammar_accuracy': AIScoring._score_grammar_accuracy(content, metrics)
        }

        # 计算总分 (四个维度的平均值)
        overall_score = sum(scores.values()) / 4

        # 生成详细反馈
        feedback = AIScoring._generate_writing_feedback(scores, metrics, required_words)

        # 生成改进建议
        suggestions = AIScoring._generate_suggestions(scores, metrics, required_words)

        return {
            'overall_score': round(overall_score, 1),
            'task_achievement_score': scores['task_achievement'],
            'coherence_cohesion_score': scores['coherence_cohesion'],
            'lexical_resource_score': scores['lexical_resource'],
            'grammar_accuracy_score': scores['grammar_accuracy'],
            'word_count': word_count,
            'metrics': metrics,
            'feedback': feedback,
            'suggestions': suggestions
        }

    @staticmethod
    def _calculate_metrics(content: str, word_count: int) -> Dict[str, Any]:
        """计算文本分析指标"""
        sentences = [s.strip() for s in re.split(r'[.!?]+', content) if s.strip()]
        paragraphs = [p.strip() for p in re.split(r'\n\n+', content) if p.strip()]
        words = re.findall(r'\b\w+\b', content)

        return {
            'word_count': word_count,
            'sentence_count': len(sentences),
            'paragraph_count': len(paragraphs),
            'avg_word_length': AIScoring._calculate_avg_word_length(content),
            'avg_sentence_length': word_count / max(1, len(sentences)),
            'complex_words': AIScoring._count_complex_words(content),
            'transition_words': AIScoring._count_transition_words(content),
            'vocabulary_diversity': AIScoring._calculate_vocabulary_diversity(content),
        }

    @staticmethod
    def _score_task_achievement(content: str, task: Dict[str, Any], task_type: int, metrics: Dict) -> float:
        """评分任务完成度"""
        score = 5.0  # 基础分

        # 字数奖励/惩罚
        required_words = 150 if task_type == 1 else 250
        if metrics['word_count'] >= required_words:
            score += 1.0
        elif metrics['word_count'] >= required_words * 0.9:
            score += 0.5
        else:
            score -= 1.0

        # 段落结构
        expected_paragraphs = 3 if task_type == 1 else 4
        if metrics['paragraph_count'] >= expected_paragraphs:
            score += 1.0
        elif metrics['paragraph_count'] >= expected_paragraphs - 1:
            score += 0.5

        # 内容相关性 (关键词匹配)
        prompt = task.get('prompt', '')
        prompt_words = re.findall(r'\b\w{4,}\b', prompt.lower())
        content_lower = content.lower()
        keyword_matches = sum(1 for word in prompt_words if word in content_lower)
        keyword_score = min(1.5, (keyword_matches / max(1, len(prompt_words))) * 1.5)
        score += keyword_score

        return min(9.0, max(1.0, round(score, 1)))

    @staticmethod
    def _score_coherence_cohesion(content: str, metrics: Dict) -> float:
        """评分连贯性与衔接"""
        score = 5.0

        # 段落组织
        if metrics['paragraph_count'] >= 3:
            score += 1.0

        # 过渡词使用
        transition_score = min(1.5, metrics['transition_words'] * 0.15)
        score += transition_score

        # 句子长度多样性 (良好范围: 15-25词)
        avg_len = metrics['avg_sentence_length']
        if 12 <= avg_len <= 30:
            score += 1.0
        elif 8 <= avg_len <= 35:
            score += 0.5

        # 逻辑流畅性 (引言/结论关键词检查)
        has_intro = bool(re.search(r'\b(introduction|firstly|to begin with|first of all)\b', content, re.I))
        has_conclusion = bool(re.search(r'\b(conclusion|in conclusion|to conclude|finally|in summary)\b', content, re.I))
        if has_intro and has_conclusion:
            score += 1.0
        elif has_intro or has_conclusion:
            score += 0.5

        return min(9.0, max(1.0, round(score, 1)))

    @staticmethod
    def _score_lexical_resource(content: str, metrics: Dict) -> float:
        """评分词汇资源"""
        score = 5.0

        # 词汇多样性
        diversity_score = min(2.0, metrics['vocabulary_diversity'] * 4)
        score += diversity_score

        # 平均词长 (表明词汇复杂度)
        if metrics['avg_word_length'] >= 5.0:
            score += 1.0
        elif metrics['avg_word_length'] >= 4.5:
            score += 0.5

        # 复杂/学术词汇使用
        complex_word_ratio = metrics['complex_words'] / max(1, metrics['word_count'])
        complex_score = min(1.5, complex_word_ratio * 10)
        score += complex_score

        return min(9.0, max(1.0, round(score, 1)))

    @staticmethod
    def _score_grammar_accuracy(content: str, metrics: Dict) -> float:
        """评分语法准确性"""
        score = 5.0

        # 句子多样性
        sentence_variety = metrics['sentence_count'] / max(1, metrics['paragraph_count'])
        if 3 <= sentence_variety <= 6:
            score += 1.0
        elif 2 <= sentence_variety <= 7:
            score += 0.5

        # 检查常见语法结构
        has_passive = bool(re.search(r'\b(was|were|is|are|been)\s+\w+ed\b', content, re.I))
        has_conditionals = bool(re.search(r'\b(if|would|could|should|might)\b', content, re.I))
        has_complex = bool(re.search(r'\b(although|however|whereas|despite|nevertheless)\b', content, re.I))

        if has_passive:
            score += 0.5
        if has_conditionals:
            score += 0.5
        if has_complex:
            score += 1.0

        # 标点符号使用
        has_punctuation = bool(re.search(r'[,;:\-—]', content))
        if has_punctuation:
            score += 0.5

        # 大写检查
        sentences = [s.strip() for s in re.split(r'[.!?]+', content) if s.strip()]
        properly_capitalized = sum(1 for s in sentences if re.match(r'^[A-Z]', s))
        if properly_capitalized / max(1, len(sentences)) > 0.8:
            score += 1.0

        return min(9.0, max(1.0, round(score, 1)))

    # ==================== Helper Functions ====================

    @staticmethod
    def _calculate_avg_word_length(content: str) -> float:
        """计算平均词长"""
        words = re.findall(r'\b\w+\b', content)
        if not words:
            return 0.0
        total_length = sum(len(word) for word in words)
        return total_length / len(words)

    @staticmethod
    def _count_complex_words(content: str) -> int:
        """计算复杂词汇数量 (7+字母)"""
        words = re.findall(r'\b\w+\b', content)
        return sum(1 for word in words if len(word) >= AIScoring.COMPLEX_WORD_LENGTH)

    @staticmethod
    def _count_transition_words(content: str) -> int:
        """计算过渡词数量"""
        words = set(re.findall(r'\b\w+\b', content.lower()))
        return len(words & AIScoring.TRANSITION_WORDS)

    @staticmethod
    def _calculate_vocabulary_diversity(content: str) -> float:
        """计算词汇多样性 (不重复词汇数 / 总词汇数)"""
        words = re.findall(r'\b\w+\b', content.lower())
        if not words:
            return 0.0
        unique_words = set(words)
        return len(unique_words) / len(words)

    @staticmethod
    def _generate_writing_feedback(scores: Dict[str, float], metrics: Dict, required_words: int) -> Dict[str, str]:
        """生成详细反馈"""
        feedback = {}

        # Task Achievement反馈
        if metrics['word_count'] >= required_words:
            feedback['task_achievement'] = f"Good word count ({metrics['word_count']} words). Your response is comprehensive."
        else:
            feedback['task_achievement'] = f"Word count is below requirement ({metrics['word_count']}/{required_words}). Try to develop your ideas more fully."

        # Coherence & Cohesion反馈
        if metrics['transition_words'] >= 5:
            feedback['coherence_cohesion'] = "Excellent use of cohesive devices and transition words."
        elif metrics['transition_words'] >= 3:
            feedback['coherence_cohesion'] = "Good use of cohesive devices. Consider adding more transition words."
        else:
            feedback['coherence_cohesion'] = "Limited use of cohesive devices. Use more linking words like 'however', 'moreover', 'furthermore'."

        # Lexical Resource反馈
        if metrics['vocabulary_diversity'] >= 0.6:
            feedback['lexical_resource'] = "Excellent vocabulary range and diversity."
        elif metrics['vocabulary_diversity'] >= 0.5:
            feedback['lexical_resource'] = "Good vocabulary usage. Try to avoid repetition."
        else:
            feedback['lexical_resource'] = "Limited vocabulary range. Try to use more varied and sophisticated words."

        # Grammar Accuracy反馈
        if scores['grammar_accuracy'] >= 7.0:
            feedback['grammar_accuracy'] = "Strong grammatical control with a good range of structures."
        elif scores['grammar_accuracy'] >= 6.0:
            feedback['grammar_accuracy'] = "Generally good grammar with some complex structures."
        else:
            feedback['grammar_accuracy'] = "Basic grammar control. Practice using more complex sentence structures."

        return feedback

    @staticmethod
    def _generate_suggestions(scores: Dict[str, float], metrics: Dict, required_words: int) -> List[Dict[str, Any]]:
        """生成改进建议"""
        suggestions = []

        # 基于分数生成建议
        if scores['coherence_cohesion'] < 6.5:
            suggestions.append({
                'category': 'Coherence & Cohesion',
                'priority': 'high',
                'suggestion': "Use more linking words like 'however', 'moreover', 'furthermore' to connect your ideas."
            })

        if metrics['vocabulary_diversity'] < 0.5:
            suggestions.append({
                'category': 'Lexical Resource',
                'priority': 'high',
                'suggestion': "Increase vocabulary variety by using synonyms and avoiding repetition."
            })

        if metrics['word_count'] < required_words:
            suggestions.append({
                'category': 'Task Achievement',
                'priority': 'critical',
                'suggestion': f"Aim for at least {required_words} words to fully address the task."
            })

        if metrics['avg_word_length'] < 4.5:
            suggestions.append({
                'category': 'Lexical Resource',
                'priority': 'medium',
                'suggestion': "Use more sophisticated vocabulary with longer, academic words."
            })

        if scores['grammar_accuracy'] < 6.0:
            suggestions.append({
                'category': 'Grammar',
                'priority': 'high',
                'suggestion': "Practice using complex sentences with subordinate clauses, passive voice, and conditionals."
            })

        return suggestions


# 便捷函数
def score_writing(content: str, task_dict: Dict[str, Any], task_type: int) -> Dict[str, Any]:
    """
    便捷的写作评分函数

    Args:
        content: 文章内容
        task_dict: 任务详情字典
        task_type: 任务类型 (1 或 2)

    Returns:
        评分结果字典
    """
    return AIScoring.score_writing(content, task_dict, task_type)
