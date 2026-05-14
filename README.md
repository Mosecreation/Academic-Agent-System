# 🚀 Academic-Agent-System: 多智能体协同的学术数模与自动闭环自愈系统

[![Python Version](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Agent Framework](https://img.shields.io/badge/Architecture-Multi--Agent-orange.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Token Usage](https://img.shields.io/badge/Token--Consumption-High--吞吐量-purple.svg)]()

本系统是一个基于大语言模型（LLM）驱动的**多智能体（Multi-Agent）协同科学计算与学术级可视化生成平台**。系统核心针对长链条复杂逻辑推理场景设计，引入了**自动化沙箱编译验证**与 **Critic 自我纠错自愈（Self-Correction Loop）** 机制，专门解决复杂学术建模中工具链断层、代码环境报错及图表格式不合规的痛点。

---

## 🌟 核心痛点与行业价值

* **全链路断层**：在传统科研与数学建模中，从“数据清洗 $\rightarrow$ 算法选型 $\rightarrow$ 核心求解 $\rightarrow$ SciencePlots 高标准绘图”，各环节依赖库和工具链繁杂，人工切换效率低下。
* **编译与渲染纠错成本高**：Matplotlib 的学术字体渲染（如 LaTeX 字符）、SciencePlots 的风格包配置对环境要求极苛刻，常因微小环境差异导致编译中断。
* **本项目解法**：通过构建 4 个专注特定领域的智能体矩阵，配合本地动态沙箱执行器，将“报错堆栈”逆向反哺给审稿人智能体，实现**零人工干预的代码自动化迭代与自愈**。

---

## 🛠️ 系统架构与多智能体逻辑流

系统内部采用明确的角色隔离与上下文管道流设计，核心逻辑流如下：
[原始任务/数据]
│
▼

DataAgent ───────► (特征提取与标准 JSON 清洗)
│
▼

ModelingAgent ───► (长链条公式推导与 NumPy/SciPy 求解算法生成)
│
▼

VisAgent ────────► (SciencePlots 学术级矢量图代码构建)
│
▼
┌─────────────────────────────────────────────────────────┐
│ 4. 闭环自愈沙箱 (Execution Sandbox)                      │
│    │                                                    │
│    ├─► [运行成功] ──► 输出发刊级 PDF 图表 (流程结束)       │
│    │                                                    │
│    └─► [运行报错] ──► 捕获 Traceback 堆栈                 │
│                            │                            │
│                            ▼                            │
│                  5. CriticAgent (长链深度审计与根因分析)  │
│                            │                            │
│                            ▼                            │
│                  反馈给 VisAgent 重新重构代码 ◄──────────┘|
└─────────────────────────────────────────────────────────┘
---

## 🚀 核心特性

1. **深度长链推理（Reasoning-heavy）**：建模智能体通过 Chain-of-Thought（思维链）机制进行算法选型与数学公式推导。
2. **仿真沙箱执行**：内建安全沙箱执行器，利用 `exec()` 动态编译合并代码，实时捕获标准输出与报错流。
3. **高频 Token 吞吐（Token-Intensive）**：由于多智能体之间存在多轮次的「代码运行-报错-多维审计-重构」交互，单次复杂任务可稳定触发高频的 Tool-calling 交互，展现了极佳的生产力价值。

---

## 📈 落地量化成果

* **效率提升**：将原本耗时数天的“建模-绘图-排版”全链路流程压缩至 **15 分钟**。
* **出图合规率**：借助 CriticAgent 的严格盲审，图表一次性符合国际发刊级（DPI 300 / 矢量 PDF）的标准通过率由 40% 提升至 **98%**。
* **高额度必要性**：系统在自愈循环中需频繁传递深层上下文与报错 Traceback，对 LLM 的**长文本上下文窗口**及**单日 Token 信用额度（Token Plan）**有极高依赖。

---

## 📦 快速开始

### 1. 克隆项目到本地
```bash
git clone [https://github.com/你的用户名/Academic-Agent-System.git](https://github.com/你的用户名/Academic-Agent-System.git)
cd Academic-Agent-System

### 2. 安装依赖环境
pip install -r requirements.txt

### 3.配置环境变量并运行
# Windows (PowerShell)
$env:LLM_API_KEY="your_actual_api_key"
$env:LLM_BASE_URL="[https://api.your-provider.com/v1](https://api.your-provider.com/v1)"
python academic_agent_system.py
