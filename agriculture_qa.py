# agriculture_qa.py - 农业智能问答系统
import requests
import json
import re

# ==================== 配置部分（需要你修改）====================
# 在这里填入你的DeepSeek API Key
DEEPSEEK_API_KEY = "sk-4d3ba9dc028a40aba86d352f2dc8904d"  # ← 替换成你的API Key

# 知识库文件路径
KNOWLEDGE_FILE = "knowledge_base.txt"


# ==================== 1. 加载知识库 ====================
def load_knowledge_base():
    """从文件加载农业知识库"""
    knowledge_base = []
    try:
        with open(KNOWLEDGE_FILE, 'r', encoding='utf-8') as f:
            content = f.read()

        # 按空行分割不同的知识条目
        entries = content.strip().split('\n\n')

        for entry in entries:
            lines = entry.strip().split('\n')
            if len(lines) >= 3:
                question = lines[0].replace('问题：', '').strip()
                answer = lines[1].replace('答案：', '').strip()
                keywords = lines[2].replace('关键词：', '').strip().split('，')

                knowledge_base.append({
                    'question': question,
                    'answer': answer,
                    'keywords': [k.strip() for k in keywords]
                })

        print(f"✅ 成功加载 {len(knowledge_base)} 条农业知识")
        return knowledge_base
    except Exception as e:
        print(f"❌ 加载知识库失败: {e}")
        return []


# ==================== 2. 检索相关知识 ====================
def search_knowledge(user_question, knowledge_base):
    """在知识库中搜索相关问题"""
    relevant_answers = []

    # 简单关键词匹配（后期可以升级为更智能的匹配）
    for item in knowledge_base:
        # 检查用户问题中是否包含关键词
        for keyword in item['keywords']:
            if keyword in user_question:
                relevant_answers.append(item['answer'])
                break  # 找到一条就跳过剩余关键词

        # 如果问题相似度高，也加入
        if item['question'] in user_question or user_question in item['question']:
            if item['answer'] not in relevant_answers:
                relevant_answers.append(item['answer'])

    return relevant_answers[:3]  # 最多返回3条最相关的


# ==================== 3. 调用大模型API ====================
def ask_deepseek(user_question, context_answers):
    """调用DeepSeek API获取回答"""

    # 构建提示词（这是核心！）
    if context_answers:
        # 如果有相关知识，让模型基于知识回答
        context_text = "\n".join([f"知识{i + 1}: {ans}" for i, ans in enumerate(context_answers)])
        prompt = f"""你是一位专业的农业技术专家。请根据以下农业知识，回答用户的问题。

相关农业知识：
{context_text}

用户问题：{user_question}

请根据上述知识给出专业、准确、实用的回答。如果知识中没有完全匹配的信息，你可以结合自己的农业知识进行补充，但必须注明哪些是基于已知知识，哪些是补充建议。
回答时请：
1. 先直接回答问题
2. 然后分点给出具体建议
3. 最后提醒注意事项
4. 使用中文，语言亲切易懂

回答："""
    else:
        # 如果没有相关知识，让模型基于通用知识回答
        prompt = f"""你是一位专业的农业技术专家。请回答以下农业问题：

用户问题：{user_question}

请给出专业、准确、实用的农业建议。回答时请：
1. 先直接回答问题
2. 然后分点给出具体建议
3. 最后提醒注意事项
4. 使用中文，语言亲切易懂
5. 如果你不确定，请诚实地说明，并建议用户咨询当地农技站

回答："""

    # 调用DeepSeek API
    url = "https://api.deepseek.com/v1/chat/completions"
    # url = "https://cloud.siliconflow.cn/me/playground/chat/17885302971"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,  # 较低的温度让回答更确定
        "max_tokens": 1000
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        result = response.json()

        if response.status_code == 200:
            answer = result['choices'][0]['message']['content']
            # 计算用了多少token（用于报告中的数据分析）
            usage = result.get('usage', {})
            tokens_used = usage.get('total_tokens', 0)
            return answer, tokens_used
        else:
            return f"API调用失败: {result.get('error', {}).get('message', '未知错误')}", 0
    except Exception as e:
        return f"请求出错: {str(e)}", 0


# ==================== 4. 主程序 ====================
def main():
    print("🌱 农业智能问答系统 v1.0")
    print("=" * 50)

    # 加载知识库
    knowledge_base = load_knowledge_base()
    if not knowledge_base:
        print("警告：知识库为空或加载失败，系统将仅使用大模型通用知识回答")

    total_tokens = 0
    conversation_history = []

    while True:
        print("\n" + "-" * 50)
        user_question = input("请输入农业问题（输入'退出'结束）：").strip()

        if user_question.lower() in ['退出', 'exit', 'quit']:
            break

        if not user_question:
            print("问题不能为空！")
            continue

        print("正在思考...")

        # 步骤1: 检索相关知识
        relevant_answers = search_knowledge(user_question, knowledge_base)

        # 步骤2: 调用大模型
        answer, tokens_used = ask_deepseek(user_question, relevant_answers)
        total_tokens += tokens_used

        # 步骤3: 显示结果
        print("\n" + "=" * 50)
        print(f"🔍 检索到 {len(relevant_answers)} 条相关知识")
        print("🤖 AI回答：")
        print(answer)
        print(f"📊 本次消耗Token: {tokens_used}")
        print("=" * 50)

        # 保存对话记录
        conversation_history.append({
            'question': user_question,
            'answer': answer,
            'tokens': tokens_used,
            'relevant_count': len(relevant_answers)
        })

    # 结束时的统计
    print("\n" + "=" * 50)
    print("会话统计：")
    print(f"总提问数: {len(conversation_history)}")
    print(f"总Token消耗: {total_tokens}")
    print(f"平均每条回答Token: {total_tokens / len(conversation_history) if conversation_history else 0:.0f}")

    # 保存对话记录到文件
    with open('conversation_history.json', 'w', encoding='utf-8') as f:
        json.dump(conversation_history, f, ensure_ascii=False, indent=2)
    print("对话记录已保存到 conversation_history.json")


# ==================== 运行程序 ====================
if __name__ == "__main__":
    main()