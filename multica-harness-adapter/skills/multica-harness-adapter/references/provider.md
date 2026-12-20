# Agent provider 与凭据配置

确认目标 Agent、daemon 所在机器及运行账号、runtime、期望的模型 provider 和模型 ID。按需记录端点、认证方式、凭据引用、网络条件及计费身份。查明脚手架支持的 provider 配置入口。Issue 通过指派或调用已配置的 Agent 使用这条路由。

## 初始化执行机上的凭据目录

首次使用本机文件取密，或升级本 skill 的取密脚本时，以 **daemon 的运行账号**在执行机运行以下命令。由本机配置会话代为执行时，先确认会话和 daemon 对应同一机器和账号。skill 的安装器会复制包，执行机的初始化由此命令完成。

```sh
python3 "$SKILL_DIR/scripts/init_provider_credentials.py" zenmux.env
```

`SKILL_DIR` 是 skill 源码或安装目录。命令打印 daemon 主机上两个可用于配置的绝对路径，分别是 `~/.config/multica-harness-adapter/bin/read-env-secret.py` 和 `~/.config/multica-harness-adapter/credentials/zenmux.env`。凭据文件首次创建为空，重复初始化会更新脚本并保留已有凭据。可用 `--root` 指定同一账号拥有的其他目录。每套凭据可使用独立的 `<名称>.env`；同一系统账号可读的文件共享该账号的访问边界。

由凭据持有者将值写入文件，保持权限为 `0600`。文件使用 UTF-8 和单行 `NAME=value`，支持 `export ` 前缀、一对外层引号和整行注释。同名变量以最后一条为准，值按字面读取，行内 `#` 属于值。配置会话只接收脚本路径、文件路径和变量名，预检使用文件元数据与可读性检查。实际取密时，helper 只把选定值写到供脚手架消费的标准输出。

两份文件都是后续 Run 的依赖。轮换时由持有者更新原条目。迁移或清理前，先更新所有引用，并按授权验证新路径。已有自定义 helper 或密钥服务时，可以继续沿用用户指定的取密接口。

## Codex 的配置入口

若已有 runtime 的启动器负责 provider 和本地代理，例如 `cfuse --cx`，按 [Runtime 与模型选择](runtime-models.md) 绑定 runtime 和模型。检查 Agent 已有的 provider 覆盖是否与该启动器冲突。

用 `--runtime-id` 选已有 Codex runtime，用 `--model` 选模型 ID。把 provider 配置写入 Agent 的 `custom_args`，每个 `-c` 和对应表达式分别占一个数组元素。修改已有 Agent 时，回读并合并应保留的其他参数。以下是 ZenMux 的 JSON 数组示例，路径换成初始化回传的绝对路径，Python 使用 daemon 主机实际可用的解释器。

```json
[
  "-c",
  "model_providers.zenmux={name=\"ZenMux\",base_url=\"https://zenmux.ai/api/v1\",wire_api=\"responses\",supports_websockets=false,auth={command=\"/usr/bin/python3\",args=[\"/Users/daemon-user/.config/multica-harness-adapter/bin/read-env-secret.py\",\"/Users/daemon-user/.config/multica-harness-adapter/credentials/zenmux.env\",\"PROVIDER_ZENMUX_1_API_KEY\"]}}",
  "-c",
  "model_provider=\"zenmux\""
]
```

正确定义端点与凭据的对应关系再设置启动参数。HXP-39 用 Multica 0.14.0 和 Codex CLI 0.167.0-alpha.4.1 验证了一个私有 Agent 通过 `auth.command` 使用 ZenMux `deepseek/deepseek-v4.1-flash`。那次还需要本地 `model_catalog_json` 和 daemon 主机的代理。将确有需要的模型目录保存在执行机的持久位置，代理按该机的连通性配置。

如需通过 `custom_env` 配置代理，先核对 CLI 帮助。Multica 0.14.0 的 `agent env set` 整表替换。默认掩码的 `agent env get` 提供现有键，构造完整映射并用 `"****"` 保留已有值。省略的键会删除。若委派明确选择用 Multica 托管凭据，值会进入服务端存储，由有权限的提交程序用 `--custom-env-stdin` 传入。

## 回读与验收

回读目标 Agent 的 runtime、模型和 provider 启动参数，以及引用路径和变量名。只授权配置时，交付配置回读状态。已有 Run 或获授权试跑时，从 Multica Run ID 关联 Codex session ID，比对该会话的 `session_meta.payload.model_provider` 和目标轮的 `turn_context.payload.model`，同时检查 Run 终态及 Issue 上的回写。涉及账号或计费归属时，再匹配网关请求或用量回执。

HXP-39 验证的是单个 Agent 的 Codex + ZenMux 接法。同 runtime 并发使用独立身份、其他脚手架、Issue 或单次 Run 的原生 provider 覆盖各需各自的运行证据。
