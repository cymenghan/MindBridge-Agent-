"""Interactive command-line demonstration of the adaptive learning system."""
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from adaptive_learning.core.state_manager import StateManager
from adaptive_learning.core.knowledge_graph import KnowledgeGraph
from adaptive_learning.orchestrator.workflow import LearningWorkflow
from demo.sample_data import get_sample_graph, get_sample_behavior_logs, SAMPLE_GOALS


# ────────────────────────────────────────────────────────────────
# Formatting helpers
# ────────────────────────────────────────────────────────────────

def print_banner():
    print("=" * 60)
    print("   多 Agent 协同运营自动化教学系统")
    print("   Multi-Agent Adaptive Learning Platform")
    print("=" * 60)
    print()
    print("欢迎使用！本系统通过 4 个核心 Agent 协同工作，")
    print("为学生提供个性化的自适应学习体验。")
    print()
    print("系统 Agent:")
    print("  1) ProfileAgent    — 分析学生画像")
    print("  2) PathwayAgent    — 规划学习路径")
    print("  3) ResourceAgent   — 生成自适应题目")
    print("  4) TutorAgent      — 实时辅导与评估")
    print()
    print("使用说明:")
    print("  - 首先选择 [1] 初始化学生（A/B/C 三种类型）")
    print("  - 然后选择 [4] 开始/继续学习循环")
    print("  - 在题目出现后，选择 [5] 提交答案")
    print("  - 随时可以通过 [6] 向辅导 Agent 提问")
    print("  - 使用 [7] 查看系统完整状态")
    print()
    print("=" * 60)
    print()


def print_separator(char="-", width=60):
    print(char * width)


def print_header(text: str):
    print()
    print_separator("=", 60)
    print(f"  {text}")
    print_separator("=", 60)


def print_subheader(text: str):
    print()
    print(f"--- {text} ---")


def print_menu():
    print()
    print_separator("=", 60)
    print("  主菜单")
    print_separator("=", 60)
    print("  [1] 初始化学生（选择 A/B/C 学生类型）")
    print("  [2] 查看当前画像")
    print("  [3] 查看学习路径")
    print("  [4] 开始/继续学习循环（生成题目）")
    print("  [5] 提交答案")
    print("  [6] 向辅导 Agent 提问")
    print("  [7] 查看系统状态")
    print("  [8] 退出")
    print_separator("-", 60)


def print_profile(profile: dict):
    if not profile:
        print("  [尚无学生画像，请先初始化学生]")
        return
    print(f"  学生ID      : {profile.get('student_id', 'N/A')}")
    print(f"  学习风格    : {profile.get('learning_style', 'N/A')}")
    print(f"  能力向量    :")
    ability = profile.get("ability_vector", {})
    if ability:
        for topic, score in sorted(ability.items()):
            bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
            print(f"    {topic:20s} [{bar}] {score:.2f}")
    else:
        print("    (暂无数据)")
    print(f"  薄弱点      : {profile.get('weak_points', [])}")
    print(f"  优势领域    : {profile.get('strengths', [])}")
    engagement = profile.get("engagement_pattern", {})
    print(f"  平均用时    : {engagement.get('avg_time', 0):.1f} 秒")
    print(f"  重复率      : {engagement.get('repetition_rate', 0):.2f}")
    print(f"  活跃时段    : {engagement.get('peak_hours', [])}")
    print(f"  更新时间    : {profile.get('update_timestamp', 'N/A')}")


def print_path(learning_path: dict):
    if not learning_path:
        print("  [尚无学习路径，请先初始化学生]")
        return
    print(f"  学生ID      : {learning_path.get('student_id', 'N/A')}")
    print(f"  目标        : {learning_path.get('goal', 'N/A')}")
    print(f"  当前位置    : {learning_path.get('current_position', 0)}")
    print(f"  自适应标志  : {learning_path.get('adaptive_flags', {})}")
    print()
    print("  学习路径节点:")
    path = learning_path.get("path", [])
    current_pos = learning_path.get("current_position", 0)
    milestones = {m["node_id"] for m in learning_path.get("milestones", [])}
    for idx, entry in enumerate(path):
        marker = " >>>" if idx == current_pos else "    "
        mile = " [M]" if entry.get("node_id") in milestones else "     "
        diff_bar = "█" * int(entry.get("difficulty", 0) * 10) + "░" * (10 - int(entry.get("difficulty", 0) * 10))
        print(f"{marker}{idx:3d}. {entry.get('node_id', '?'):20s} 难度:[{diff_bar}] 估计:{entry.get('estimated_time', 0)}秒{mile}")


