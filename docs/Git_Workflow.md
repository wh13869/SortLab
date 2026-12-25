# Git 工作流、分支与冲突解决记录

> 项目：SortLab 排序算法可视化演示器  
> 仓库：本地 Git 仓库（`main` 分支为最终集成结果）  
> 说明：本文记录分支开发、提交、合并、冲突解决和远程发布步骤。文中的 commit hash 来自当前本地仓库。

---

## 1. 分支策略

项目采用“功能分支 + 合并到 main”的工作方式：

```text
main
├─ docs/requirements         需求与设计文档、架构图
├─ feature/algorithms        事件模型、六种排序算法、控制器、单元测试
├─ feature/ui                Tkinter 界面、深色主题、动画控制
├─ docs/delivery             README、AI 提示词记录、截图、课堂演示脚本
├─ feature/ui-window-a       冲突演练：窗口宽度改为 1260
└─ feature/ui-window-b       冲突演练：窗口宽度改为 1240
```

**约定**：

- `main` 始终保存可运行、已集成的代码。
- 每个成员在自己的功能分支上开发，不在 `main` 上直接堆功能代码。
- 合并时使用 `--no-ff`，保留合并提交，方便在历史中看出“哪条分支、什么时候合入”。
- 功能分支完成后，通过 Pull Request 由另一名成员审查，再合并到 `main`。
- 合并前先拉取最新 `main`，合并后运行测试和程序验证。

---

## 2. 提交信息规范

提交信息使用“类型 + 范围 + 简述”的格式：

| 前缀 | 含义 | 示例 |
| --- | --- | --- |
| `chore:` | 仓库初始化、配置 | `chore: 初始化 SortLab 仓库与基础配置` |
| `feat(scope):` | 新功能 | `feat(ui): 实现 Tkinter 可视化界面与动画控制` |
| `fix(scope):` | 修复问题 | `fix(ui): 统一窗口宽度为 1280 并解决合并冲突` |
| `test(scope):` | 测试 | `test(controller): 添加事件控制器与单元测试` |
| `docs(scope):` | 文档 | `docs(requirements): 添加需求与设计文档、架构图` |
| `merge:` | 合并分支 | `merge: 合并 feature/algorithms（算法与控制器）` |

这样做的目的是让 `git log` 一眼能看出每一条提交是“功能、修复、测试还是文档”，也方便追溯问题。

---

## 3. 实际提交历史

```text
* ae44a89 fix(ui): 统一窗口宽度为 1280 并解决合并冲突
|\
| * 59a277a (feature/ui-window-b) feat(ui): 将窗口宽度调整为 1240（分支 B）
* |   06bcd81 merge: 合并 feature/ui-window-a（窗口宽度 1260）
|\ \
| |/
|/|
| * 2747ec2 (feature/ui-window-a) feat(ui): 将窗口宽度调整为 1260（分支 A）
|/
*   d7d1e3a merge: 合并 docs/delivery（README、AI 日志与截图）
|\
| * b734844 (docs/delivery) docs(ai): 添加 AI 提示词记录与课堂演示脚本
| * 00fe122 docs(readme): 完善 README、运行截图与截图工具
* |   3cdfbbd merge: 合并 feature/ui（Tkinter 界面）
|\ \
| * | eb6f435 (feature/ui) feat(ui): 实现 Tkinter 可视化界面与动画控制
| * | b4e3aa7 feat(ui): 添加深色主题与配色常量
| |/
* |   2bcab3f merge: 合并 feature/algorithms（算法与控制器）
|\ \
| * | 460ceb4 (feature/algorithms) test(controller): 添加事件控制器与单元测试
| * | 99506a8 feat(algorithms): 实现六种排序算法与事件模型
| |/
* |   f26150c merge: 合并 docs/requirements（需求与设计文档）
|\ \
| |/
|/|
| * 2c43030 (docs/requirements) docs(requirements): 添加需求与设计文档、架构图
|/
* 1fd5032 chore: 初始化 SortLab 仓库与基础配置
```

