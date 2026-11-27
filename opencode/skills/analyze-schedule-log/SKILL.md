---
name: analyze-schedule-log
description: >-
  分析本地最新一次智能排产日志。输出各阶段耗时、变量/约束增量、
  求解状态、hint 策略、换产剪枝效果；如果失败则诊断原因。
  Use when user says 分析排产日志、排产分析、排产耗时、为什么求不出解、
  analyze schedule log、排产诊断、分析最新排产。
---

# 智能排产日志分析

## 工作流

> **目标**：从 `logs/` 目录下最新的 info 日志中，提取最后一次智能排产运行的完整画像，
> 输出结构化 Markdown 报告，含排产概览、建模阶段耗时、分阶段求解耗时、换产模型规模、失败诊断。
>
> **唯一必需输入**：无（自动定位最新日志和最后一次运行）；用户可选指定日志文件路径。
> **不要**要求用户手动提供日志内容或字段值。

### Step 1: 定位最新排产日志文件

按文件修改时间倒序遍历 `logs/info-*.log`，找到第一个包含 `智能排产开始` 的文件。
若用户指定了路径则使用指定路径。若所有日志文件均无排产记录，向用户确认。

```bash
# 逐文件查找含排产记录的最新日志
for f in $(ls -t logs/info-*.log); do
  if rg -q '智能排产开始' "$f"; then echo "$f"; break; fi
done
```

### Step 2: 定位最后一次排产运行

从日志尾部向前搜索，找到最后一条 `智能排产开始`，提取：

- **线程名**（如 `http-nio-8081-exec-2`）：用于界定本次运行的所有日志行
- **开始时间戳**
- 同时找对应的 `智能排产结束`，提取 **status** 和 **elapsedMs**

```bash
# 最后一次排产开始
rg '智能排产开始' <logfile> | tail -1

# 最后一次排产结束
rg '智能排产结束' <logfile> | tail -1
```

> **关键**：后续所有 Step 只提取**该线程名**在该时间段内的日志行，排除其他并发请求的干扰。
> 用 `rg '<pattern>' <logfile> | rg '<thread>'` 过滤。

### Step 3: 提取排产概览

| 数据 | 日志关键字 | 提取字段 |
|------|-----------|---------|
| 策略信息 | `智能排产策略信息` | strategyName, strategyCode, hardConstraints JSON |
| 求解配置 | `CP-SAT 求解nacos配置` | totalTimeLimitSeconds, stageTimeLimitSeconds, maxUnknownRetryCount, numSearchWorkers, randomSeed, maxBlocksPerDetailLine |
| 上下文摘要 | `CP-SAT 上下文摘要` | demandProductCount, candidateLineCount, workDayCount, timeBucketCount, schedulableSlotCount, capacityEntryCount |
| 模型构建完成 | `CP-SAT 模型构建完成` | products, lines, workDays, buckets, variables, constraints, numSearchWorkers |

对 hardConstraints JSON，提取每个 key 和 bool 值，用 ✓/✗ 表示。
对求解配置 JSON，只提取上表中列出的关键字段，其余忽略。

### Step 4: 提取建模阶段

```bash
rg 'CP-SAT 建模阶段完成' <logfile> | rg '<thread>'
```

每行提取：`stageName`, `elapsedMs`, `addedVariables`, `addedConstraints`, `totalVariables`, `totalConstraints`

按出现顺序排列，同时汇总：
- 建模总耗时 = 最后一条 `CP-SAT 模型构建完成` 的时间 - 第一条建模阶段开始的时间
- 或直接用 `CP-SAT objective_prefix_model` 行的 `modelBuildMs`

> **参考下方的建模阶段参考表**，为每个阶段标注类型（默认/条件），便于诊断时判断约束来源。

#### 建模阶段参考表

下表列出 `PackScheduleConstraintPlanBuilder.buildConstraintPlan` 中所有建模阶段的完整语义。
**默认阶段**（无条件加入 CpModel）与**条件阶段**（依赖 hardConstraints 配置或业务开关）分别标注。
实际日志中只出现本次运行启用的阶段。

