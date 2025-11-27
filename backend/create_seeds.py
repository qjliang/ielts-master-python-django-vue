"""创建种子数据"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.vocabulary.models import Vocabulary
from apps.reading.models import ReadingPassage
from apps.writing.models import WritingTask


def create_vocabulary_seeds():
    """创建词汇种子数据"""
    print("创建词汇数据...")

    vocabularies = [
        {
            'word': 'significant',
            'meaning': '重要的；显著的',
            'definition': 'Important or noticeable',
            'pronunciation': '/sɪɡˈnɪfɪkənt/',
            'category': 'academic',
            'difficulty': 2,
            'example_sentences': [
                'This is a significant achievement in medical research.',
                'There has been a significant increase in sales.',
                'The results are statistically significant.'
            ],
            'synonyms': ['important', 'considerable', 'notable', 'substantial'],
            'antonyms': ['insignificant', 'trivial', 'minor'],
            'collocations': ['significant impact', 'significant difference', 'statistically significant'],
            'word_forms': {
                'noun': 'significance',
                'adverb': 'significantly'
            }
        },
        {
            'word': 'facilitate',
            'meaning': '促进；使便利',
            'definition': 'To make an action or process easier',
            'pronunciation': '/fəˈsɪlɪteɪt/',
            'category': 'academic',
            'difficulty': 3,
            'example_sentences': [
                'The new software will facilitate data analysis.',
                'Technology facilitates communication across distances.',
                'The meeting was facilitated by an expert mediator.'
            ],
            'synonyms': ['assist', 'aid', 'help', 'enable'],
            'antonyms': ['hinder', 'obstruct', 'impede'],
            'collocations': ['facilitate learning', 'facilitate communication', 'facilitate discussion'],
            'word_forms': {
                'noun': 'facilitation',
                'adjective': 'facilitative',
                'noun_person': 'facilitator'
            }
        },
        {
            'word': 'ambiguous',
            'meaning': '模棱两可的；含糊不清的',
            'definition': 'Open to more than one interpretation; not clear',
            'pronunciation': '/æmˈbɪɡjuəs/',
            'category': 'academic',
            'difficulty': 3,
            'example_sentences': [
                'The instructions were ambiguous and caused confusion.',
                'Her answer was deliberately ambiguous.',
                'The meaning of the poem is ambiguous.'
            ],
            'synonyms': ['unclear', 'vague', 'equivocal', 'cryptic'],
            'antonyms': ['clear', 'unambiguous', 'explicit'],
            'collocations': ['ambiguous statement', 'ambiguous language', 'morally ambiguous'],
            'word_forms': {
                'noun': 'ambiguity',
                'adverb': 'ambiguously'
            }
        },
        {
            'word': 'collaborate',
            'meaning': '合作；协作',
            'definition': 'To work jointly with others',
            'pronunciation': '/kəˈlæbəreɪt/',
            'category': 'general',
            'difficulty': 2,
            'example_sentences': [
                'Scientists from different countries collaborated on this project.',
                'We need to collaborate more effectively.',
                'The two companies are collaborating on a new product.'
            ],
            'synonyms': ['cooperate', 'work together', 'team up'],
            'antonyms': ['compete', 'oppose'],
            'collocations': ['collaborate with', 'collaborate on', 'closely collaborate'],
            'word_forms': {
                'noun': 'collaboration',
                'adjective': 'collaborative',
                'noun_person': 'collaborator'
            }
        },
        {
            'word': 'resilient',
            'meaning': '有韧性的；能迅速恢复的',
            'definition': 'Able to recover quickly from difficulties',
            'pronunciation': '/rɪˈzɪliənt/',
            'category': 'general',
            'difficulty': 3,
            'example_sentences': [
                'Children are often more resilient than adults.',
                'The economy has proven to be resilient.',
                'She showed remarkable resilience after the tragedy.'
            ],
            'synonyms': ['flexible', 'adaptable', 'tough', 'strong'],
            'antonyms': ['fragile', 'weak', 'vulnerable'],
            'collocations': ['resilient economy', 'emotionally resilient', 'highly resilient'],
            'word_forms': {
                'noun': 'resilience',
                'adverb': 'resiliently'
            }
        }
    ]

    created_count = 0
    for vocab_data in vocabularies:
        vocab, created = Vocabulary.objects.get_or_create(
            word=vocab_data['word'],
            defaults=vocab_data
        )
        if created:
            created_count += 1

    print(f"✅ 创建了 {created_count} 个词汇")


def create_reading_seeds():
    """创建阅读文章种子数据"""
    print("创建阅读文章数据...")

    passages = [
        {
            'title': 'The Impact of Climate Change on Polar Bears',
            'type': 'academic',
            'level': 2,
            'content': '''Polar bears are among the most iconic species affected by climate change. As Arctic sea ice continues to diminish due to rising global temperatures, these magnificent creatures face unprecedented challenges to their survival.

Sea ice is crucial for polar bears as it serves as their primary hunting platform. They rely on ice to hunt seals, their main prey. When the ice melts earlier in spring and forms later in autumn, polar bears have less time to hunt and build up the fat reserves they need to survive the ice-free season.

Research shows that the average body condition of polar bears has declined in recent decades. Female polar bears in particular are affected, as they need substantial fat reserves to sustain themselves and their cubs during the denning period when they don't eat for months.

Scientists predict that if current trends continue, polar bear populations could decline by more than 30% by 2050. Some populations in southern regions may disappear entirely as their habitat becomes unsuitable.''',
            'word_count': 165,
            'topics': ['environment', 'wildlife', 'climate change'],
            'questions': [
                {
                    'id': 'q1',
                    'type': 'multiple_choice',
                    'question': 'What is the main threat to polar bears according to the passage?',
                    'options': [
                        'Hunting by humans',
                        'Loss of sea ice due to climate change',
                        'Lack of food in the Arctic',
                        'Competition with other predators'
                    ]
                },
                {
                    'id': 'q2',
                    'type': 'true_false',
                    'question': 'Female polar bears are particularly affected because they need fat reserves during denning.',
                    'options': ['True', 'False']
                },
                {
                    'id': 'q3',
                    'type': 'short_answer',
                    'question': 'What do polar bears primarily hunt?'
                }
            ],
            'answers': {
                'q1': 'Loss of sea ice due to climate change',
                'q2': 'True',
                'q3': 'seals'
            },
            'time_limit': 10
        }
    ]

    created_count = 0
    for passage_data in passages:
        passage, created = ReadingPassage.objects.get_or_create(
            title=passage_data['title'],
            defaults=passage_data
        )
        if created:
            created_count += 1

    print(f"✅ 创建了 {created_count} 篇阅读文章")


def create_writing_seeds():
    """创建写作任务种子数据"""
    print("创建写作任务数据...")

    tasks = [
        {
            'task_type': 2,
            'category': 'education',
            'difficulty': 2,
            'prompt': '''Some people believe that university students should be required to attend classes. Others believe that going to classes should be optional for students.

Which point of view do you agree with? Use specific reasons and details to support your answer.''',
            'requirements': '''Write an essay of at least 250 words.
- Present your opinion clearly
- Support your view with specific reasons and examples
- Organize your ideas logically
- Use appropriate academic vocabulary''',
            'sample_answer': '''I firmly believe that attending classes should be mandatory for university students for several important reasons.

Firstly, regular class attendance ensures that students receive comprehensive instruction and can interact directly with professors. Lectures provide structured learning experiences where complex concepts are explained systematically. When students miss classes, they not only lose valuable content but also miss opportunities to ask questions and clarify misunderstandings immediately.

Secondly, mandatory attendance promotes discipline and time management skills that are essential for future careers. The workplace requires punctuality and commitment, and university should prepare students for these expectations. Students who develop good attendance habits are more likely to succeed professionally.

Finally, class discussions and group activities are integral parts of learning that cannot be replicated through independent study. These collaborative experiences help students develop critical thinking and communication skills while learning from their peers' perspectives.

In conclusion, while some argue that optional attendance promotes independence, I believe the benefits of required class attendance far outweigh any perceived advantages of flexibility. Universities should maintain attendance policies to ensure students receive the full educational experience they are paying for.''',
            'key_vocabulary': [
                'mandatory', 'comprehensive', 'systematically', 'punctuality',
                'commitment', 'integral', 'collaborative', 'perspectives'
            ],
            'grammar_patterns': [
                'Present your opinion with: I firmly believe that...',
                'Use transitional phrases: Firstly, Secondly, Finally',
                'Support with examples: When students..., they...',
                'Conclude with: In conclusion...'
            ],
            'time_limit': 40
        },
        {
            'task_type': 2,
            'category': 'technology',
            'difficulty': 2,
            'prompt': '''Technology has greatly impacted the way people communicate with each other.

Do you think this is a positive or negative development? Give reasons for your answer and include relevant examples from your knowledge or experience.''',
            'requirements': '''Write an essay of at least 250 words.
- State your position clearly
- Provide balanced arguments
- Include specific examples
- Use cohesive devices''',
            'sample_answer': '''The proliferation of communication technology has fundamentally transformed human interaction, and I believe this development is largely positive, despite some drawbacks.

The primary advantage is the unprecedented connectivity technology provides. People can now maintain relationships across vast distances through video calls, instant messaging, and social media. This has particular significance for families separated by work or education, enabling them to share daily experiences despite physical distance.

Moreover, digital communication has democratized access to information and ideas. Social media platforms allow individuals to participate in global conversations and movements, fostering international understanding and cooperation on issues like climate change and human rights.

However, concerns about reduced face-to-face interaction are valid. Some people, particularly younger generations, may struggle with in-person social skills due to excessive reliance on digital communication. The quality of relationships might also suffer when interactions become primarily screen-based.

Despite these concerns, I maintain that technology's impact on communication is predominantly beneficial. The key lies in using technology mindfully to enhance rather than replace traditional communication. When used appropriately, modern communication tools enrich our ability to connect, learn, and collaborate.

In conclusion, while we must be aware of potential negative effects, technology has expanded our capacity for meaningful communication in ways that previous generations could never imagine.''',
            'key_vocabulary': [
                'proliferation', 'unprecedented', 'democratized', 'fostering',
                'predominantly', 'mindfully', 'enrich', 'capacity'
            ],
            'grammar_patterns': [
                'State position: I believe this development is...',
                'Present advantages: The primary advantage is...',
                'Acknowledge concerns: However, concerns about... are valid',
                'Conclude: In conclusion, while...'
            ],
            'time_limit': 40
        }
    ]

    created_count = 0
    for task_data in tasks:
        # 检查是否存在相同 prompt 的任务
        if not WritingTask.objects.filter(prompt=task_data['prompt']).exists():
            WritingTask.objects.create(**task_data)
            created_count += 1

    print(f"✅ 创建了 {created_count} 个写作任务")


def main():
    print("=" * 50)
    print("开始创建种子数据")
    print("=" * 50)

    create_vocabulary_seeds()
    create_reading_seeds()
    create_writing_seeds()

    print("=" * 50)
    print("✅ 所有种子数据创建完成！")
    print("=" * 50)


if __name__ == '__main__':
    main()
