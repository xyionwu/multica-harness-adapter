# Multica Harness Adapter

通过 [multica-harness-adapter](multica-harness-adapter/skills/multica-harness-adapter/SKILL.md) 将已有项目、目录协作规则和模型配置接入 Multica。

## 用户级安装

在仓库根目录运行以下命令。使用其他宿主时，将目标目录换成该宿主的用户技能目录，例如 Antigravity CLI 的 `~/.gemini/antigravity-cli/skills`。

```sh
dest="$HOME/.agents/skills"
mkdir -p "$dest"
ln -s "$PWD/multica-harness-adapter/skills/multica-harness-adapter" "$dest/"
```

开启新的宿主会话后，按 [Multica 配置与回读](multica-harness-adapter/skills/multica-harness-adapter/references/multica.md) 确认目标工作区和执行设备。凭据保存在仓库外。

可选脚本 `runtime/cfuse-cx` 依赖本机 cfuse 和固定版本的 Codex 引擎 0.161.0。使用前请核对 [runtime 与模型选择](multica-harness-adapter/skills/multica-harness-adapter/references/runtime-models.md) 和脚本中的路径。

## 许可证

本项目采用 [MIT + NO CLAUDE License（MITNC-1.0）](LICENSE)。
