# 多 Agent 协同运营自动化教学系统

## 系统概述

本系统是一个基于多智能体协同的个性化学习平台，通过 4 个核心 Agent 的协作，实现从学生画像分析、自适应资源生成、学习路径规划到实时辅导的完整闭环。系统不依赖外部 LLM API，采用基于规则和模板的智能生成策略，确保可独立运行。

## 快速开始

```bash
# 进入项目目录
cd project/

# 运行交互式演示程序
python demo/main.py
```

演示程序启动后会显示系统介绍和使用说明，通过菜单驱动的方式展示系统的完整功能。

## 架构说明

```
project/
├── adaptive_learning/
│   ├── core/               # 核心基础设施
│   │   ├── state_manager.py     # 全局状态管理（快照/订阅/历史）
│   │   ├── agent_base.py          # Agent 抽象基类与消息结构
│   │   └── knowledge_graph.py   # 知识图谱（拓扑排序/依赖/难度评估）
│   ├── agents/             # 智能体实现
│   │   ├── profile_agent.py      # 画像构建 Agent
│   │   ├── resource_agent.py   # 资源生成 Agent
│   │   ├── pathway_agent.py    # 路径规划 Agent
│   │   └── tutor_agent.py      # 辅导评估 Agent
│   ├── orchestrator/       # 工作流编排
│   │   └── workflow.py          # LearningWorkflow 闭环引擎
│   └── utils/              # 工具与模板
│       └── templates.py          # 题目/解析/提示/FAQ 模板库
├── demo/
│   ├── sample_data.py      # 示例知识图谱与行为日志
│   └── main.py             # 交互式命令行演示
├── requirements.txt        # 依赖声明（纯标准库）
└── README.md               # 本文档
```

## 模块说明

### core 模块

- **StateManager**：全局状态管理器，支持状态快照、订阅/发布、历史回溯。所有 Agent 通过 `set_state()` 和 `get_state()` 读写共享状态。
- **BaseAgent**：所有 Agent 的抽象基类，定义 `run()`、`observe()`、`communicate()` 接口。`Message` 类支持 Agent 间异步通信。
- **KnowledgeGraph**：有向图结构，节点为知识点，边为依赖关系。支持拓扑排序、前置知识查询、基于掌握度的难度评估。

### agents 模块

- **ProfileAgent**：分析学生行为日志，构建能力向量、识别学习风格、找出薄弱点和优势领域。
- **ResourceAgent**：基于学生画像和目标知识点，从模板库中选择并渲染自适应题目、解析和渐进式提示。
- **PathwayAgent**：根据学生画像和知识图谱，生成个性化学习路径。支持里程碑检查、路径推进和重规划（插入复习节点）。
- **TutorAgent**：评估学生答案（支持数值容差和选择题字母匹配），提供反馈、提示和相关知识点推荐。同时支持 FAQ 问答模式。

### orchestrator 模块

- **LearningWorkflow**：工作流编排引擎，协调 4 个 Agent 的串行和条件执行。
  - `initialize_student()`：ProfileAgent → PathwayAgent 初始化流程
  - `run_learning_cycle()`：完整的 7 步学习闭环
  - `should_continue()`：基于路径剩余节点和掌握度判断是否继续
  - `__iter__`：迭代器接口，每次迭代执行一个学习循环

### utils 模块

- **templates.py**：
  - `QUESTION_TEMPLATES`：按学科分类（数学 3 类×3 套、物理 3 类×3 套、英语 3 类×3 套、编程 3 类×3 套）
  - `EXPLANATION_TEMPLATES`：各知识点的解析模板
  - `HINT_TEMPLATES`：渐进式提示模板
  - `FAQ_TEMPLATES`：22 条常见问题回复（含关键词匹配）
  - `render_template()`：简单 `{param}` 字符串替换
  - `difficulty_to_level()`：难度值转 easy/medium/hard
  - `generate_id()`/`timestamp_now()`：工具函数

### demo 模块

- **sample_data.py**：
  - `SAMPLE_KNOWLEDGE_GRAPH`：15+ 知识点覆盖数学和物理的完整知识图谱
  - `SAMPLE_BEHAVIOR_LOGS`：3 种学生类型（均衡/偏科/新手）的行为日志
  - `SAMPLE_GOALS`：学习目标列表
- **main.py**：交互式命令行演示，支持菜单选择、答题、提问、状态查看等功能。

## 工作流程

### 初始化工作流
1. Orchestrator 创建 StateManager 实例
2. 加载 KnowledgeGraph（含知识点和依赖关系）
3. 注册 ProfileAgent、PathwayAgent、ResourceAgent、TutorAgent
4. ProfileAgent 分析行为日志 → 生成学生画像
5. PathwayAgent 根据画像和知识图谱 → 生成初始学习路径

### 学习闭环工作流
```
开始 → [获取当前学习状态]
         ↓
    [ResourceAgent 生成题目]
         ↓
    学生交互（答题/提问）
         ↓
    [TutorAgent 评估答案]
         ↓
    [ProfileAgent 更新画像]
         ↓
    是否达成里程碑？ ──是──→ [PathwayAgent 推进]
         │                      ↓
         否 ←───────────────────
         ↓
    连续失败 3 次？ ──是──→ [PathwayAgent 插入复习节点]
```

## 技术约束

- 纯 Python 3.8+ 实现，零外部依赖
- 模板 + 规则引擎实现智能生成，不依赖 LLM API
- 代码可直接运行，包含完整的命令行交互式演示

## 作者与许可

本系统为演示用途的教学系统架构实现。
