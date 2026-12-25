# SortLab · 常见排序算法可视化演示器

> 《计算机科学导论》综合实验项目  
> 用 Python + Tkinter 把六种经典排序算法的执行过程“画”出来。

**GitHub 仓库**：<https://github.com/wh13869/SortLab>

SortLab 支持 **冒泡排序、选择排序、插入排序、快速排序、归并排序、堆排序**。它用柱状图表示数组，用颜色区分比较、交换/写入、已就位、基准和当前最小值，同时在右侧显示算法复杂度、运行统计和伪代码；伪代码当前行会随执行过程高亮。

项目采用 **事件驱动 + 分层架构**：算法生成器只负责产生事件，控制器负责消费事件和维护状态，Tkinter 界面只负责绘制。运行时**只依赖 Python 标准库**，不需要安装任何第三方包。

---

## 界面截图

| 快速排序：比较与基准 | 冒泡排序：已就位后缀 |
| --- | --- |
| ![快速排序](docs/images/screenshot-quick.png) | ![冒泡排序](docs/images/screenshot-bubble.png) |

| 归并排序：写入与活动区间 | 选择排序：当前最小值 |
| --- | --- |
| ![归并排序](docs/images/screenshot-merge.png) | ![选择排序](docs/images/screenshot-selection.png) |

| 堆排序 | 排序完成 |
| --- | --- |
| ![堆排序](docs/images/screenshot-heap.png) | ![排序完成](docs/images/screenshot-completed.png) |

> 截图使用演示模式生成，固定随机种子 `42`、数组规模 `24`，便于复现和对比。

---

## 功能特性

- **六种算法**：冒泡、选择、插入、快速、归并、堆排序。
- **完整控制**：开始 / 暂停 / 继续 / 单步 / 重置 / 随机数组 / 数组规模 / 速度。
- **颜色高亮**：未排序、比较、交换/写入、已就位、基准、当前最小。
- **运行统计**：比较次数、移动次数、操作步数、已就位数量。
- **伪代码同步**：显示当前算法的伪代码，当前行高亮并自动滚动。
- **算法信息**：最好/平均/最坏时间复杂度、空间复杂度、稳定性、文字说明。
- **响应式画布**：窗口缩放时柱状图自动重绘；数组规模 ≤ 26 时显示柱顶数值。
- **演示模式**：命令行预置算法、规模、随机种子和步数，方便截图和课堂演示。
- **纯标准库**：Tkinter 为 Python 标准库，没有第三方运行时依赖。
- **单元测试**：10 项测试覆盖算法正确性、边界情况和控制器事件流。

---

## 快速开始

### 环境要求

- Python **3.10 或更高版本**（Windows 官方安装包默认包含 Tkinter）
- 无需安装第三方依赖

### 运行

```powershell
# 进入项目根目录
python main.py
```

或者：

```powershell
python -m sortlab
```

如果 `python` 命令不可用，可以尝试 `py main.py`，或在安装 Python 时勾选 “Add python.exe to PATH”。

### 运行测试

```powershell
python -m unittest discover -s tests -v
```

### 演示模式

演示模式可以预先生成某个算法的中间状态，适合截图、课堂演示和复现实验：

```powershell
python main.py --demo --algorithm quick --size 24 --seed 42 --steps 84 --topmost
```

参数说明：

| 参数 | 说明 | 默认值 |
| --- | --- | --- |
| `--demo` | 开启演示模式 | 关闭 |
| `--algorithm` | `bubble` / `selection` / `insertion` / `quick` / `merge` / `heap` | `quick` |
| `--size` | 数组规模（8—60） | `24` |
| `--seed` | 随机种子 | `42` |
| `--steps` | 预先推进的可视事件数 | `60` |
| `--topmost` | 窗口置顶，方便截图 | 关闭 |

---

## 操作说明

| 控件 | 作用 |
| --- | --- |
| 算法下拉框 | 选择六种排序算法之一 |
| 数组规模滑块 | 调整柱子数量（8—60），会重新生成数组 |
| 速度滑块 | 数值越大，动画越快 |
| 随机数组 | 生成一组新的互不相同的数值 |
| 开始 / 暂停 / 继续 / 重新开始 | 控制动画；完成后可重新播放同一组数组 |
| 单步 | 每次只推进一个可观察操作，适合逐步讲解 |
| 重置 | 恢复当前数组的初始状态，统计归零 |

**交互约定**：

- 运行或暂停时，算法、数组规模和“随机数组”控件会禁用，避免中途改变数据。
- 需要换算法或改规模时，先点击“重置”，再选择。
- 速度滑块随时可调，下一帧生效。
- 排序完成后，所有柱子变绿，状态栏显示“排序完成！”，按钮变为“重新开始”。

---

## 算法一览

| 算法 | 最好 | 平均 | 最坏 | 空间 | 稳定性 |
| --- | --- | --- | --- | --- | --- |
| 冒泡排序 | O(n) | O(n²) | O(n²) | O(1) | 稳定 |
| 选择排序 | O(n²) | O(n²) | O(n²) | O(1) | 不稳定 |
| 插入排序 | O(n) | O(n²) | O(n²) | O(1) | 稳定 |
| 快速排序 | O(n log n) | O(n log n) | O(n²) | O(log n) | 不稳定 |
| 归并排序 | O(n log n) | O(n log n) | O(n log n) | O(n) | 稳定 |
| 堆排序 | O(n log n) | O(n log n) | O(n log n) | O(1) | 不稳定 |

