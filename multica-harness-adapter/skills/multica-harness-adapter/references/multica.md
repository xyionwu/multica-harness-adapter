# 通过原生 CLI 配置与回读

## 定位并复用

优先使用当前设备的 `multica`。若不在 PATH，macOS Desktop 安装中可检查 `/Applications/Multica.app/Contents/Resources/app.asar.unpacked/resources/bin/multica`。用 `version` 和相关命令的 `--help` 核对当前版本。读取用户指定 profile 的 `workspace list`，确定目标工作区 ID。多个后端或同名项目时，先消歧；只有任务确实要求新工作区时才创建。示例中 `mc` 是便于限定作用域的 shell 函数：

```sh
mc() { "$MULTICA_BIN" --profile "$PROFILE" --workspace-id "$WORKSPACE_ID" "$@"; }
mc project list --output json
mc runtime list --output json
mc agent list --output json
```

根据已有对象 ID 读取 Project、资源、角色和已分配技能。比较职责、runtime、执行设备、技能版本或内容；同名仅是候选。复用满足本次委派的对象，局部追加缺项。已有共享 Agent 的变更也会影响其他使用者，范围不合适时为本项目单独配置。一次写入的结果不明时，按 ID 或稳定的目标和属性查回对象后再决定是否补发。保留既有 Project 描述、工作区背景和其他角色绑定。

## 将目录协作设计映射到 Multica

依照[目录协作设计](directories.md)选择执行机上的启动位置。一个 Project 在同一 daemon 上最多绑定一个本地目录，原生执行模式为 `in_place` 或 `worktree`。选择能满足任务启动和并发要求的主目录，在 Project 中说明附加资源的设备、路径、用途和协作规则，或引用执行者可访问的手册。路径声明本身不授予权限。

| 协作要求 | 适配与核对 |
|---|---|
| 只读 | 可作为附加输入。要求零写入时另选启动位置，runtime 可能在启动目录写入指令和资源清单。 |
| 并行 · 独立子目录 | 可将共享父目录作为附加资源，在 Issue 指定任务路径，角色指令或分配工具约束写入范围。若共用同一 `in_place` 主目录，Run 可能排队。需要同时运行时，核对可用的独立启动位置和调度能力，无法满足时说明限制。 |
| 并行 · Git worktree | 绑定的 Git 仓库可用原生 `worktree`，附加仓库按项目既有方式建工作树。另行协调共享写入点。 |
| 串行 | 同一真实主目录的 Multica Run 可利用 `in_place` 排队。若还有外部会话或其他入口写入，所有写入者须遵循共同锁协议或交给唯一写入者。 |
| 无约束 | 按启动需要选原生模式，保留设备权限与平台排队行为。 |

例如两个 Builder 分别写 `tasks/A/` 和 `tasks/B/` 时，回读主目录绑定和两个 Issue 的交付路径。若已获授权验证并发，分别检查两个 Run 的执行时间是否重叠、实际写入是否越界、汇总是否由指定角色完成。只回读配置时，将实际并发标为未验证。

实际权限取决于目标角色、runtime 沙箱、主机、路径与资源额度。仅在需要确认时，做相称的实际操作。已有实测中，单一 research root 的原生 Codex run 在 `danger-full-access` 下读写了 helper 的一个组输出目录、一个 datasets 组和一个 tests 组；checkpoint 根缺失，写权限未知。这个结果不能外推到受限沙箱，也无需为复现结果放宽权限。

## 按需配置

| 原规则的归属 | 操作入口 |
|---|---|
| 工作区所有角色共用的约定 | `workspace get`、`workspace update --context-stdin`。更新时合并既有正文。 |
| 项目职责、资源和执行位置 | `project create/update`、`project resource list/add/update`。本地目录填 Project ID、daemon ID、执行机的绝对路径和原生模式；可检出的代码也可以使用项目仓库资源。 |
| 角色及其工具 | `agent create/update`，配置对应 runtime、职责、输入、交付对象及模型。自定义模型 provider 按 [Agent provider 与凭据配置](provider.md) 处理。skill 导入工作区后分配给角色；MCP 从工作区库分配给所需 Agent。 |
| 单次任务及协作 | Issue 持有本轮要求、负责人和产物。项目已有 Workflow 时核对状态处理者和交接。需要条件唤醒时核对父子关系、接收 Agent、触发条件与已有规则；周期或 webhook 入口按需选 Autopilot。 |

选择已有 `cfuse --cx` 自定义 runtime 或需要查当前模型目录时，使用 [Runtime 与模型选择](runtime-models.md) 获取对应设备上的精确模型 ID。

举例，变量值均来自上述发现或源规则。只选本次授权且尚缺的动作：

```sh
mc project resource add "$PROJECT_ID" --type local_directory \
  --daemon-id "$DAEMON_ID" --local-path "$PRIMARY_DIR" --execution-mode "$MODE"
mc agent create --name "$ROLE" --runtime-id "$RUNTIME_ID" --instructions "$INSTRUCTIONS"
mc skill import --file "$SKILL_ARCHIVE"
mc agent skills add "$AGENT_ID" --skill-ids "$SKILL_ID"
mc project resource list "$PROJECT_ID" --output json
mc agent skills list "$AGENT_ID" --output json
```

本地 skill 打包时让 `SKILL.md` 位于归档根，并带上它引用的脚本、模板和参考文件。导入的是内容快照。已有同名项时先核对内容及其他使用者，再决定复用、更新或单独命名。目标角色需要一段始终生效的约定时，将它写入 instructions；按条件才用的方法更适合分配成 skill，并在职责中标明触发条件。

## 按交接条件配置持续推进

让协调者在下一轮从 Issue 或约定产物恢复工作。若需求是子项交付后验收，在父项确认负责人、子项和已有的子项完成唤醒；已有规则能满足要求时直接复用。若要显式监听某一个子项，可在父项创建一次性条件：

```sh
mc issue wakeup create "$PARENT_ID" --agent-id "$COORDINATOR_ID" \
  --until-issue "$CHILD_ID" --until-issue-state done --mode once \
  --instruction "核对子项交付和验收条件，在父项记录结论。"
```

核对该角色有权被调用，执行设备可领取 run，所需技能和资料在该 runtime 可用。若用户要求验证实际交接，再查看 run 的触发来源、产物与接收者的验收结果。配置会话中的路径、聊天历史和工具权限不能用作执行端的验收证据。

[CLI 参考](https://multica.ai/docs/cli) · [项目资源](https://multica.ai/docs/project-resources) · [Skills](https://multica.ai/docs/skills) · [Issue 唤醒](https://multica.ai/docs/issue-wakeups)
