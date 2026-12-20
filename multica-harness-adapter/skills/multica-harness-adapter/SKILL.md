---
name: multica-harness-adapter
description: 根据既有项目规则、运行手册或 Codex Desktop 逻辑项目，配置或复核 Multica 的项目资源、Agent 工具及模型 provider、持续协作方式。适用于将既有 harness 接入 Multica，或排查配置与实际运行上下文的差异。
---

# 将既有 harness 配置到 Multica

从用户要交给 Multica 的具体工作开始。区分配置会话所在目录、用户指明的源项目和目标 Multica 工作区；三者可以各不相同。

1. **读懂这次委派。** 从仓库规则、运行手册或用户指明的配置入口，找出执行者、所需规则与工具、工作位置、产物和接收方。沿引用找到任务真正使用的资源。若输入是 Codex Desktop 逻辑项目，按 [Desktop 项目发现](references/codex-projects.md) 读取完整目录清单。任务只需要一个执行者时就配置一个，后续角色可以按需添加。
2. **设计目录协作。** 涉及本地目录时，先按[目录协作模式](references/directories.md)梳理各角色和会话共享哪些资源、写到哪里、哪些任务需要同时运行、如何交接。沿用源项目已有约定，独立交付和需要合并的并行任务分别考虑独立子目录和 Git worktree。此时无需选定平台执行模式。
3. **适配 Multica。** 定位目标后端、工作区、执行设备与 runtime，读取相关 Project、Agent 和绑定。按 [Multica 配置与回读](references/multica.md)选择主目录、附加资源和原生执行模式，核对哪些约定由平台满足、哪些需要角色或工具执行。共用约定进 Workspace Context，业务范围和资源入口进 Project，角色职责与技能进 Agent，本轮要求和交付进 Issue。沿用业务系统已有的目标、作业台账和验收标准。对会改变派工、共享范围或写入行为的未决事项，先查源规则，仍有歧义再向用户澄清。
4. **实施本次所需的差异。** 按上述适配方案选择 CLI 操作。需要持续推进时，把交付条件、唤醒对象、验收动作写清楚；用原生 runtime 承接下一轮。有 QC 退回原执行者的协作时，将[返工交接](references/rework.md)里的适用指令交付到协调者可见的上下文。
5. **交付配置。** 列出已复用或修改的对象、对应规则入口、后续执行如何开始，以及仍依赖设备或权限的条件。回读关键绑定。用户只要求方案时交付差异；配置授权与实际业务启动分别按请求执行。实际读写、并发或交接行为存疑时，针对该疑点验证，标明观察到的条件和未验证项。

按用户选定的 runtime 和认证方式配置 Agent。使用普通 Codex runtime 接入 Codex 订阅时，沿用执行环境中对应账号的 Codex CLI 登录态。委派指定模型 provider、网关或计费身份时，按 [Agent provider 与凭据配置](references/provider.md) 选择配置方式，其中普通 Codex runtime 可以按 Agent 配置自定义 provider。配置会话只处理凭据引用。

用户选用已有 `cfuse --cx` runtime 或要求从 runtime 当前目录选模型时，按 [Runtime 与模型选择](references/runtime-models.md) 核对执行机、发现模型并回读 Agent 绑定。复用现有 Agent 时，先核对其 runtime 与模型。
