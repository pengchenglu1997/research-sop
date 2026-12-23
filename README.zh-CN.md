# Research-SOP

**面向计算社会科学，从选题讨论到投稿前交付。** [English](README.md) · [Skill 入口](research-sop/skills/research-sop/SKILL.md) · [可运行示例](examples/connected/README.md)

你可以从一个话题、一份数据、一篇旧稿或一条审稿意见开始。既能只讨论一个判断，也能要求 AI 持续完成研究设计、数据分析、论文写作、修改和本地投稿包准备。最终由作者决定是否投稿。

> 我有一份图书推荐日志，想分析用户画像。先判断数据能支持什么，再写成论文，比较两个会议的投稿方向。把还没有证据的部分单独列出来。

## 使用本地新版

Codex 可以使用 [research-sop/skills/research-sop](research-sop/skills/research-sop/) 目录，也可以在源码仓库运行以下命令，生成含核查工具的独立包。

```
python tools/pack_skill.py research-sop.zip
```

将压缩包内的 research-sop 文件夹解压到选定的技能目录，保留已有版本。入口名为 `$research-sop`。Claude 使用当前版本的插件目录，入口为 `/research-sop:research-sop`。市场安装的版本可能滞后。本地记录与交付工具需要 Python 3.10 或更高版本，PDF 读取和扫描依赖见 `tools/requirements.txt`。研究判断、写作及分析还需要相应模型、数据权限与运行环境。

| 视图 | 用途 |
|---|---|
| 今天 | 恢复进度，定位变动的证据、受影响的段落与待解决问题 |
| 问题 | 从具体场景发展理论，比较解释，确定适用边界 |
| 研究 | 形成设计，执行分析，记录结果与局限 |
| 论文 | 生成和修改整稿，管理候选会议、Track、审阅意见与交付物 |
| 资料库 | 复用核验过的来源、方法、测量工具和当届投稿规则 |

暂时不选会也可以继续写作。每篇论文可有多个候选方向。详见[交付流程](research-sop/skills/research-sop/references/production.md)、[研究记录](research-sop/skills/research-sop/references/workspace.md)和[投稿前检查](research-sop/skills/research-sop/references/publication.md)。

旧项目保留原有记录，可按需显式调用旧命令。以下评测结果来自历史版本，不能代表新版的科研表现。

## 两分钟试用（不需要 Claude）

```
git clone https://github.com/pengchenglu1997/research-sop
cd research-sop
pip install -r tools/requirements.txt
python research-sop/scripts/check_stats.py examples/demo/draft.md
python research-sop/scripts/verify_quotes.py --text src=examples/demo/source.txt --quotes examples/demo/quotes.json --all
```

## 市场安装与旧版可选配置

需要 Claude Code、Python 3.10 以上和 git。在 Claude Code 里：

```
/plugin marketplace add pengchenglu1997/research-sop
/plugin install research-sop@research-sop
```

以下配置供旧版兼容命令使用。想跨项目保留个人档案、偏好、想法记录和会议档案，可运行一次 `python <插件目录>/scripts/init_home.py`，它建立你的数据目录，只写一行指针，不改设置，也不改 `CLAUDE.md`。先加 `--dry-run` 可以
看它会做什么。再运行 `pip install pymupdf pypdf` 装脚本用到的包。之后在项目里用 `/research-sop:kickoff` 立项，用 `/research-sop:next` 看下一步。

可选：接 Zotero 和 Obsidian。插件不带 MCP 服务器；怎么连 Zotero、怎么建一个能用 Obsidian 打开的文献库，见 `docs/zotero-obsidian.md`。

## 更新和卸载

Claude Code 只在版本号变了时才更新插件，这里每次发布都会升版本。在命令行里：

```
claude plugin marketplace update research-sop
claude plugin update research-sop@research-sop
```

然后重启 Claude Code。卸载：

```
claude plugin uninstall research-sop@research-sop
claude plugin marketplace remove research-sop
```

