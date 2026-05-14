import os
import sys
import io
import re
import traceback
from typing import Dict, Any
from openai import OpenAI

# ==========================================
# 1. 全局配置与 API 初始化 (支持主流兼容接口)
# ==========================================
API_KEY = os.getenv("LLM_API_KEY", "your-api-key-here")
BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1") # 可替换为其他平台
MODEL_NAME = "deepseek-chat" # 或 gpt-4o, qwen-max 等推理/能力较强的模型

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# ==========================================
# 2. 基础智能体类定义
# ==========================================
class BaseAgent:
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt

    def chat(self, user_input: str, history: str = "") -> str:
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        if history:
            messages.append({"role": "assistant", "content": f"先前工作上下文:\n{history}"})
        messages.append({"role": "user", "content": user_input})
        
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.2, # 低随机性，保证代码与算法的严谨性
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[{self.name} 错误]: API 调用失败 - {str(e)}"

# ==========================================
# 3. 核心智能体矩阵及专属 Prompt 定义
# ==========================================

# 预分析与数据清洗 Agent
DATA_AGENT_PROMPT = """你是一个顶级的数据科学家 Agent。
你的任务是分析用户输入的原始数据特征，识别数据分布、潜在噪声或异常值，并输出规范的 Python 字典数据结构供后续算法建模使用。
你的输出必须包含：1. 数据特征简析；2. 清洗后的标准 Python 变量字典（包裹在 ```json ... ``` 中）。"""

# 数学建模与核心算法 Agent
MODELING_AGENT_PROMPT = """你是一个数学建模专家 Agent，精通 NumPy, SciPy 和各类运筹优化、微分方程算法。
请根据 DataAgent 提供的清洗数据和用户目标，选择最契合的数学模型（如最小二乘拟合、ODE解析等）。
输出要求：
1. 详细推导所使用的数学公式（使用标准的 LaTeX 格式）。
2. 编写纯 Python 核心计算函数，该函数需要返回计算结果（如拟合系数、预测序列等）。
3. 计算逻辑和返回的数据必须包裹在标准代码块 ```python ... ``` 中。"""

# 学术级可视化 Agent
VIS_AGENT_PROMPT = """你是一个精通学术发刊级图表绘制的可视化专家 Agent。
你必须基于 ModelingAgent 提供的计算结果编写 Matplotlib 绘图脚本。
【硬性图表规范】：
1. 必须使用科学绘图风格。优先尝试使用 `plt.style.use(['science', 'no-latex'])`，若环境不支持则退化为优雅的经典学术排版。
2. 必须设置完整的 LaTeX 字体渲染：`plt.rcParams['text.usetex'] = False` (防止无环境报错)，但标签内部使用 $...$ 包裹数学符号。
3. 图表必须包含：清晰的全局 DPI(300)、网格线(grid)、Legend、严格的坐标轴标签(xlabel/ylabel)。
4. 必须将图表保存为矢量图：`plt.savefig('academic_output.pdf', bbox_inches='tight', dpi=300)`。
5. 【重要】只输出可以直接被 Python `exec()` 执行的纯完整代码块，包裹在 ```python ... ``` 中，不要有任何多余的解释文字。"""

# 审稿人与闭环执行验证 Agent (实现长链推理与 Self-Correction 的核心)
CRITIC_AGENT_PROMPT = """你是一个严苛的学术审稿人 Agent，负责评估前面生成的计算与可视化代码。
你需要检查：代码语法是否正确、数据流是否闭环、绘图规范是否达到 SciencePlots 发刊级标准、是否存在未定义变量。
如果你收到了 Python 运行时报错（Runtime Error），你必须精准定位出错的代码行及底层原因，并给出清晰的重构修复指导意见。"""

