# web_interface.py - 农业问答系统网页界面
import gradio as gr
from agriculture_qa import load_knowledge_base, search_knowledge, ask_deepseek

# 加载知识库
knowledge_base = load_knowledge_base()


def answer_question(question, use_knowledge):
    """回答问题的函数"""
    if not question.strip():
        return "请输入问题！", ""

    # 检索知识
    if use_knowledge and knowledge_base:
        relevant = search_knowledge(question, knowledge_base)
        knowledge_text = "检索到的相关知识：\n" + "\n".join([f"• {ans[:100]}..." for ans in relevant[:2]])
    else:
        relevant = []
        knowledge_text = "本次未使用知识库检索"

    # 调用大模型
    answer, tokens = ask_deepseek(question, relevant if use_knowledge else [])

    # 生成统计信息
    stats = f"""
    📊 统计信息：
    - 检索到 {len(relevant)} 条相关知识
    - 消耗Token: {tokens}
    - 使用知识库: {'是' if use_knowledge else '否'}
    """

    return answer, stats + "\n\n" + knowledge_text


# 创建界面
with gr.Blocks(title="农业智能问答系统", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🌱 农业智能问答系统")
    gr.Markdown("欢迎使用农业智能问答系统！请输入您的农业问题，AI将为您解答。")

    with gr.Row():
        with gr.Column(scale=2):
            question_input = gr.Textbox(
                label="请输入农业问题",
                placeholder="例如：玉米叶子发黄怎么办？水稻什么时候施肥最好？",
                lines=3
            )

            use_knowledge = gr.Checkbox(
                label="使用农业知识库（推荐）",
                value=True,
                info="勾选后系统会先检索本地知识库，再结合大模型回答"
            )

            submit_btn = gr.Button("提交问题", variant="primary")

        with gr.Column(scale=3):
            answer_output = gr.Textbox(
                label="AI回答",
                lines=10,
                interactive=False
            )

    with gr.Row():
        with gr.Column():
            info_output = gr.Textbox(
                label="系统信息",
                lines=4,
                interactive=False
            )

    # 示例问题
    gr.Examples(
        examples=[
            ["玉米叶子发黄是什么原因？"],
            ["水稻常见的病虫害有哪些？"],
            ["小麦什么时候浇水最合适？"],
            ["如何防治番茄的晚疫病？"],
            ["给果树施肥要注意什么？"]
        ],
        inputs=question_input
    )

    # 绑定事件
    submit_btn.click(
        fn=answer_question,
        inputs=[question_input, use_knowledge],
        outputs=[answer_output, info_output]
    )

    # 回车键也触发提交
    question_input.submit(
        fn=answer_question,
        inputs=[question_input, use_knowledge],
        outputs=[answer_output, info_output]
    )

# 启动服务器
if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False)