| # | stageName | stageKey | 向 CpModel 添加的内容 | 类型 | 启用条件 |
|---|-----------|----------|----------------------|------|---------|
| 0 | variables | — | 全部稀疏决策变量：x[p,l,t] BoolVar(产品p在机组l桶t有生产)、q[p,l,t] IntVar(产量0..cap)、start[p,l,t] BoolVar(块起始)、u[l,t] BoolVar(机组活跃)、productLineUsed[p,l] BoolVar、lineCompletion[l] IntVar、makespanBucket IntVar | **默认** | 无 |
| 1 | AssignmentConstraintBuilder | assignment | 单产品/机组/桶约束 sum(x)=u | **默认** | 无 |
| 2 | PackScheduleBlockVariableBuilder | —（不作为独立诊断阶段） | 块语义(start/productLineUsed绑定/段数上限) + 编号边界(startOrdinal/endOrdinal) + 块属性(Element: startTime/endTime/firstQty/firstCapacity/firstBucketMinutes/previousActive) | **默认** | 无 |
| 3 | CapacityConstraintBuilder | capacity | q>=x, q<=cap\*x | **默认** | 无 |
| 4 | ContinuityConstraintBuilder | continuity | 连续性编码(ATMOST_ONE/SEQUENTIAL/AUTOMATON) | **默认** | 无 |
| 5 | MustFulfillDemandConstraintBuilder | must_fulfill_demand | sum q = demandScaled(p), 不允许超产/欠产 | **默认** | 无 |
| 6 | SameMaterialPlanOrderConstraintBuilder | same_material_plan_order | 后计划不能在前计划完成前开工: x[p_curr,l,t]=1 => sum\_{t'<t} q[p_prev,l,t'] >= demand | **默认** | 无 |
| 7 | HistoryStartContinuityConstraintBuilder | history_start_continuity | 续排机组首桶必须紧接上一轮末桶; 无续排则 no-op | 条件 | hardConstraints 含 `history_start_continuity` |
| 8 | MaxSimultaneousMachinesConstraintBuilder | max_simultaneous_machines | sum_l u[l,t] <= maxOpen(t) | 条件 | hardConstraints 含 `max_simultaneous_machines` |
| 9 | DueDateConstraintBuilder | due_date_control | 窗口外 q=0; 窗口内 sum q >= dueDemand | 条件 | hardConstraints 含 `due_date_control` |
| 10 | FeederMaterialConsistencyConstraintBuilder | feeder_sync_production | m[g,p,t]=max\_{l∈L(g)} x[p,l,t]; sum_p m <= 1 | 条件 | hardConstraints 含 `feeder_sync_production` 或 isFeederRelationshipEnabled |
| 11 | ChangeoverConstraintBuilder | changeover_structure_control | Circuit 约束(机组块排序); 换产弧时序: release+tau<=start; 首桶产能扣减换产时长; materialChange/incomingArc 状态注册 | 条件 | hardConstraints 含 `changeover_structure_control` |
| 11' | ProductionSequenceConstraintBuilder | production_sequence | 仅约束块间排序无换产时间窗（changeover_structure_control 未启用时的降级版本） | 条件 | hardConstraints 不含 `changeover_structure_control` |
| 12 | ForbidReturnToFinishedMaterialConstraintBuilder | forbid_return_to_finished_material | arc[p→q]=1 => fulfilled(p) AND startPos(q)>=G(p), 完成后不可回切 | 条件 | isForbidReturnToFinishedMaterialEnabled |
| 13 | NonHeadTailFullBucketConstraintBuilder | non_head_tail_full_bucket | 多桶块首桶和中间桶按名义桶产能满产; 仅尾桶允许不满 | 条件 | hardConstraints 含 `non_head_tail_full_bucket` |
| 14 | MatMonthContinueConstraintBuilder | mat_month_continue | 前缀 OR 状态链 s[l,t]: 前月物料必须先产 | 条件 | hardConstraints 含 `mat_month_continue` |
| 15 | SynchronizedBoundaryConstraintBuilder(STOP) | sync_stop | 所有使用机组共享最终桶位置; 互斥机组无共享候选则不齐停 | 条件 | hardConstraints 含 `sync_stop` |
| 16 | FirstBucketStartConstraintBuilder | first_bucket_start_control | leadingIdle => maxOpen 已达; 或 lineUsed => u[t_first]=1 | 条件 | isFirstBucketStartControlEnabled |
| 17 | MakespanObjectiveBuilder | — | makespan 变量与约束 | 条件 | buildObjectiveLayers 或 hasObjectiveTerm(makespan) |
| 18 | objectives | — | 目标辅助变量、层绑定约束、model.minimize(objectiveVar) | 条件 | buildObjectiveLayers=true |

> **默认阶段**：variables / assignment / block_structure / capacity / continuity / must_fulfill_demand / same_material_plan_order（共 7 个，block_structure 不作为独立诊断阶段）。
> **条件阶段**：其余阶段均需 hardConstraints 配置或业务开关才会加载到 CpModel。
> 11 与 11' 互斥：启用 changeover_structure_control 用 ChangeoverConstraintBuilder，否则降级为 ProductionSequenceConstraintBuilder。

### Step 5: 提取分阶段求解

按时间顺序收集该线程的以下日志行：

