---
name: rtl-orfs
description: 用于 SystemVerilog / Verilog RTL 开发、时序收敛、微架构设计空间探索（DSE）和 PPA 迭代。优先适配 Synopsys Design Compiler + PrimeTime 与实际晶圆厂 Liberty/SDC/RC 工艺数据；支持严格 lint、功能回归、等价检查、关键路径分析、setup/hold、多模式多角评估及可追溯的 RTL 增量优化。ORFS/Yosys 仅作为明确授权的开源代理流程，不作为目标工艺验收依据。
---

# RTL / Synopsys DC + PrimeTime

以项目现有的顶层、文件列表及顺序、宏、参数、目标工艺库、RC corner、SDC、operating condition、时钟与验证入口为准。用户已指定的默认目标流程为 Synopsys Design Compiler（DC）综合 + PrimeTime（PT）静态时序分析，使用项目实际晶圆厂库和约束。保持逐周期接口约定、复位、握手与延迟，除非任务明确变更。默认 RTL 优化评估止于 DC 综合及 PT 时序分析；若没有布局布线寄生数据，必须明确标记为 pre-layout/estimated，不得称为 signoff timing。不得自行替换 PDK、库、角、SDC 或 RC 设置。

## 先选任务范围

先提取用户的验收目标、硬约束、允许变化的行为和预算。区分规范要求、现有实现习惯与诊断假设。已有 DC 反馈时在挑候选前执行下方校准流程。

- **单次评估或指定小修**。直接做请求的分析、lint、验证、综合或修复。跳过架构枚举和多轮台账。
- **限定等价的优化**。锁定观察点和逐拍承诺，允许重组内部计算。多轮任务执行[候选与停滞规则](references/optimization-policy.md)。用户仅锁定接口行为时，不自动冻结全部内部状态。
- **开放式设计或 PPA 重构**。把已有架构视为基线。先读[架构探索与台账](references/architecture-exploration.md)和[候选与停滞规则](references/optimization-policy.md)。有选择空间时先比较至少三种实质不同的方案，用低成本实验筛选，再实现有竞争力的方案。允许重构且要求实现时，至少实测一个独立可行替代结构。记录受约束排除的方案。多目标时明确哪些是硬约束、哪些决定排序。时序达标后仍须按实际完成量和单位能耗评估与任务有关的取舍。每轮对照私有台账；连续两轮全局裕量无实质改善、同锥局部修改三轮、瓶颈反复迁移或收益停滞时，主动重审架构。
- **诊断实验**。按正式、诊断分别留存配置、激励和报告索引，注明偏离的假设及影响。只读评审也要分列两组记录，缺项标待补。若多个条件同时变化，说明无法单独归因，并逐项提出以正式配置为基线、每次只改变一个条件的复查方案。正式候选始终遵守硬约束，不得以诊断结果申报达标。

按目标读取下列指南，可同时适用。执行用户要求的实现与测试，不以列出构想结束优化任务。

- 吞吐、延迟、资源争用或反馈受限时，用[性能建模](references/performance-modeling.md)估计极限并做反事实实验。
- 时序或流水分级任务先用[信息可用时刻与流水级](references/microarchitecture-timing.md)检查可消除、可提前和可并行的计算，再优化逻辑实现。
- 面积、存储或功耗任务读[面积与功耗架构](references/area-power-architecture.md)，检查数据生命周期、状态冗余和无效活动。
- 实现变更或验证任务按[验证模式](references/verification.md)确定参考模型、观察点和证明义务。保留下方严格检查。

默认使用项目指定的 Synopsys DC + PrimeTime 流程。时序优化任务必须读取[Synopsys 时序优化流程](references/synopsys-timing-flow.md)，并结合[信息可用时刻与流水级](references/microarchitecture-timing.md)及[候选与停滞规则](references/optimization-policy.md)。只有用户明确要求或项目明确指定时，才使用 ORFS/Yosys 作为代理或交叉检查；代理结果不得替代目标工艺 DC/PT 验收。仅当用户明确要求或项目明确指定用 rtl-eval 做本次评测时，读[可选统一评测](references/rtl-eval.md)。

## 综合前的严格语法与 lint 检查（必过）

单独审阅 lint 时，以一行标明版本、入口、顶层、展开配置（清单顺序、include、宏、参数）、日志与退出码，缺项标明。失败或未完成时，同时写明「禁止综合、禁止交付」和解除阻塞的条件，不因此追加任务。

1. 综合前对每个待综合版本做严格 lint。修改并交付 RTL 时，交付前对最终版重跑严格 lint。若分轮评估修改版，首次请求就列出这两个检查时点。单次只读评估可复用输入与配置完全匹配的完整检查记录。
   优先用项目现有的严格 lint；没有时用 Verilator 执行 SystemVerilog 解析、顶层展开和 lint。使用与综合相同的 RTL 文件顺序、顶层、include、define、参数及必要的 IP 接口声明；检查本次实际交付的配置，不用单文件解析代替完整展开。