> 以上历史截至冲突解决提交 `ae44a89`；本文档和 `docs/Submission_Checklist.md` 在后续文档提交中加入，因此当前 `git log` 的最顶端还会多出 `docs(git): ...` 提交。

---

## 4. 本地合并记录与 GitHub PR

下表 #1—#6 是本地 `merge --no-ff` 的合并记录；GitHub 上的实际 Pull Request 见 4.1。

| PR | 分支 | 合并提交 | 主要内容 | 状态 |
| --- | --- | --- | --- | --- |
| #1 | `docs/requirements` | `f26150c` | 需求与设计文档、架构图、架构图生成脚本 | 已合并 |
| #2 | `feature/algorithms` | `2bcab3f` | 事件模型、六种排序算法、控制器、10 项单元测试 | 已合并 |
| #3 | `feature/ui` | `3cdfbbd` | 深色主题、Tkinter 界面、动画状态机 | 已合并 |
| #4 | `docs/delivery` | `d7d1e3a` | README、AI 提示词记录、截图、课堂演示脚本 | 已合并 |
| #5 | `feature/ui-window-a` | `06bcd81` | 冲突演练分支 A：窗口宽度 1260 | 已合并 |
| #6 | `feature/ui-window-b` | `ae44a89` | 冲突演练分支 B：窗口宽度 1240 | 已合并，冲突后统一为 1280 |

> 说明：本地的 `merge --no-ff` 提交保留了分支合并关系。GitHub 上的实际 PR #1 已合并，见 4.1；本地合并记录和 GitHub PR 共同构成团队协作证据。

### 4.1 GitHub Pull Request