卸载不动你的数据：`research-home` 文件夹、建过的文献库，以及指针文件 `~/.claude/research-home` 和 `~/.claude/library-root`，要删请自己删。运行过 `tools/install.py` 的，要手动从 `~/.claude/settings.json` 删掉它加的 hook，从 `~/.claude/CLAUDE.md` 删掉它加的两段，或者用它在旁边留的备份（`settings.json.pre-kit-<日期>`、`CLAUDE.md.bak-kit-install`）还原。

## 九个旧版兼容命令

| 技能 | 什么时候用 |
|---|---|
| `kickoff` | 新项目：研究简报、项目档案、想法审查 |
| `next` | 接着做：核对状态文件和磁盘上的实际情况 |
| `gate` | 过门：每一项都标明是查验、声明，还是要你本人确认 |
| `idea-evaluator` | 动手之前：谁在乎、致命缺陷、最接近的工作 |
| `deep-research` | 文献综述：逐条核对引文，没打开的文献不能提供发现 |
| `is-academic-writer` | 写作、审查、回复审稿人 |
| `venue-review` | 模拟审稿，用会议已录用论文做校准 |
| `retro` | 出错之后：把教训评级并写成规则修改 |
| `sop` | 查看流程 |

## 已经证明和没有证明的

- 这是一个人的系统，来自一个领域。门槛是否比细心的人更能抓错，**没有测过**。
- **做过一次对照，结果没有偏向插件**（`eval/baseline/`，设计在运行前写定）：三篇合成稿件、96 个埋好的缺陷、27 次运行，不装插件找到 97%，提示里给一段检查清单找到 100%，装插件找到 98%，误报相近。缺陷太容易，三组拉不开；而且看来没有调用插件的 skill：启用插件只把红线放进了会话，规则要靠 skill 才会被读到。0.17.0 起 hook 还会把任务导向对应的 skill；在三次检查运行里，装插件的会话都调用了审稿 skill，也读了平台数据规则（`eval/baseline/REACH-CHECK.md`；只说明规则能到达会话，不说明有帮助）。
- **第二轮对照也不利于插件**（`eval/round2/RESULTS.md`，设计和判定标准在运行前写定，改动都有记录）：稿件更难之后，试跑里不装插件的会话审稿仍找到全部 48 个难缺陷。改成只让它写投稿信、不要求检查，它也主动提出了 70% 的问题；提示里加一句"认真核对"的提出 86%，装插件的 79%，明确要求用插件写作 skill 的 61%。让它提议论文的贡献，装插件的提议被评为好的比例低于加一句提醒的（28% 对 39%），踩中预设陷阱也更多（18 条中 2 条对 0 条）。skill 都被调用了，路由也照着走了，但走到的路由（投稿材料包；按研究者档案决定选题路径）本身不核对证据，照着走的会话读的材料反而更少（`eval/round2/DIAGNOSIS.md`）。
- **修改后的第三轮仍没有超过"一句提醒"**（`eval/round3/RESULTS.md`，新材料、新提示，设计在造材料之前写定）：用 0.18.0，让会话写投稿信、摘要或新闻稿，装插件的提出了 76% 的问题，加一句提醒的 77%，两者都没有的 58%；装插件的把错误写进去的更多（8% 对 4%）；明确要求用写作 skill 的提出 83%。提议贡献时，装插件的提议 44% 被评为好，加提醒的 50%。按预先写定的标准两项仍不利于插件，但差距比第二轮小了。会话读的材料多了，但没有一次运行用插件的核对脚本。
- `examples/trial/` 里是埋了缺陷的试跑，失败的也写了。没有不装插件的对照，只能说明流程能跑通。
- 规则是请模型遵守的，只有脚本真正强制执行。

## 许可证

MIT（`LICENSE`），`THIRD_PARTY_NOTICES.md` 另有说明的除外。早先来自 HKUSTDial/Supervisor-Skills 的文字已删除并改写，
来源和核对办法见 `research-sop/PROVENANCE.md`。没有经过律师审查。
