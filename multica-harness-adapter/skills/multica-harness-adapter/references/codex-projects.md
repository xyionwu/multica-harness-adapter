# 从 Desktop 逻辑项目取得输入

配置会话可以位于另一个项目。用**用户点名的源项目**查询本机 Codex app-server。从已加载的本 skill 所在目录执行：

```sh
python3 scripts/codex_project.py --name 'arbor-ais-research'
```

输出为项目名、app-server 项目 ID、主目录和附加目录。出现同名项目时，用候选目录消歧，给脚本传 `--id ID`。脚本通过 `project/list` 查找并通过 `project/read` 取得有序 roots；Desktop 的会话工具有时只返回一个 path，且两个接口使用的项目 ID 可能不同。该协议随 Codex 版本演进。不可用时，从 Desktop 项目设置核对目录或让用户提供已有清单。

从主目录读适用的项目规则，再跟随其显式指向的依赖配置。附加目录可能是另一个有独立维护权的仓库，也可能继续指向数据、工具或外部存储。只展开当前角色用到的部分。技能在非标准子目录时，以项目规则引用的实际文件为准。

例如某研究项目以 research 为主目录，依赖配置指向 experiment-helper，helper 再指向 datasets、checkpoints 和 tests。配置 worker 时，给它实际需要的方法、资料入口与允许的操作。Desktop 聊天历史、隐式 memory、系统/用户 skills 和插件的可用性取决于目标 runtime。关键决策若只在聊天里，基于用户授权把必要部分写入持久可读的说明或 Issue。