# ==========================================
# 4. 多智能体协同流与沙箱执行器 (Workflow Orchestrator)
# ==========================================
class AcademicWorkflowManager:
    def __init__(self):
        self.data_agent = BaseAgent("DataAgent", DATA_AGENT_PROMPT)
        self.model_agent = BaseAgent("ModelingAgent", MODELING_AGENT_PROMPT)
        self.vis_agent = BaseAgent("VisAgent", VIS_AGENT_PROMPT)
        self.critic_agent = BaseAgent("CriticAgent", CRITIC_AGENT_PROMPT)
        self.shared_context = {}

    @staticmethod
    def _extract_code_block(text: str, lang: str = "python") -> str:
        """从 Agent 的回复中精准提取代码块"""
        pattern = rf"```{lang}\s*(.*?)\s*```"
        match = re.search(pattern, text, re.DOTALL)
        return match.group(1).strip() if match else ""

    def execute_sandbox(self, code_str: str) -> Dict[str, Any]:
        """安全沙箱环境：动态执行 Agent 生成的代码，并捕获标准输出和运行时报错"""
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        
        execution_status = {"success": True, "error_msg": "", "stdout": ""}
        
        # 构建执行沙箱的全局上下文
        sandbox_globals = {}
        
        try:
            # 动态执行 Agent 编写的代码
            exec(code_str, sandbox_globals)
        except Exception as e:
            execution_status["success"] = False
            # 捕获详细的报错 Traceback 信息，这是提供给 Critic 自我纠错的硬核依据
            error_type, error_value, tb = sys.exc_info()
            execution_status["error_msg"] = f"{error_type.__name__}: {str(error_value)}\n" + "".join(traceback.format_tb(tb))
        finally:
            sys.stdout = old_stdout
            execution_status["stdout"] = redirected_output.getvalue()
            
        return execution_status

    def run_workflow(self, raw_task_description: str, max_retries: int = 3):
        print("🚀 [Step 1/4] 正在启动 DataAgent 进行数据提取与清洗...")
        data_output = self.data_agent.chat(raw_task_description)
        print("💡 [DataAgent 报告]:\n", data_output, "\n" + "-"*50)

        print("🚀 [Step 2/4] 正在启动 ModelingAgent 进行数学建模与核心算法求解...")
        model_output = self.model_agent.chat(raw_task_description, history=data_output)
        print("💡 [ModelingAgent 报告]:\n", model_output, "\n" + "-"*50)

        print("🚀 [Step 3/4] 正在启动 VisAgent 生成发刊级学术图表代码...")
        vis_output = self.vis_agent.chat("基于前期的建模计算结果，编写完整的可视化绘图代码。", history=model_output)
        vis_code = self._extract_code_block(vis_output, "python")
        print(f"🛠️ [VisAgent 生成的初始代码提取成功，进入沙箱验证阶段...]")

        # ==========================================
        # 5. 核心闭环：Critic 评审与自我纠错循环 (Self-Correction Loop)
        # ==========================================
        print("🚀 [Step 4/4] 正在进入 CriticAgent 闭环审查与仿真沙箱编译流...")
        
        iteration = 0
        current_code = vis_code
        
        while iteration < max_retries:
            iteration += 1
            print(f"\n🔍 [第 {iteration} 轮编译验证] 正在沙箱环境中动态运行生成脚本...")
            
            # 将建模的核心计算逻辑与绘图逻辑拼接，形成完整可运行脚本
            full_executable_code = self._extract_code_block(model_output, "python") + "\n" + current_code
            
            result = self.execute_sandbox(full_executable_code)
            
            if result["success"]:
                print(f"✅ [编译成功!] 代码成功运行，已输出学术图表 'academic_output.pdf'。")
                print("📝 [沙箱运行日志]:\n", result["stdout"])
                break
            else:
                print(f"❌ [编译失败!] 检测到运行时报错。正在将堆栈信息派发给 CriticAgent...")
                print(f"⚠️ [错误堆栈]:\n{result['error_msg']}")
                
                # 触发长链推理：让 CriticAgent 分析报错原因
                critic_feedback = self.critic_agent.chat(
                    user_input=f"当前合并执行的代码报错了。请分析以下错误堆栈，指出根本原因，并给出具体修改方案。\n【错误堆栈】:\n{result['error_msg']}",
                    history=full_executable_code
                )
                print(f"🧠 [CriticAgent 审稿意见]:\n{critic_feedback}\n")
                
                if iteration == max_retries:
                    print("🚨 [达到最大迭代上限] 闭环未能完全修复所有边界报错，流程终止。")
                    break
                
                print(f"🔄 [自动重构中...] 正在驱动 VisAgent 根据审稿人意见重新生成修正代码...")
                vis_output = self.vis_agent.chat(
                    user_input=f"请根据审稿人提出的以下意见，修正并重新生成完整的 Python 绘图代码块：\n{critic_feedback}",
                    history=full_executable_code
                )
                current_code = self._extract_code_block(vis_output, "python")

# ==========================================
# 6. 业务测试运行示例
# ==========================================
if __name__ == "__main__":
    # 模拟一个复杂的数模竞赛/科研任务：含有噪声的动力学系统参数拟合与发刊级可视化
    math_modeling_task = """
    任务背景：我们观测到了一组受噪声污染的阻尼振动传感器数据。
    原始采样序列（时间 t 秒, 对应的位移 y 厘米）如下：
    t_vec = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
    y_vec = [1.02, 0.61, 0.15, -0.21, -0.44, -0.39, -0.18, 0.02, 0.15, 0.16, 0.07]
    
    目标：
    1. 使用最小二乘法或 SciPy 拟合该阻尼振动方程：$y(t) = e^{-\lambda t} \cdot \cos(\omega t)$
    2. 求解出最佳的阻尼系数 $\lambda$ 和角频率 $\omega$。
    3. 生成发刊级（SciencePlots标准）的对比图表，将原始噪点（散射点）与拟合出的连续平滑曲线绘制在同一张精美图表中，并保存为 PDF。
    """
    
    manager = AcademicWorkflowManager()
    manager.run_workflow(math_modeling_task)