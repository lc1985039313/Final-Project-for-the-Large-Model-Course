# evaluation.py - 系统评测脚本
import json
from agriculture_qa import load_knowledge_base, search_knowledge, ask_deepseek
import time


def run_evaluation():
    """运行评测"""
    print("开始系统评测...")

    # 加载知识库
    knowledge_base = load_knowledge_base()

    # 测试问题
    test_questions = [
        "玉米叶子发黄怎么办？",
        "水稻什么时候施肥？",
        "小麦的常见病虫害有哪些？",
        "如何种植番茄？",
        "果树修剪要注意什么？",
        "蔬菜大棚的温度怎么控制？",
        "农药使用要注意什么安全事项？",
        "有机肥和化肥有什么区别？",
        "农田灌溉的最佳时间是什么时候？",
        "如何识别水稻的稻瘟病？"
    ]

    results = []
    total_tokens = 0
    total_time = 0

    print(f"共有 {len(test_questions)} 个测试问题")
    print("=" * 60)

    for i, question in enumerate(test_questions, 1):
        print(f"测试 {i}/{len(test_questions)}: {question}")

        start_time = time.time()

        # 检索知识
        relevant = search_knowledge(question, knowledge_base)

        # 获取回答
        answer, tokens = ask_deepseek(question, relevant)

        end_time = time.time()
        elapsed = end_time - start_time

        total_tokens += tokens
        total_time += elapsed

        # 手动评分（你需要根据答案质量打分，1-5分）
        print(f"回答: {answer[:100]}...")
        print(f"用时: {elapsed:.2f}秒, Token: {tokens}")

        # 这里需要你手动评估后输入分数
        try:
            score = float(input("请为这个回答打分（1-5分，5分为最佳）: "))
        except:
            score = 3.0  # 默认分

        results.append({
            'question': question,
            'answer': answer,
            'relevant_count': len(relevant),
            'time_seconds': round(elapsed, 2),
            'tokens_used': tokens,
            'score': score
        })

        print("-" * 60)

    # 统计结果
    avg_score = sum(r['score'] for r in results) / len(results)
    avg_time = total_time / len(results)
    avg_tokens = total_tokens / len(results)

    print("\n" + "=" * 60)
    print("评测结果统计：")
    print(f"平均回答质量得分: {avg_score:.2f}/5.0")
    print(f"平均响应时间: {avg_time:.2f}秒")
    print(f"平均Token消耗: {avg_tokens:.0f}")
    print(f"知识库平均匹配条数: {sum(r['relevant_count'] for r in results) / len(results):.1f}")

    # 保存结果
    with open('evaluation_results.json', 'w', encoding='utf-8') as f:
        json.dump({
            'summary': {
                'avg_score': avg_score,
                'avg_time': avg_time,
                'avg_tokens': avg_tokens,
                'total_questions': len(test_questions)
            },
            'details': results
        }, f, ensure_ascii=False, indent=2)

    print("评测结果已保存到 evaluation_results.json")

    return results


if __name__ == "__main__":
    run_evaluation()