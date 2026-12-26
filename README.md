# 电机助手 · motor

用中文接手电机工程、查找历史故障、复盘实验，也可以在第二天接着开发。适用于 Codex 本地工作流，包含关节伺服、云台、推进器和电调案例。

> 电机助手，ADC 回调次数只有 PWM 的一半，以前遇到过吗？

助手会找出 **FOC-001** 和 **ADC-002**，区分载波、硬件触发、回调入口与实际执行控制的次数。仅凭比例无法判断是中断超时还是触发配置差异。可以从[案例索引](motor/references/cases.md)和[控制时间轴](motor/references/control.md)核对每一步。

## 一键安装

需要本地 Codex 和 Python 3.11 或更新版本。只使用标准库，无需 GitHub 登录、管理员权限或额外 Python 包。

1. [下载 main 分支 ZIP](https://github.com/52debugder/motor-skill/archive/refs/heads/main.zip)，解压完整目录。
2. Windows 双击 **`install.cmd`**。其他系统在解压目录运行 `python3 -B install.py`。
3. 新开 Codex 对话，输入“电机助手，帮我看看这个工程，只读分析”。如果技能列表没有刷新，重启 Codex。也可手动输入 `$motor`。

已安装 Git 的用户也可以在 PowerShell 运行以下命令。

```powershell
git clone https://github.com/52debugder/motor-skill.git
cd motor-skill
.\install.cmd
```

默认安装到 `$CODEX_HOME/skills/motor`，未设置 `CODEX_HOME` 时使用 `~/.codex`。安装器会在用户级 `AGENTS.md` 追加限定于电机上下文的中文指引。它不会遍历或改写工程。通用口令只在电机上下文中生效，具体触发取决于会话和技能发现情况。

| 可选用法 | 作用 |
|---|---|
| `python -B install.py --dry-run` | 预览目录和将追加的指引，零写入 |
| `python -B install.py --no-router` | 只安装技能，不改用户级指引 |
| `python -B install.py --project "工程根目录"` | 另外为指定工程追加项目级 AGENTS.md 指引，适合经常说“继续开发”的工程 |

## 日常口令

| 你说 | 电机助手做什么 |
|---|---|
| 电机助手，帮我看看这个工程 | 核实仓库、构建目标、板卡与验证边界，保留现有改动 |
| 以前遇到过吗 | 查案例与可用的个人记录，说明适用条件和差异 |
| 记一下 | 提炼一条可复用经验，先给草稿 |
| 这个坑记住 | 记录故障现象、误判、证据与复核方法 |
| 复盘一下 | 分开实测、推算、假设、反证和下一步 |
| 更新经验 | 对比旧条目，确认后保留版本历史 |
| 今天收工 | 起草仅本项目可见的交接，含当前提交、改动、证据和未完成项 |
| 继续开发 | 取本项目最新交接，重新检查当前 Git 和硬件身份 |

## 半自动沉淀

出现值得复用的新证据时，助手会在当前对话给出一张经验卡。你只需回复中文或数字，无需自己维护文件。

| 回复 | 结果 |
|---|---|
| **1 · 保存** | 新经验保存到本机个人库，其他电机项目可以检索 |
| **2 · 修改后保存** | 先修改，再展示并等待你重新确认 |
| **3 · 暂不保存** | 丢弃本次草稿 |
| **4 · 仅本项目** | 本机保存，检索按工程根目录隔离 |

交接卡只允许选 4、2、3，直接回复“保存”按 4 处理。修订沿用原范围。未确认的草稿不写文件。保存一条 OPEN 故障不会把它标为解决。助手依据对话判断确认，工具核对内容、范围和项目，不能替代用户意愿判断。详见[口令与记录规则](motor/references/memory.md)。

## 案例和离线工具

43 个案例编号中，23 条附公开开发记录，20 条为通用排查题。检索结果用于建立假设。没有台架证据时不能宣称硬件通过。功率、标定、限流、NVM 等操作须遵循目标工程的授权和[验证门](motor/references/gates.md)。

```powershell
# 在仓库根目录检索公开题库
python -B -X utf8 motor/scripts/find_case.py "电机转快之后d轴电流偏大" --public
python -B -X utf8 motor/scripts/find_case.py ADC-002 --public

# 在临时环境运行回归，不连接硬件
python -B -X utf8 -m unittest discover -s tests -v
```

进一步阅读 [SKILL.md](motor/SKILL.md) · [新板与移植](motor/references/development.md) · [VOFA 记录分析](motor/references/experiments.md) · [项目卡](motor/assets/project.md) · [实验卡](motor/assets/experiment.md)。

## 私有数据、更新与迁移

- **公开内容**包括技能、排查方法、公开案例、脚本和模板。安装器和记录脚本不联网，不采集对话，不自动提交或推送。
- **个人内容**留在 `$CODEX_HOME/motor-data/`。首次确认才创建 `notes.sqlite3`。可选的历史资料位于 `legacy/`。原始录波和其他工程仍由使用者保管。项目隔离采用规范化绝对路径，数据库不加密，同一系统用户下切换登录账号仍可能读到本地记录。
- **换电脑**时先安装，待所有记录工具退出后，通过可信的私有渠道复制完整 `motor-data` 目录到新用户目录。目标已存在时先分别备份，避免覆盖。路径变化会使项目记录无法直接匹配，先核对工程身份和原路径。不要把此目录放进公开仓库。私有 GitHub 权限需要单独配置。
- **更新**时下载新版或执行 `git pull --ff-only`，重新运行安装器。相同版本不会重复追加指引。已有同名未托管技能或手工修改时停止覆盖。旧版文件及有改动的既有指引备份在 `$CODEX_HOME/motor-backups/`。
- **回退**时关闭使用该技能的会话，将 `skills/motor` 移出技能目录，按需恢复备份的旧技能。在对应 `AGENTS.md` 只移除 `<!-- motor-skill:start -->` 到 `<!-- motor-skill:end -->` 的段落。若文件仅有该段，可移走该文件。保留 `motor-data`。