def print_question(question: dict):
    if not question:
        print("  [当前没有题目]")
        return
    print()
    print_separator("=", 60)
    print(f"  题目 #{question.get('id', '?')}")
    print_separator("=", 60)
    print(f"  知识点    : {question.get('topic', 'N/A')}")
    print(f"  难度      : {question.get('difficulty', 0):.2f}")
    print(f"  类型      : {question.get('type', 'N/A')}")
    print(f"  预计用时  : {question.get('adaptive_params', {}).get('time_estimate', 0)} 秒")
    print()
    print("  题目内容:")
    print(f"  {question.get('content', 'N/A')}")
    print()
    if question.get("options"):
        print("  选项:")
        for opt in question.get("options", []):
            print(f"    {opt}")
    print()


def print_evaluation(evaluation: dict):
    if not evaluation:
        print("  [尚无评估结果]")
        return
    is_correct = evaluation.get("is_correct")
    if is_correct is True:
        print("  [结果] ✅ 正确！")
    elif is_correct is False:
        print("  [结果] ❌ 不正确")
    else:
        print("  [结果] 📝 问答模式")
    print(f"  反馈      : {evaluation.get('response', 'N/A')}")
    if "correct_answer" in evaluation and evaluation.get("student_answer"):
        print(f"  你的答案  : {evaluation.get('student_answer', 'N/A')}")
        print(f"  正确答案  : {evaluation.get('correct_answer', 'N/A')}")
    print(f"  置信度    : {evaluation.get('confidence', 0):.2f}")
    if evaluation.get("hints"):
        print("  提示      :")
        for h in evaluation.get("hints", [])[:2]:
            print(f"    - {h}")
    print(f"  相关知识点: {evaluation.get('related_topics', [])}")


def print_system_status(status: dict):
    print_header("系统完整状态")
    print(f"  学生ID    : {status.get('student_id', 'N/A')}")
    print()
    print_subheader("学生画像")
    print_profile(status.get("profile", {}))
    print()
    print_subheader("学习路径")
    print_path(status.get("learning_path", {}))
    print()
    print_subheader("当前题目")
    print_question(status.get("current_question", {}))
    print()
    print_subheader("最新评估")
    print_evaluation(status.get("last_evaluation", {}))
    print()
    print_subheader("会话历史")
    history = status.get("session_history", [])
    if not history:
        print("  (空)")
    else:
        for idx, entry in enumerate(history[-5:]):
            icon = "✅" if entry.get("is_correct") else "❌" if entry.get("is_correct") is False else "📝"
            print(f"  {icon} [{entry.get('timestamp', '?')}] {entry.get('response', '')[:60]}...")
    print()
    print_subheader("学习循环记录")
    cycles = status.get("learning_cycles", [])
    print(f"  已完成循环数: {len(cycles)}")
    print()
    print_subheader("知识图谱节点")
    nodes = status.get("knowledge_graph_nodes", [])
    print(f"  共 {len(nodes)} 个知识点")
    print(f"  {', '.join(nodes[:10])}{'...' if len(nodes) > 10 else ''}")


# ────────────────────────────────────────────────────────────────
# Main interactive program
# ────────────────────────────────────────────────────────────────

