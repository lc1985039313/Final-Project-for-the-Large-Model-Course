🌱 农业智能问答系统 (Agriculture QA System)
这是一个基于大模型（DeepSeek API）和本地知识库的农业智能问答系统。系统可以回答用户关于农业种植、病虫害防治、施肥灌溉等相关问题，支持命令行交互和网页界面（使用Gradio）。知识库从本地文本文件加载，支持简单关键词匹配检索，并结合大模型生成专业、实用的回答。
项目特点

知识库集成：从knowledge_base.txt加载农业知识，支持关键词匹配检索相关答案。
大模型驱动：使用DeepSeek API生成智能回答，当知识库匹配时优先使用相关知识，否则基于通用农业知识补充。
交互方式：支持命令行模式（agriculture_qa.py）和网页界面（web_interface.py）。
评测支持：包含评测脚本（evaluation.py），自动测试多个问题并生成报告（evaluation_results.json）。
性能指标（基于评测结果）：
平均回答质量得分：3.97/5.0
平均响应时间：20.66秒
平均Token消耗：871
测试问题数：10


安装与依赖
要求

Python 3.8+
DeepSeek API Key（免费注册获取：DeepSeek官网）

安装依赖
Bashpip install requests gradio
配置

在agriculture_qa.py中填写你的DeepSeek API Key：PythonDEEPSEEK_API_KEY = "your_api_key_here"  # 替换成你的API Key
确保knowledge_base.txt存在并包含知识条目（格式：问题、答案、关键词，每条用空行分隔）。

使用说明
1. 命令行模式
运行agriculture_qa.py：
Bashpython agriculture_qa.py

输入农业问题（如“玉米叶子发黄怎么办？”）。
系统会检索知识库、调用API生成回答，并显示Token消耗。
输入“退出”结束。
对话历史保存到conversation_history.json。

2. 网页界面
运行web_interface.py：
Bashpython web_interface.py

打开浏览器访问http://127.0.0.1:7860。
输入问题，选择是否使用知识库，点击“提交问题”。
支持示例问题一键输入。

3. 系统评测
运行evaluation.py：
Bashpython evaluation.py

系统会自动测试10个预设问题。
为每个回答手动打分（1-5分）。
生成evaluation_results.json报告，包括平均得分、时间、Token等。

项目结构
text.
├── agriculture_qa.py          # 主脚本：加载知识库、检索、API调用、命令行交互
├── web_interface.py           # Gradio网页界面
├── knowledge_base.txt         # 农业知识库文件（文本格式）
├── evaluation.py              # 评测脚本
├── evaluation_results.json    # 评测结果（JSON格式）
├── conversation_history.json  # 命令行对话历史（JSON格式）
└── README.md                  # 本文档
示例
输入问题："玉米叶子发黄怎么办？"
系统回答示例（基于知识库匹配）：
您好！玉米叶子发黄是常见问题，需要根据具体症状和生长阶段来判断原因。根据您提供的知识，结合常见情况，我为您分析如下：直接回答：
玉米叶子发黄可能由多种原因引起，包括缺素（如缺锌、缺氮等）、水肥管理不当、病虫害或环境胁迫。需要先观察发黄的具体部位（新叶还是老叶？叶脉是否保持绿色？）和田间整体情况，才能针对性解决。具体建议：
若新叶基部失绿变白（白化苗） → 这是典型的缺锌症。
做法：立即叶面喷施0.1%-0.2%硫酸锌溶液，每隔5-7天喷一次，连喷2-3次。
...（省略）


注意事项

API Key安全：不要将API Key上传到公共仓库。
知识库扩展：你可以编辑knowledge_base.txt添加更多农业知识条目。
限额：DeepSeek API有调用限额，测试时注意Token消耗。
改进建议：当前检索为简单关键词匹配，可升级为向量搜索（如使用FAISS）以提升准确性。
