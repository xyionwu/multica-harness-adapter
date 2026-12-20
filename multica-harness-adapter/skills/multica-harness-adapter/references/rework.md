# QC 退回同一工作项时的协调者指令

适用于 QC 判定需要返工，且由原 Builder 在原子项继续执行的项目。配置会话可把下面这一段写进协调者 instructions 或交接步骤。也可以把完整说明作为可分配的 skill 交给协调者。引用配置端私有文件时，先确认下一轮 runtime 能读到它。

> 收到 QC 退回意见时，定位原子项、负责 Agent、QC 判词和轮次。先查该轮是否已经产生 run。已派出的沿用其 run ID；待派出的先写明修改要求，再执行项目约定的返工动作。查到本轮面向原 Builder 的新 run 后，再等待交检。若请求超时，先对账再重试。

医疗试点第三轮曾出现子项由 `in_review` 改回 `todo`，协调者开始等待，但没有新 Builder run。在采用同一默认状态派工的项目，使用 `in_review → backlog → todo` 并允许启动；已有自定义 workflow 时，沿用该 workflow 的交接动作。同一轮选择一种派工途径。用 `issue runs <子项 ID> --output json` 核对负责 Agent、run ID 与触发来源。已有 run 处于 `waiting_local_directory` 时，它已入队。若协调者占用同一原地执行目录，结束当前轮次以释放目录，实际开工看 run 的启动时间。