更详细的算法说明、事件模型和测试方案见 [Project_Requirements_and_Design.md](Project_Requirements_and_Design.md)。

---

## 项目结构

```text
SortLab/
├─ main.py                         # 程序入口
├─ sortlab/
│  ├─ __init__.py
│  ├─ __main__.py                  # python -m sortlab
│  ├─ events.py                    # 事件模型
│  ├─ metadata.py                  # 算法名称、复杂度、伪代码
│  ├─ algorithms.py                # 六种排序生成器
│  ├─ controller.py                # 控制器/状态机
│  ├─ theme.py                     # 颜色与字体
│  └─ ui.py                        # Tkinter 界面与动画
├─ tests/
│  └─ test_algorithms.py           # 单元测试
├─ docs/
│  ├─ images/                      # 截图与架构图
│  ├─ Git_Workflow.md              # 分支、提交、合并与冲突记录
│  ├─ Classroom_Demo.md            # 课堂演示脚本
│  └─ Submission_Checklist.md      # 最终提交检查清单
├─ tools/
│  ├─ capture_window.ps1           # 高清窗口截图脚本
│  └─ make_architecture_diagram.py # 架构图生成脚本
├─ Project_Requirements_and_Design.md
├─ AI_Prompts_Log.md
├─ LICENSE
├─ .gitignore
└─ requirements.txt
```

> `tools/make_architecture_diagram.py` 仅用于生成文档架构图，运行它需要 Pillow；运行主程序和测试不需要任何第三方依赖。

---

## 设计亮点

### 1. 事件驱动的分层架构

排序算法不直接操作界面，而是 `yield` 事件：

```python
yield CodeLine(3)
yield Compare(j, j + 1)
if a[j] > a[j + 1]:
    yield CodeLine(4)
    a[j], a[j + 1] = a[j + 1], a[j]
    yield Swap(j, j + 1)
```

- `algorithms.py`：只关心排序逻辑；
- `controller.py`：消费事件，维护统计和高亮；
- `ui.py`：只负责把状态画出来。

这样，算法可以在没有图形界面的情况下单独测试；新增算法时也只需要增加一个生成器。

### 2. 伪代码与动画同步

每个算法在 `metadata.py` 中保存伪代码；算法在关键操作前 `yield CodeLine(n)`，控制器记录当前行，界面用 `Text` 标签高亮并自动滚动。观众可以同时看到“柱状图在动”和“代码执行到哪一行”。

### 3. 暂停/继续/单步不阻塞界面

动画使用 `root.after()` 调度，而不是 `time.sleep()`。暂停时取消 `after` 任务；单步时只调用一次 `controller.step()`。因此界面始终可响应，不会出现“点按钮没反应”的情况。

### 4. 归并排序的诚实可视化

归并排序比较的是临时数组中的值，直接高亮原数组下标可能会“对不上”。因此项目使用 `CompareValues` 事件表示临时值比较，柱状图只高亮写入位置，并在状态栏显示写入的值。这样虽然牺牲了一点“比较高亮”，但避免了误导。

---

## 团队与贡献者

| 角色 | 姓名 | 负责内容 |
| --- | --- | --- |
| 组长 / 项目统筹 / 算法与界面 | 吴昊 | 架构、需求、六种算法、Tkinter 界面、Git 流程、集成与冲突解决 |
| 测试 / 文档 / 演示与交付 | 李沐儿 | 单元测试、README、AI 提示词记录、课堂演示、截图与交付检查 |

---

## Git 工作流

项目按功能拆分为多条分支，通过合并请求（Pull Request）合入 `main`：

- `docs/requirements`：需求与设计文档
- `feature/algorithms`：事件模型、排序算法、控制器和测试
- `feature/ui`：Tkinter 界面与动画
- `docs/delivery`：README、AI 提示词记录、课堂演示脚本
- `feature/ui-window-a` / `feature/ui-window-b`：制造并解决一次窗口参数合并冲突
- `pr/ci-docs`：添加 GitHub Actions 单元测试工作流（GitHub PR #1）

完整的分支、提交、合并和冲突解决记录见 [docs/Git_Workflow.md](docs/Git_Workflow.md)。GitHub 上的 PR #1 已合并：<https://github.com/wh13869/SortLab/pull/1>。最终提交前的检查项见 [docs/Submission_Checklist.md](docs/Submission_Checklist.md)。

---

## AI 使用说明

项目使用 DeepSeek Harness（以及 VS Code 中的 Claude Code / DeepSeek Harness 扩展）辅助完成架构设计、界面代码、调试和测试。AI 不是“生成后直接复制”，而是经过了人工阅读、运行验证、错误修正和补充测试。

三次代表性提示词、AI 原始输出和人工修改记录见 [AI_Prompts_Log.md](AI_Prompts_Log.md)。

---

## 课堂演示

课堂演示建议流程、讲解顺序和 Git 工作流讲述要点见 [docs/Classroom_Demo.md](docs/Classroom_Demo.md)。

---

## 开源协议

本项目采用 [MIT License](LICENSE) 开源。

---

## 参考

- Python 官方文档：<https://docs.python.org/3/>
- Tkinter 文档：<https://docs.python.org/3/library/tkinter.html>
- Git 文档：<https://git-scm.com/doc>
- Markdown 指南：<https://www.markdownguide.org/>
