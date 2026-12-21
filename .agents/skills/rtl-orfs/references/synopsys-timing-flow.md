# Synopsys DC + PrimeTime：时序优化执行规范

本指南适用于使用实际晶圆厂工艺库、以时序为首要目标的 RTL 优化。项目既有 Tcl、SDC、库设置和签核规则优先于本指南中的通用建议。不得猜测工艺节点、库文件、corner、RC、时钟或约束。

## 0. 先确认评估边界

在修改 RTL 前确认并记录：
- DC/PT 版本、执行入口、可用 license feature；不得尝试绕过 license。
- 顶层、RTL 文件有序清单、include、define、参数、UPF（如适用）。
- target/link libraries、operating condition、PVT corner、RC corner。
- SDC 版本及 hash：clocks/generated clocks、latency、uncertainty、input/output delays、loads/drives、exceptions、case analysis。
- 评估阶段：DC pre-layout、DC topographical/physical-aware、post-synthesis PT、post-route PT。
- 用户指定的主目标、硬约束、允许的 latency/throughput/面积变化。

如果缺少 SDC、库或顶层配置，先列出缺项并停止定量 PPA 声明。可以做 RTL 结构分析，但要标为定性建议。

## 1. 建立 baseline

用项目原有流程跑 baseline，保存：
- RTL 文件清单和内容 hash；
- DC Tcl、工具版本、库/corner、SDC hash 和完整日志；
- DC QoR/area/timing/constraint 报告及综合网表；
- PT Tcl、网表 hash、库、SDC、mode/corner、寄生来源；
- PT setup/hold summary、全局 WNS/TNS、违例数、unconstrained endpoints；
- 至少多条最差和 near-critical 路径，而非仅单条 worst path。

DC 结果用于综合阶段优化反馈。PT 结果按项目定义的分析阶段作为 STA 依据。若 PT 没有 SPEF/真实寄生，必须标记 pre-layout estimate，不称为 signoff。

## 2. 从 PrimeTime 关键路径定位 RTL 可优化因素

逐条阅读 path report，按逻辑锥分组并关联回 RTL：
- Startpoint / endpoint / path group / launch-capture clock；
- required time、arrival time、slack；
- cell delay 与 net delay 分解；
- 每级 cell、逻辑功能、slew、capacitance、fanout；
- 高扇出控制、buffer tree、长串行依赖、宽 mux、优先级链、比较/归约树、算术 carry chain；
- 路径是否受 clock skew、uncertainty、derate、SI、RC 或 exception 主导。

将关键路径分成：
1. RTL 逻辑深度主导；
2. 扇出/负载主导；
3. 物理互连/寄生主导；
4. 时钟/约束/分析口径主导；
5. 混合型或证据不足。

只有前两类通常能直接通过 RTL 重构改善；物理和时钟类问题要明确提出需要后端/约束团队确认，不能伪装成 RTL 优化成果。

## 3. RTL 优化假设与实验

每个候选必须先写出：

> 当前瓶颈证据 → RTL 结构假设 → 预期改善的路径段/逻辑层级 → 可能副作用 → 验证与拒绝条件

优先评估：
- 将晚到控制从宽数据路径中移出，早到信号预译码，晚到信号只驱动窄选择；
- 将串行条件判断改为并行判断，减少 priority chain；
- 将宽比较、归约、译码或选择拆分/分层，实测平衡深度与扇出；
- 对算术路径分析位宽、符号扩展、进位依赖和可并行部分；
- 复制局部译码/控制以降低扇出，但同时检查新增逻辑面积、D 端负载和上游路径；
- 重新分配流水级或寄存中间结果，仅在用户允许 latency/throughput 改变且协议验证通过时进行。

不要仅凭 RTL 行数、门数直觉或布尔表达式简洁程度判断时序。每次优先改变一个主要因素；架构组合实验需另做单项消融以便归因。

## 4. DC + PT 迭代

每个候选按固定流程：
1. 保存独立 RTL 快照/分支和 hash。
2. 跑严格 lint；lint 不通过不得综合。
3. 跑项目功能回归；保持逐拍等价时执行项目 formal/equivalence。
4. 用同一 DC Tcl、库、corner、SDC 和 compile 设置综合。
5. 用同一 PT 流程分析对应网表；如有 SPEF，保持同一 RC extraction 口径。
6. 对比 global setup WNS/TNS、violating endpoints、path-group WNS、top-N critical paths、hold、面积和设计规则。
7. 检查关键路径是否迁移，以及 near-critical path 是否恶化。
8. 记录候选、证据、结论和回退点。

候选排序以用户的时序硬约束和项目 signoff 规则为准。不能用某条路径改善抵消其他路径组或 corner 的回归。若主目标只看 setup，也必须检查 hold 和设计规则不被破坏。

## 5. 多模式多角与约束纪律

- 使用项目指定的所有 functional/test/low-power modes 与 signoff corners；若任务只允许子集，明确标记为局部诊断。
- 不自行删掉路径、改变 false path/multicycle、放宽 uncertainty、改变 clock latency 或漏掉 generated clocks。
- 检查 unconstrained endpoints、unclocked sequential cells、missing input/output delays、disabled arcs 和 case analysis。
- 同时看 setup/max 与 hold/min；按项目规则检查 recovery/removal、clock gating、pulse width、max transition/capacitance/fanout。
- 对 OCV/AOCV/POCV、SI/crosstalk 等设置按项目 PT 脚本执行；不得自行替换 derate 或关闭 SI 来制造改善。

## 6. 结果表达

必须区分：
- DC 综合阶段 timing estimate；
- PT post-synthesis/pre-layout STA；
- PT 使用 post-route SPEF 的 post-route STA；
- 项目正式 signoff timing。

报告包括工具版本、库/corner、SDC、寄生状态、场景、baseline/candidate hash、setup/hold WNS/TNS、违例数、top paths、关键路径 cell/net delay 分解、面积变化、功能验证状态和未确认项。

不得只报告最好 corner 或最好路径；不得把估算结果写成 signoff；没有真实数据时不编造改善百分比。
