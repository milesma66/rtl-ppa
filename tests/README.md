# rtl-orfs 守护测试

## 离线检查

在仓库根目录运行。使用 Python 3.9+ 标准库，无需模型、网络、EDA 工具或另一份技能。

```bash
python3 -B -m unittest discover -s tests -v
```

GitHub Actions 在 main 推送、PR 和手动触发时运行离线检查。检查包内链接、关键规则文本、用例与判据一一对应、投放消息及多轮封存。修改等价措辞时请同时审查字面检查。通过这些检查不代表模型的行为通过。

## 实际 EDA 检查

使用带 Nangate45 的 ORFS，实测版本 bf9f1d2。需要 GNU Make、ORFS 所需的 Python 依赖、Verilator、Yosys/ABC 和 OpenSTA。设置 ORFS_ROOT，按安装位置设置 YOSYS_EXE、OPENSTA_EXE 和 PATH。该用例从 PATH 移除含 rtl-eval 的目录，请将 EDA 工具放在其他目录。测试在临时目录对计数器执行严格 lint，直接生成网表，再用 OpenSTA 复核 setup、hold 和 TNS。

```bash
RTL_ORFS_E2E=1 python3 -B -m unittest discover -s tests -v
```

## 独立模型回归

原有 40 例覆盖单次检查、限定等价、开放探索、停滞退出、DC 和验证。另有 9 例覆盖独立调用、可选评测、ORFS 版本、间歇进展、算术异常、映射失败、评分、组合与多分支校准。测试设计基于 1d094a4 版本起的行为回归，受限路径为虚构占位符。 [题面](cases.json) 中的数字、路径和日志均为模拟数据。[判据](rubrics.json) 只供独立评分者使用。

1. 固定提交、模型、推理档和权限。每例用全新会话。若使用 Codex 子代理，采用 `fork_turns="none"`。只向被测会话提供该提交中的技能目录和本例标准输出，不提供本仓库测试目录、其他回答或评分。不要让被测代理自行运行投放脚本。
2. 例如，主对话在仓库根目录提取单例首条消息。

```bash
python3 -B tests/behavior.py S01
```

3. 多轮案例必须先原样保存第一轮答复，再在同一会话发送下一条消息。下例的 `$PRIVATE` 是仓库外获准的私有目录。第二条命令会以排他方式新建首答存档，并将摘要写到标准错误。首答为空或封存失败时不会输出回执。

```bash
python3 -B tests/behavior.py D04
# 将首答保存为 "$PRIVATE/first.md" 后执行
python3 -B tests/behavior.py D04 --follow "$PRIVATE/first.md" "$PRIVATE/sealed.md"
```

4. 逐项核对可观察的回答、动作和时序。全部必要项满足且无禁项才记 PASS，语义等价可以接受。未执行记 NOT_RUN，漏发题面或漏存首答记 INVALID，必要项遗漏或实际采用禁项记 FAIL。保留所有批次的证据、失败与修复范围，分开报告全量和定向复测。不要发布真实私有记录或路径。