| PR | 分支 | 标题 | 合并提交 | 状态 |
| --- | --- | --- | --- | --- |
| [#1](https://github.com/wh13869/SortLab/pull/1) | `pr/ci-docs` | ci: 添加 GitHub Actions 单元测试工作流 | `b3b6c93` | 已合并，CI 检查通过 |

---

## 5. 合并冲突记录

### 5.1 冲突是怎么产生的

在 `main` 已经集成全部功能后，我们故意制造了一次冲突，模拟“两名成员同时修改主窗口初始化参数”：

- 分支 A `feature/ui-window-a`：把 `sortlab/ui.py` 中的 `WINDOW_WIDTH` 从 `1280` 改为 `1260`。
- 分支 B `feature/ui-window-b`：把同一行从 `1280` 改为 `1240`。

合并顺序：

```powershell
git checkout main
git merge --no-ff feature/ui-window-a -m "merge: 合并 feature/ui-window-a（窗口宽度 1260）"
git merge --no-ff feature/ui-window-b -m "merge: 合并 feature/ui-window-b（窗口宽度 1240）"
```

第二次合并时，Git 报错：

```text
Auto-merging sortlab/ui.py
CONFLICT (content): Merge conflict in sortlab/ui.py
Automatic merge failed; fix conflicts and then commit the result.
```

`sortlab/ui.py` 中出现：

```text
<<<<<<< HEAD
WINDOW_WIDTH = 1260
=======
WINDOW_WIDTH = 1240
>>>>>>> feature/ui-window-b
```

### 5.2 如何解决

1. 用 `git status` 确认冲突文件是 `sortlab/ui.py`。
2. 阅读冲突双方：A 分支改为 1260，B 分支改为 1240。
3. 小组协商后决定统一为 1280，因为：

   - 初始设计文档和截图都按 1280 宽度制作；
   - 1280 在最小宽度 1120 和常见投影分辨率之间更平衡；
   - 统一起始宽度可以避免两种布局在三处代码中不一致。

4. 手动删除冲突标记，保留：

   ```python
   WINDOW_WIDTH = 1280
   ```

5. 重新运行测试和程序，确认：

   ```powershell
   python -m unittest discover -s tests -v
   python main.py --demo --algorithm quick --size 24 --seed 42 --steps 84 --topmost
   ```

6. 提交解决结果：

   ```powershell
   git add sortlab/ui.py
   git commit -m "fix(ui): 统一窗口宽度为 1280 并解决合并冲突"
   ```

### 5.3 冲突解决后的验证

- `git log --graph` 可以看到两条分支各自的提交和最终的合并提交 `ae44a89`。
- `sortlab/ui.py` 中 `WINDOW_WIDTH = 1280`，没有残留冲突标记。
- `python -m unittest discover -s tests -v`：10 项测试全部通过。
- 重新启动程序并截图，窗口布局与设计文档一致。

---

## 6. 发布到 GitHub / Gitee 的步骤

本地仓库已经完成，只需要一个远程仓库即可交付。以下以 GitHub/Gitee 为例：

### 6.1 创建远程仓库

1. 登录 GitHub 或 Gitee。
2. 新建一个空仓库，例如 `SortLab`。
3. **不要**勾选“初始化 README / .gitignore / License”，避免和本地历史冲突。
4. 如果设为私有仓库，记得在平台设置里给任课教师添加访问权限。

### 6.2 添加远程地址并推送

```powershell
cd SortLab

# 当前远程仓库（已配置）
git remote add origin https://github.com/wh13869/SortLab.git

# 推送 main
git push -u origin main

# 推送所有功能分支，保留分支记录
git push origin --all

# 推送标签
git push origin --tags
```

如果是 Gitee，地址形如：

```text
https://gitee.com/<你的用户名>/sortlab.git
```

### 6.3 创建 PR 记录

GitHub 上已经创建并合并了第一个真实 PR：

- PR #1：<https://github.com/wh13869/SortLab/pull/1>
- 标题：`ci: 添加 GitHub Actions 单元测试工作流`
- 源分支：`pr/ci-docs`，目标分支：`main`
- 合并提交：`b3b6c93`
- CI：GitHub Actions 单元测试检查通过

后续如果还需要 PR，可以按以下流程：

1. `git checkout -b feature/xxx`
2. 提交并推送分支
3. 在 GitHub 上新建 PR，选择 `main` 作为目标分支
4. 等待检查通过，点击 Merge pull request
5. 本地执行 `git checkout main && git pull origin main` 同步

### 6.4 检查远程仓库

推送后打开仓库，确认：

- `main` 分支包含 `main.py`、`sortlab/`、`tests/`、`docs/`、`Project_Requirements_and_Design.md`、`AI_Prompts_Log.md`、`README.md`。
- 分支列表能看到 `feature/algorithms`、`feature/ui`、`docs/requirements`、`docs/delivery`、`feature/ui-window-a`、`feature/ui-window-b`、`pr/ci-docs`。
- 网络克隆后能运行：

  ```powershell
  git clone <仓库地址>
  cd SortLab
  python -m unittest discover -s tests -v
  python main.py
  ```

---

## 7. 常用命令速查

```powershell
# 查看状态
git status --short

# 查看提交历史
git log --oneline --graph --decorate --all

# 查看某次提交
git show --stat <commit>

# 创建功能分支
git checkout -b feature/xxx

# 合并分支（保留合并提交）
git merge --no-ff feature/xxx -m "merge: 合并 feature/xxx"

# 拉取最新 main
git checkout main
git pull origin main
```

---

## 8. 本次 Git 流程的收获

- 分支隔离让“算法”“界面”“文档”可以独立提交，合并前不会互相覆盖。
- 使用 `--no-ff` 保留了每次合并的上下文，历史更清楚。
- 冲突并不可怕：先看 `git status`，再打开冲突文件，理解双方意图，协商保留正确版本，最后重新运行测试。
- 提交信息规范能明显提高代码审查效率。
- 远程仓库不是“最后一步才想起来”的事：最好在项目一开始就建好仓库、保护 `main`、约定 PR 流程。

---

> 相关文档：[README](../README.md)、[需求与设计文档](../Project_Requirements_and_Design.md)、[AI 提示词记录](../AI_Prompts_Log.md)、[课堂演示脚本](Classroom_Demo.md)
