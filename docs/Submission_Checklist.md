# 最终提交检查清单

> 对应《导论大作业》最终提交文件列表。  
> 项目主体、代码、文档、截图和本地 Git 历史已经完成；下面标有“需要你补充”的项目需要你的账号或团队信息。

---

## 1. 最终提交物对照

| 提交物 | 位置 | 状态 |
| --- | --- | --- |
| 代码托管仓库链接（完整 commit、分支、PR 记录） | 需创建 GitHub/Gitee 仓库并推送 | 需要你补充 |
| `Project_Requirements_and_Design.md` | 项目根目录 | 已完成 |
| `AI_Prompts_Log.md` | 项目根目录 | 已完成 |
| 完整程序源代码 | `main.py`、`sortlab/`、`tests/` | 已完成 |
| `README.md`（含运行指南、截图、团队分工） | 项目根目录 | 已完成 |

---

## 2. 提交前必须检查

- [ ] 运行测试：

  ```powershell
  python -m unittest discover -s tests -v
  ```

  预期：`Ran 10 tests ... OK`。

- [ ] 启动程序：

  ```powershell
  python main.py
  ```

  预期：出现 1280×800 深色窗口，默认 20 根柱子，按钮可点击。

- [ ] 选择快速排序，点击“开始”，确认柱子会动、统计会增加、伪代码行会高亮。
- [ ] 点击“暂停”“继续”“单步”“重置”，确认界面不卡死。
- [ ] 选择“归并排序”，确认写入位置高亮、状态栏显示“写入 a[k] = x”。
- [ ] 运行演示模式，确认截图可复现：

  ```powershell
  python main.py --demo --algorithm quick --size 24 --seed 42 --steps 84 --topmost
  ```

---

## 3. 需要确认或补充的信息

### 3.1 团队成员姓名

`README.md` 和 `Project_Requirements_and_Design.md` 的团队表已填写为 **吴昊、李沐儿**。如果课程要求 4—6 人且团队还有成员，请补充其余成员姓名和分工。

### 3.2 Git 提交邮箱

当前本地仓库的提交作者配置为：

```text
user.name = 吴昊
user.email = 2610570058@stu.henu.edu.cn
```

如果你的 GitHub/Gitee 邮箱或学校邮箱不是这个，请在推送前改成你的真实邮箱（至少保证能联系到你）：

```powershell
cd SortLab
git config user.name "吴昊"
git config user.email "你的真实邮箱"
```

> 已经产生的提交仍会保留原邮箱。如果老师不要求邮箱与账号一致，可以不改；如果要求，请用 `git rebase` 或重新初始化仓库后提交（可让助教/老师协助）。

### 3.3 远程仓库

1. 在 GitHub 或 Gitee 新建空仓库 `SortLab`。
2. 不要勾选“初始化 README/.gitignore/License”。
3. 按 [docs/Git_Workflow.md](Git_Workflow.md) 第 6 节推送：

   ```powershell
   git remote add origin <你的仓库地址>
   git push -u origin main
   git push origin --all
   git push origin --tags
   ```

4. 如果仓库设为私有，给任课教师添加访问权限。
5. 如果老师要求 PR 记录，按 `Git_Workflow.md` 第 6.3 节在平台上创建一次真实的 PR 并合并。

### 3.4 选题审核

作业要求“完成初步需求文档后提交教师审核，通过后再进入代码开发”。本项目已经完成代码，但如果老师要求补充选题审核记录，请把 `Project_Requirements_and_Design.md` 第 7 节的修改记录发给老师确认，或在课程平台提交设计文档。

---

## 4. 提交方式

按课程要求，把以下内容提交到课程平台对应作业处：

- 代码托管仓库链接（GitHub/Gitee）；
- `Project_Requirements_and_Design.md`；
- `AI_Prompts_Log.md`；
- 完整源代码（仓库或压缩包）；
- `README.md`。

如果平台只接受压缩包，可以把整个 `SortLab` 文件夹（包含 `.git` 目录）压缩后上传；保留 `.git` 可以保留完整提交历史。

---

## 5. 常见问题

**Q：远程仓库推送后，为什么看不到 PR 记录？**  
A：本地完成的是 `git merge --no-ff`，不是平台上的 Pull Request。需要按 `Git_Workflow.md` 第 6.3 节在 GitHub/Gitee 上实际创建并合并一次 PR。

**Q：老师要求 4—6 人团队，提交记录里成员名字不全怎么办？**  
A：README 和设计文档已填写为吴昊、李沐儿；如果课程要求 4—6 人且团队还有成员，请补充其余成员姓名，并让每位成员在自己的分支上至少提交一次（或在平台上认领对应 PR）。当前提交历史主要由吴昊完成，李沐儿的文档更新提交已加入。

**Q：运行 `python main.py` 提示找不到 Tkinter？**  
A：Windows 官方 Python 安装包默认包含 Tkinter；如果使用其他发行版，请重新运行安装包，勾选 “tcl/tk and IDLE”，或改用官方 Python 3.10+。

**Q：为什么 `tools/make_architecture_diagram.py` 需要 Pillow？**  
A：它只是生成文档架构图的开发工具，不是程序运行依赖。主程序和测试只用 Python 标准库；运行该工具时才需要 `pip install pillow`。