2. 在项目工作目录运行，例如 `verilator --lint-only --sv -Wall --top-module "$top" -f "$filelist"`。文件清单应包含项目的源文件、include 和宏；若综合有顶层参数覆盖，按工具要求传入同样的值（Verilator 用 `-GNAME=value`）。记录版本、命令、退出码和日志。
3. **语法或展开错误、未豁免 warning 都阻止进入综合及交付。** 尤其修复位宽截断或扩展、符号不匹配、隐式网线、端口漏接、未驱动或多驱动、组合环路、意外 latch 和不完整赋值。不用 `-Wno-fatal`、全局关警告或额外黑盒来凑通过。确有意图或无法改动的依赖，只接受按诊断类别和位置限定、带理由的项目豁免；不为语法/展开错误开豁免。现有入口若只打印 warning，也要检查日志，不能仅凭退出码放行。
4. 缺少工具、依赖或前端不支持时，尝试项目批准的兼容前端；仍无法完整检查就标为「lint 未完成」，不要把综合、仿真或 formal 当作替代，也不要报告通过。

## Synopsys DC 综合与比较（默认目标流程）

1. 优先调用项目已有的 DC Tcl/Makefile/脚本入口；先检查 DC 版本、许可证可用性、启动脚本、顶层、RTL 文件顺序、include/define/参数、目标库与链接库。不得凭空编写一套与项目不兼容的综合流程。
2. 使用项目真实的晶圆厂 .db/.lib、PVT corner、operating condition、RC corner、wire-load 或 physical/topographical 设置。保留原始配置；不猜测工艺节点、库名、corner、单位或 operating condition。
3. 使用与项目实现流程一致的 SDC。核查 clocks/generated clocks、clock latency/uncertainty、input/output delays、input transition/drive、output load、false/multicycle/max/min delay、case analysis、clock groups、max transition/capacitance/fanout 等。报告 unconstrained endpoints、未定义时钟、异常路径覆盖和约束冲突。不得为了让 WNS 变好而放宽约束、添加未经设计负责人确认的 false path/multicycle 或隐藏路径。
4. 先建立 baseline：记录 RTL 输入哈希、文件顺序、宏参数、DC 版本、库与 corner、SDC 哈希、综合选项、约束检查、面积及 timing reports。候选与 baseline 必须使用同一配置和同一评估阶段。
5. 使用项目批准的 DC compile/optimization 入口（例如项目既有的 compile_ultra 流程；不假设所有版本/许可证都支持相同选项）。保留完整 Tcl、日志、退出码、综合网表、约束和报告。至少收集项目适用的 report_timing、report_qor、report_area、report_constraint，并保存多条 max-delay 路径而不只看单条最差路径。
6. 对 timing-first 任务，按 setup WNS/TNS、path group、startpoint/endpoint、data arrival/required time、cell/net delay、逻辑级数、slew、capacitance、fanout、buffer、cell sizing 和相邻路径组分析。检查 max transition/capacitance/fanout 设计规则；同步检查 hold/min-delay 是否被破坏。WNS 改善不能掩盖 TNS、违例端点数或其他角恶化。
7. 如果项目具备 DC Topographical/physical-aware 综合并已授权使用，按项目既有流程运行并明确标注其估算寄生模型；否则普通 DC pre-layout 结果只作为综合阶段估计，不冒充布线后时序。
8. 任何配置、工具版本、库、角、SDC、compile 选项或分析阶段变化，都必须单独标注；若要比较 PPA，需对所有候选用同一口径重跑。报告缺失或路径未约束时不得推断为零违例或通过。

## PrimeTime 静态时序分析（默认时序评估工具）

1. 使用与 DC 候选匹配的综合网表、.db 库、SDC、operating condition、RC corner 和项目 PT Tcl。若已有 SPEF/SDF 或项目规定的寄生数据，按项目流程反标；没有寄生数据时明确标注 ideal/wire-load/estimated net delay 的分析口径。
2. PT 评估必须检查时钟与约束完整性、未约束路径、path groups、max/setup 与 min/hold。至少保存全局摘要及多条关键路径报告，按项目场景覆盖所有要求的 mode/corner；不能只报告单一 corner 的最好结果。
3. 对 setup 路径记录 startpoint、endpoint、path group、launch/capture clock、required/arrival、slack、cell delay、net delay、slew、capacitance、fanout、cell sequence、逻辑级数及可用的 derate/variation 信息。分清 cell delay 与 net delay；只有有寄生或物理证据时才把问题归因于布线。
4. 对 timing-first 优化，优先定位可由 RTL 改善的逻辑锥：串行依赖、晚到控制、宽 mux/priority chain、比较/归约深度、高扇出广播、重复译码、算术进位链、跨层级逻辑等。不要把纯物理 net delay、clock skew、SI/crosstalk 或不合理约束误判为 RTL 逻辑问题。
5. 记录全局 setup WNS/TNS、违例路径数、最差路径及多个 near-critical paths；同时记录 hold WNS/TNS、hold violations、recovery/removal、clock-gating checks、max transition/capacitance/fanout、unconstrained endpoints。若项目定义多模式多角，逐场景报告并按项目 signoff 规则判断，不跨场景取最好值代替最差要求。
6. DC 与 PT 数值可能因分析设置、寄生、SI、derate、variation、clock modeling 或工具选项而不同。DC 用于综合优化反馈；PT 按项目规定的分析精度作为时序评估依据。比较时先对齐网表、库、SDC、corner、RC、mode 和 parasitic 状态。
7. 没有 post-route SPEF/项目 signoff 环境时，报告应写明 pre-layout estimate 或 post-synthesis STA，不能宣称完成最终 timing signoff。

