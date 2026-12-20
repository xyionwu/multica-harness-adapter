# Runtime 与模型选择

1. **定位已有 runtime。** 用同一个 Multica profile 和工作区执行 `mc runtime list --output json`。按用户选定的设备或 daemon、runtime 名称、在线状态和自定义 profile 来源确认 runtime ID。需要消歧时用 `mc runtime profile list` 或在 Runtimes 页面核对启动器。对 `cfuse --cx`，确认 profile 的启动入口实际调用该模式。Multica 协议族是 `codex`，Codex 会话的模型 provider 是 `codefuse`，启动器管理本地 Responses 代理。独立的 `cfuse proxy` 是另一入口。
2. **发现当前模型。** 选定在线 runtime 后，用 Agent 模型选择器的刷新功能，或用下方脚本复用同一 profile 的登录态。API 先 `POST /api/runtimes/{runtime_id}/models?force=true`，在 `pending` 或 `running` 时用返回的请求 ID 轮询 `GET /api/runtimes/{runtime_id}/models/{request_id}`。从 `completed` 的 `models` 读取精确 `id`。遇到离线、失败、超时、空目录或不支持选模型时，报告发现状态，待恢复后再选。`runtime list` 的 metadata 用于识别 runtime。
3. **确定要写入的 ID。** 用户指定的模型须匹配所选 runtime 目录中的 ID。若用户只指定 `cfuse --cx`，展示实时选项并请用户选择。若明确要求沿用已有绑定，回读现有 runtime 和模型，并核对显式模型仍在目录中；发现空值或不匹配时，列出可选项再确认。目录的 `default` 是推荐标记。Codex 和 Claude Code 的 TUI 各自有引擎偏好，Agent 模型留空也可能从 Run 配置继承另一个值，所以显式填写所选 ID。
4. **按授权写入并回读。** 创建或更新时一起传 `--runtime-id "$RUNTIME_ID" --model "$MODEL_ID"`。保留无关设置，检查已有 provider 参数、thinking level 和 service tier 是否适用于新 runtime 和模型。用 `mc agent get "$AGENT_ID" --output json` 回读 `runtime_id` 和 `model`。需要验证执行时，按 [Provider 验收](provider.md#回读与验收) 关联已有 Run，或在获得试跑授权后观察实际 Run。

## CLI 会话下的模型发现

```sh
python3 "$SKILL_DIR/scripts/discover_runtime_models.py" \
  --profile "$PROFILE" --workspace-id "$WORKSPACE_ID" "$RUNTIME_ID"
```

脚本从已有 CLI profile 加载 API 地址和登录态，仅输出模型 ID、标签和默认项标记。使用默认 CLI profile 时省略 `--profile`。模型发现请求只刷新目录。

HXP-40 验证了 `cfuse --cx` 的派发、同一会话续问和 CodeFuse provider。HXP-41 的目录当时包含 `GLM-5.3` 和 `DeepSeek-V4.1-Flash-1017`，标记的默认项为 `Ling-3.0-Flash-VL`。显式绑定 `GLM-5.3` 的 Agent 成功运行。留空的对照 Agent 继承了 Run 配置里的 `gpt-6.2-sol`，调用被 cfuse 拒绝。具体模型和默认标记以实时目录为准。