| 数据 | 日志关键字 | 用途 |
|------|-----------|------|
| 求解开始 | `分阶段种子求解开始` | 阶段 key、名称、变量数、约束数、时限 |
| 求解跳过 | `分阶段种子求解跳过` | 标记跳过（复用上一阶段） |
| hint 复用 | `分阶段种子求解复用上一可行阶段解` | hintCount |
| hint 清空 | `分阶段种子求解主动清空提示` | clearedHintCount + reason |
| hint 写入 | `分阶段种子求解写入换产弧提示` | arcHints, blockHints, lineHints |
| hint 策略 | `阶段求解提示` | hintStrategy(NONE/REUSED/CLEAR_ALL), hintCount, sourceStage |
| 运行画像 | `CP-SAT 阶段运行画像` | status, elapsedMs, branches, conflicts, wallTimeSeconds, deterministicTime |
| 可行性完成 | `分阶段可行性检查完成` | feasible, remainingGlobalBudgetSeconds |
| 未知重试 | `CP-SAT 阶段返回 UNKNOWN` | retryAttempt, retryTimeLimitSeconds, hintStrategy |
| 重试上限 | `阶段重试次数已达上限` | maxRetryCount |
| 无可用解 | `分阶段种子求解未获得可用解` | 最后失败状态 |
| 求解超时 | `CP-SAT 求解超时` | lastFeasibleStageKey |

对**同一 stageKey** 的多次尝试（首次 + retry），合并显示：
- 首次和每次 retry 的 status、wallTime、branches、conflicts
- hint 策略变化

### Step 6: 提取换产模型规模

```bash
rg '换产模型规模' <logfile> | rg '<thread>' | tail -1
```

提取：productBlockCount, candidateArcCount, prunedArcCount, prunedByMaterialOrder（如有）,
realArcCount, materialChangeArcCount, targetCapacityConstraintCount,
changeoverAddedVariables, changeoverAddedConstraints

### Step 7: 诊断

根据最终排产状态和最后一个失败阶段的 status：

#### INFEASIBLE — 证明无解

1. 定位**首个 INFEASIBLE 阶段**（可能是诊断二次确认阶段）
2. 识别**上一可行阶段**（`lastFeasibleStageKey`）
3. 计算两阶段间的**约束增量**：从建模阶段表中求差
4. 分析 INFEASIBLE 的原因方向：
   - 约束增量过大（新增约束 >> 变量）→ 新增约束过紧
   - 换产弧被大量剪枝（realArcCount << candidateArcCount）→ 可行路径不足
   - targetCapacityConstraintCount=0 → 换产时长超过首桶容量，几乎所有跨物料弧被淘汰
5. **条件约束排除法**：两阶段间新增的如果是**条件阶段**（参考建模阶段参考表），
   该约束可被策略关闭——这是首选排查方向。建议用户在策略 hardConstraints 中
   关闭对应 key 重新排产，确认是否为该约束导致无解。
6. 给出建议：放宽哪个硬约束、调整哪个参数

#### UNKNOWN — 超时未确认

1. 分析 branches/conflicts 比值：
   - branches 极低 + wallTime 长 → presolve/initialization 阶段卡住，可能是 linearizationLevel 过低
   - branches 极高 + conflicts 低 → 搜索空间爆炸，需要更多剪枝或更好 hint
   - branches 高 + conflicts 高 → 正在搜索但时间不够
2. 分析 hint 策略：
   - hintStrategy=NONE 且 hintCount=0 → 没有搜索提示，从零开始
   - hintStrategy=CLEAR_ALL → 重试时清空了提示，损失了方向
3. 分析 deterministicTime：若 >1000 说明模型本身复杂度极高
4. 给出建议：调整求解参数、增加时限、插入中间阶段

#### OPTIMAL / FEASIBLE — 正常

直接输出成功信息，附带总耗时和目标值（如有）。

### Step 8: 输出报告

严格按以下模板输出。表格对齐，数字右对齐。保持简洁，不加多余解释。