## 本地 DC 校准（有反馈时）

有本地 DC/PT 反馈时，先读 [dc-correlation](references/dc-correlation.md)。在本用户环境中，DC + 目标工艺库是默认综合流程，PT 是默认时序评估流程，不再把云端 ORFS + ASAP7 当作主基准。反馈记录用于跨轮候选排序和归因；敏感报告仅保存在授权私有位置。若额外使用 ORFS/Yosys 代理，必须单独标注，不能替代 DC/PT 实测。

## 综合后平均功耗

优先用**与报告网表匹配**的 VCD 或 SAIF。用项目门级仿真入口（没有时可用兼容的仿真器和同库的功能模型）在相同激励、频率、复位/空闲处理及统计窗口下，对每版综合网表分别生成活动文件。先检查当前版本的报告脚本是否支持相应活动参数。支持时例如

```bash
make -C "$ORFS_ROOT/flow" DESIGN_CONFIG="$config" synth-report \
  VCD_FILE="$vcd" POWER_FILE_SCOPE=tb/dut
```

支持 SAIF 时改传 `SAIF_FILE="$saif"`，不要同时传两种格式。缺少该报告入口时，用项目批准的功耗入口或支持相应格式的 STA 工具显式读取活动并报告功耗。即使只请求补测，也要列明每版网表、生成它的设计配置与 `FLOW_VARIANT`、同库功能模型及匹配的活动文件。检查日志中的活动标注、DUT scope、时钟、关键节点和覆盖率；零标注或覆盖不足时不要把结果作为工作负载功耗。报告 internal、switching、leakage、total，并注明这是无布线提取寄生的综合后估算。没波形时可单报默认活动粗估，不能与波形驱动结果混作同口径比较。

## 功能回归与等价验证

运行项目的功能回归。有意改变行为时验证新规格；如果声称保持功能和周期行为，交付前必须尝试等价检查，不把综合通过或仿真通过当成证明。优先用项目已有 formal/等价入口；没有时，对可支持的小型组合或单时钟设计，用 Yosys SAT 构建共享输入的 miter，比较观察点并对齐复位、初始状态、有效数据与周期延迟。明确合法输入约束并检查假设不互相矛盾、有效路径可达。不要通过过度约束消除真实失败。更复杂的设计使用合适的项目 formal 工具。RTL 与门级网表等价需要可解析的单元功能模型，不能用黑盒冒充证明。

有界检查通过标为「N 步无反例」；只有归纳或其他无界证明成功，才标为「在所列假设下已证明等价」。保留反例或日志，报告超时、缺依赖、不支持的单元或其他未完成原因。ORFS 综合的结构检查和后端 LEC 不替代这一步。

## 答复前自检

只核对本次委托涉及的项。把影响决定的条件、缺项和下一步写入答复或项目记录，无需另列自检表。单次检查不扩大任务范围。只读评审可提出必要的复核方案，不执行额外实验。

- **交付修改版**。核对各版综合前 lint、最终版 lint、回归及适用的等价或新规格验证。区分已收到的证据、待执行动作和未证明项。
- **提出下一轮实验**。给出新假设、可证伪预测和拒绝条件。时序重审列全局 setup/hold、TNS 和相邻级。性能回放列完成事件、固定负载与种子、短轨迹和代表负载的 RTL 校准、独立留出复核。
- **审阅证据**。DC 校准核对两侧各自的基线和候选，写明侧内固定项与跨侧差异。观察点不符时保留首个分叉的输入、关键状态、期望值和实际值。诊断与正式证据分别索引。

## 上游接口

- [Synopsys Design Compiler](https://www.synopsys.com/implementation-and-signoff/rtl-synthesis-test/design-compiler.html)
- [Synopsys PrimeTime](https://www.synopsys.com/implementation-and-signoff/signoff/primetime.html)
- [PrimeTime 数据表](https://www.synopsys.com/content/dam/synopsys/implementation%26signoff/datasheets/primetime-ds.pdf)
- [ORFS](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts)（仅作为用户明确要求的开源代理流程）