class DemoApp:
    def __init__(self):
        self.state_manager = StateManager()
        self.knowledge_graph = get_sample_graph()
        self.workflow = LearningWorkflow(self.state_manager, self.knowledge_graph)
        self.student_type = None
        self.student_id = None
        self.current_question = None
        self._last_cycle_result = None

    def run(self):
        print_banner()
        while True:
            print_menu()
            choice = input("  请选择操作 [1-8]: ").strip()
            if choice == "1":
                self.init_student()
            elif choice == "2":
                self.view_profile()
            elif choice == "3":
                self.view_pathway()
            elif choice == "4":
                self.start_learning_cycle()
            elif choice == "5":
                self.submit_answer()
            elif choice == "6":
                self.ask_tutor()
            elif choice == "7":
                self.view_status()
            elif choice == "8":
                self.exit_app()
                break
            else:
                print("  [无效输入，请输入 1-8]")

    def init_student(self):
        print_header("初始化学生")
        print("  请选择学生类型:")
        print("    [A] 均衡型 — 各 topic 正确率 0.7-0.8")
        print("    [B] 偏科型 — 数学强(0.9)、物理弱(0.5)")
        print("    [C] 新手型 — 大部分 topic 正确率 0.3-0.5")
        student_type = input("  选择 (A/B/C): ").strip().upper()
        if student_type not in ("A", "B", "C"):
            print("  [无效选择，默认使用 A]")
            student_type = "A"
        self.student_type = student_type
        self.student_id = f"student_{student_type}_{os.urandom(2).hex()}"
        logs = get_sample_behavior_logs(student_type)
        goal = "complete_all"

        print(f"  正在初始化学生 {self.student_id} ...")
        status = self.workflow.initialize_student(self.student_id, logs, goal)

        print()
        print("  ✅ 初始化完成！")
        print(f"  学生类型 : {student_type}")
        print_profile(status.get("profile", {}))
        print()
        print_path(status.get("learning_path", {}))
        print()
        print(f"  当前知识点: {status.get('current_topic', 'N/A')}")

    def view_profile(self):
        print_header("当前学生画像")
        status = self.workflow.get_current_status()
        print_profile(status.get("profile", {}))

    def view_pathway(self):
        print_header("当前学习路径")
        status = self.workflow.get_current_status()
        print_path(status.get("learning_path", {}))

    def start_learning_cycle(self):
        print_header("学习循环 — 生成题目")
        if not self.workflow._initialized:
            print("  [请先初始化学生！选择菜单 [1]]")
            return

        # Run a cycle with no answer to generate the question
        result = self.workflow.run_learning_cycle({"action": "answer", "answer": ""})
        self._last_cycle_result = result
        self.current_question = result.get("current_question")

        print_question(self.current_question)

        if result.get("evaluation"):
            print_evaluation(result.get("evaluation"))

        print()
        print("  💡 提示: 现在选择菜单 [5] 提交你的答案")

    def submit_answer(self):
        print_header("提交答案")
        if not self.current_question:
            print("  [当前没有题目。请先选择 [4] 开始/继续学习循环]")
            return

        print_question(self.current_question)
        print()
        answer = input("  请输入你的答案: ").strip()
        if not answer:
            print("  [答案为空，取消提交]")
            return

        result = self.workflow.run_learning_cycle({
            "action": "answer",
            "answer": answer,
            "time_spent": 180,
        })
        self._last_cycle_result = result

        print()
        print_evaluation(result.get("evaluation"))
        print()

        if result.get("milestone_reached"):
            print("  🎉 恭喜！你达成了一个学习里程碑！")
        if result.get("advanced"):
            print("  ➡️  系统已自动推进到下一个知识点。")
        if result.get("review_triggered"):
            print("  🔄 检测到连续多次错误，系统已插入复习节点。")

        # Update current question for next round
        status = self.workflow.get_current_status()
        self.current_question = status.get("current_question")

        if self.workflow.should_continue():
            print()
            print("  💡 学习继续。选择 [4] 获取下一题，或 [5] 直接答题（如果题目已显示）")
        else:
            print()
            print("  🏆 学习路径已完成！当前掌握度已达到目标阈值。")

    def ask_tutor(self):
        print_header("向辅导 Agent 提问")
        if not self.workflow._initialized:
            print("  [请先初始化学生！选择菜单 [1]]")
            return

        question = input("  请输入你的问题: ").strip()
        if not question:
            print("  [问题为空，取消提问]")
            return

        result = self.workflow.run_learning_cycle({
            "action": "ask",
            "question": question,
        })

        print()
        print("  🤖 TutorAgent 回复:")
        print_evaluation(result.get("evaluation"))

    def view_status(self):
        print_header("系统完整状态")
        status = self.workflow.get_current_status()
        print_system_status(status)

    def exit_app(self):
        print()
        print("=" * 60)
        print("  感谢使用多 Agent 协同运营自动化教学系统！")
        print("  再见！")
        print("=" * 60)


def main():
    app = DemoApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\n  [用户中断，退出系统]")
        print("=" * 60)
        print("  感谢使用！再见！")
        print("=" * 60)
        sys.exit(0)


if __name__ == "__main__":
    main()
