# rtl-orfs

在 Codex 中用 `$rtl-orfs` 探索 RTL 微架构、验证功能，并在相同约束下比较功耗、性能与面积（PPA）。可以从一份新规格开始，也可以只检查已有模块，或在保持接口逐拍等价的前提下优化时序。

## 快速开始

1. 在 Codex 中打开本仓库，或将完整的 [`.agents/skills/rtl-orfs/`](.agents/skills/rtl-orfs/) 目录复制到目标项目的 `.agents/skills/` 下，保留子目录。
2. 提供设计规格或已有 RTL。若项目已有顶层、文件清单、宏、参数、SDC 和验证入口，请指明相应路径。
3. 在请求中写明**哪些行为必须保持、哪些结构允许改变、优先优化什么**。可以直接按下面的例子改写。

### 从规格探索架构

```text
使用 $rtl-orfs 设计一个 32 抽头定系数 FIR 滤波器。
每拍接收一个样本，输出延迟固定为 6 拍，中间计算不能截断。
允许改变数据流和运算组织。先估算吞吐上限和面积主项，
再实现并验证有竞争力的方案，在满足时序的前提下优先降低面积。
```

### 保持逐拍行为，优化时序

```text
使用 $rtl-orfs 优化现有 SRAM 控制器。保持每拍握手、读写顺序、
返回延迟和复位行为，不增加流水级，不放宽 SDC。
比较修改前后的全局 WNS、TNS、hold、违例端点和面积，
检查关键路径是否转移到上游，并尝试逐拍等价验证。
```

### 只做检查

```text
使用 $rtl-orfs 按项目文件清单和宏配置展开顶层，执行严格 SystemVerilog lint。
列出错误、未豁免警告和复现命令，不改 RTL，不运行综合。
```

### 可选的统一评测

单独调用 `$rtl-orfs` 无需安装 DSE 或 [rtl-eval](https://github.com/timjiang23/dse)。只有你或项目明确指定时才会使用该评测命令，安装工具或放置配置文件不会切换流程。

```text
使用 $rtl-orfs 优化这个仲裁器，按项目指定的 rtl-eval 和 eval.json 评测。
复用只读基线 runs/base/measure.json，保持时钟、测试与评分公式不变。
分别报告完成量、各流等待、时序、面积、平均功率和每次完成能耗。
```

## 如何选择与验证方案

- **开放式设计**有足够选择空间时，先比较至少三种实质不同的架构。用理论边界、周期模型或小实验筛选。允许重构且要求实现时，至少实测一种可行的独立替代结构。
- **多轮优化**保留可回退的基线。连续两轮全局 WNS 无实质改善、同一逻辑锥已做三轮局部修改，或瓶颈反复迁移时，重新检查状态组织、数据流和流水级边界。
- **多目标优化**先检查硬约束，再按原评分规则或 Pareto 取舍比较。固定频率下用实际提交衡量吞吐。复查间歇服务机会、复位后首笔有效事务和算术边界。合法反例会撤销该版资格。
- **验证与交付**按约定的观察点选择事务级检查、逐拍回归和适用的形式验证。单次评估或指定小修跳过架构枚举。放宽假设的实验仅用于诊断。

## 工具与结果口径

优先使用项目现有流程。使用 OpenROAD Flow Scripts（ORFS）时，需自行配置工具和工艺库。项目未指定工艺且新建 ASAP7 基线时，使用 **7.5T RVT TT**。默认只做到综合，不运行布局布线。

比较候选时固定工具、库、约束、评估阶段和工作负载。估算平均功率时，每版使用与其网表匹配的 VCD 或 SAIF，并报告活动标注覆盖率。综合后估算不含布线提取寄生。

有本地 Synopsys DC 反馈时，按流水级和逻辑段比较云端 ORFS 与本地目标库实测，记录偏差并调整候选排序。目标工艺验收以本地实测为准。项目探索记录、工艺库和受限报告保留在私有环境。

## 使用指南

| 任务 | 参考文档 |
| --- | --- |
| 复用统一评测基线与核对结果 | [可选评测入口](.agents/skills/rtl-orfs/references/rtl-eval.md) |
| 查看流程、默认配置和运行命令 | [技能入口](.agents/skills/rtl-orfs/SKILL.md) |
| 比较数据流、状态组织和资源分配 | [微架构探索](.agents/skills/rtl-orfs/references/architecture-exploration.md) |
| 估算性能极限，判断瓶颈的影响 | [性能建模与反事实实验](.agents/skills/rtl-orfs/references/performance-modeling.md) |
| 分析信息到达时间，重划流水级 | [时序架构](.agents/skills/rtl-orfs/references/microarchitecture-timing.md) |
| 减少冗余状态、搬移和无效活动 | [面积与功耗](.agents/skills/rtl-orfs/references/area-power-architecture.md) |
| 筛选候选，判断何时重审架构 | [优化与退出规则](.agents/skills/rtl-orfs/references/optimization-policy.md) |
| 选择观察点与证明方法 | [功能与等价验证](.agents/skills/rtl-orfs/references/verification.md) |
| 用目标工艺实测校准候选排序 | [本地 DC 反馈校准](.agents/skills/rtl-orfs/references/dc-correlation.md) |

## 守护测试

运行 `python3 -B -m unittest discover -s tests -v` 检查技能包、评测边界和案例投放。参见[测试说明](tests/README.md)运行独立 ORFS 综合与 STA，以及 40 个基础案例和 9 个专项案例的模型回归。测试代码位于技能目录外，使用技能时无需安装。