```markdown
# 智能排产日志分析报告

## 排产概览

| 项目 | 值 |
|------|---|
| 日志文件 | <filename> |
| 运行线程 | <thread> |
| 开始时间 | <startTime> |
| 版本ID | <versionId> |
| 策略 | <strategyCode> |
| 硬约束 | due_date=✗, changeover=✓, max_machines=13, first_bucket=✓, feeder_sync=✓, sync_stop=factory_first |
| 产品/机组/工作日/桶 | 9 / 16 / 24 / 576 |
| 可排产槽/产能条目 | 6462 / 16700 |
| 搜索线程/随机种子 | 12 / 1 |
| 阶段时限/总时限 | 100s / 800s |
| 最大重试/最大块数 | 2 / 3 |
| 总耗时 | <elapsedMs>s |
| 最终状态 | <status> |

## 建模阶段

| 阶段 | 类型 | 耗时ms | +变量 | +约束 | 累计变量 | 累计约束 |
|------|------|-------:|------:|------:|--------:|--------:|
| variables | 默认 | 219 | 56615 | 0 | 56615 | 0 |
| ... | ... | ... | ... | ... | ... | ... |

建模总耗时: <modelBuildMs>ms

> 类型列: **默认** = 无条件加入 CpModel; **条件** = 依赖 hardConstraints 配置或业务开关。

## 分阶段求解

| 阶段 | 状态 | wallTime(s) | branches | conflicts | detTime | hint | 重试次数 |
|------|------|----------:|--------:|---------:|--------:|------|--------:|
| assignment_capacity_calendar | OPTIMAL | 6.78 | 0 | 0 | 0.45 | NONE | 0 |
| ... | ... | ... | ... | ... | ... | ... | ... |

> 跳过的阶段用 `(跳过,复用<stage>)` 标注在状态列。
> 多次重试用逗号分隔各次结果。

## 换产模型规模

| 指标 | 值 |
|------|---:|
| 产品块数 | 108 |
| 候选弧 | 774 |
| 剪枝弧(时间窗) | 549 |
| 剪枝弧(同物料序) | 0 |
| 实际弧 | 225 |
| 异物料弧 | 9 |
| 产能约束 | 0 |
| 新增变量 | 887 |
| 新增约束 | 1131 |

> 如 prunedByMaterialOrder 字段不存在（旧代码），标注 `N/A`。

## 诊断

[根据 Step 7 规则输出，3-5 行即可]
```

## 仅当以下情况才向用户提问

| 情况 | 问什么 |
|------|--------|
| logs/ 目录下没有 info-*.log 文件 | 日志文件路径 |
| 日志中没有任何 `智能排产开始` 行 | 确认日志是否包含排产数据 |
| 同一日志有多个线程的排产运行且用户未指定 | 分析哪一次（最近一次 / 全部） |

**禁止**反复追问日志路径、线程名、字段含义——这些必须从日志自动提取。

## 日志关键字速查表

| 含义 | rg 正则 |
|------|---------|
| 排产开始 | `智能排产开始` |
| 排产结束 | `智能排产结束` |
| 策略信息 | `智能排产策略信息` |
| 求解配置 | `CP-SAT 求解nacos配置` |
| 上下文摘要 | `CP-SAT 上下文摘要` |
| 建模阶段 | `CP-SAT 建模阶段完成` |
| 建模完成 | `CP-SAT 模型构建完成` |
| 目标模型 | `CP-SAT objective_prefix_model` |
| 求解开始 | `分阶段种子求解开始` |
| 求解跳过 | `分阶段种子求解跳过` |
| hint复用 | `分阶段种子求解复用上一可行阶段解` |
| hint清空 | `分阶段种子求解主动清空提示` |
| 换产弧提示 | `分阶段种子求解写入换产弧提示` |
| hint策略 | `阶段求解提示` |
| 运行画像 | `CP-SAT 阶段运行画像` |
| 可行性完成 | `CP-SAT 分阶段可行性检查完成` |
| 换产规模 | `换产模型规模` |
| 未知重试 | `CP-SAT 阶段返回 UNKNOWN` |
| 重试上限 | `阶段重试次数已达上限` |
| 无可用解 | `分阶段种子求解未获得可用解` |
| 求解超时 | `CP-SAT 求解超时` |

## 示例 rg 命令

```bash
# 定位含排产记录的最新日志
for f in $(ls -t logs/info-*.log); do
  if rg -q '智能排产开始' "$f"; then echo "$f"; break; fi
done

# 最后一次排产运行的线程名
rg '智能排产开始' logs/info-2026-10-21-0.log | tail -1

# 该线程的建模阶段
rg 'CP-SAT 建模阶段完成' logs/info-2026-10-21-0.log | rg 'exec-2'

# 该线程的求解画像
rg 'CP-SAT 阶段运行画像' logs/info-2026-10-21-0.log | rg 'exec-2'

# 该线程的换产模型规模（取最后一次）
rg '换产模型规模' logs/info-2026-10-21-0.log | rg 'exec-2' | tail -1

# 失败原因
rg '分阶段种子求解未获得可用解|CP-SAT 求解超时' logs/info-2026-10-21-0.log | rg 'exec-2'
```

## 注意事项

1. **只分析最后一次排产运行**，除非用户明确要求分析全部
2. **只提取关键字段**，不要把完整 JSON 或完整日志行贴到输出中
3. **表格右对齐数字**，方便比较量级
4. **诊断要具体**：指出卡在哪个阶段、状态是 INFEASIBLE 还是 UNKNOWN、
   约束增量多大、换产剪枝效果如何，而不是泛泛说"约束冲突"
5. **不要编造数据**：如果日志中某个字段不存在（如旧代码没有 prunedByMaterialOrder），
   标注 N/A 而不是 0
6. **不要修改任何文件**：本 skill 只读取日志，只输出分析报告
