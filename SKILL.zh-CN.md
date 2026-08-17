# TDD Workflow（中文审阅版）

> 本文件仅供人工审阅，不参与 skill 的发现、触发或执行。实际执行文件是英文版 `SKILL.md`。

## 适用场景

用于以精简 `docs/tdd` 文档和可验证的测试先行流程管理多步骤软件修改。当实现或修改功能、修复 bug、进行保持行为不变的重构，或者恢复一个需要 plan、逐 step 提纲、进度追踪、RED-GREEN-REFACTOR 门槛和最新验证的开发任务时使用。

## 核心契约

保持流程精简、可恢复，并以证据为依据。

- 所有生成的计划和进度文档都放在 `docs/tdd/<work-id>/` 下。
- 将 `progress.md` 作为仅有的动态状态来源；不要在 plan 或 step 文件中维护状态 checkbox。
- 在建立一个聚焦测试并亲眼确认它因预期原因失败之前，不得修改生产行为。
- 只编写让该测试通过所需的最小生产代码。
- 只有在测试保持绿色时才能重构。
- 没有最新验证证据时，不得声称完成。
- 遵守仓库关于编辑、执行、测试和版本控制的全部指令。
- 保留用户已有修改。如果违反本流程，只能撤销本次违规尝试中由自己产生的修改。

## 创建或恢复工作项

1. 阅读仓库指令并检查现有测试环境。
2. 为本次修改选择一个稳定、简短、小写连字符形式的 `<work-id>`。
3. 如果已有 `docs/tdd/<work-id>/progress.md` 与当前任务匹配，则先读取 progress、plan 和当前 step，再继续工作。
4. 否则根据以下模板创建结构：

```text
docs/tdd/<work-id>/
├── plan.md
├── steps/
│   ├── 001-<step-slug>.md
│   └── ...
└── progress.md
```

使用 `assets/templates/plan.md`、`assets/templates/progress.md`，并根据 mode 选择 step 模板：

- 可观察行为变化使用 `assets/templates/step-behavior.md`。
- 保持行为不变的结构修改使用 `assets/templates/step-refactor.md`。
- 不存在有意义可执行测试时使用 `assets/templates/step-exempt.md`。

替换全部 `{{PLACEHOLDER}}`；保留 `tdd-skill` 标记以及 progress 中的标准字段名，以便校验器读取。正文可使用用户或项目使用的语言。

5. 在修改行为之前运行仓库适用的 baseline 测试，将命令、结果摘要和退出状态记录到 `progress.md`。如果 baseline 原本就是红色，必须将既有失败与本次预期 RED 区分开。
6. 同一时间只保留一个 current step。按“可独立验证的结果”拆 step，不按耗时或技术分层拆分。

文档只写提纲：

- `plan.md`：目标、非目标、验收条件、全局约束、依赖以及有序且可点击的 step 引用。
- `steps/*.md`：一个可独立验证的结果，并使用对应 mode 模板的提纲。只有 `behavior` 需要 RED/GREEN 细节；`refactor` 记录 characterization coverage；`exempt` 记录豁免原因。
- `progress.md`：当前状态、精简证据、下一步、阻塞、决策和简短的已完成 step 历史。不要粘贴完整命令日志。

## 选择 step 模式

在 step 控制块中选择一种模式：

- `behavior`：用于功能、bug 修复和任何可观察行为变化。修改生产行为前必须观察到新的 RED。
- `refactor`：只用于保持行为不变的重构。先建立或补充 characterization tests，确认绿色 baseline，再小步修改并始终保持测试绿色；不要制造虚假的 RED。
- `exempt`：只在不存在有意义的可执行测试时使用，例如某些文档、生成产物或配置修改。记录明确的豁免原因，并运行最强的相关校验。豁免是否合理不明确时，先询问用户。

`behavior` 使用 `pending -> in_progress -> red_verified -> green_verified -> done`；`refactor` 和 `exempt` 使用 `pending -> in_progress -> done`。任何 mode 在无法安全继续时都可进入 `blocked`。

## 执行 behavior step

一次只推进一个状态，并在观察到证据后更新 `progress.md`。

### 1. RED

1. 将 step 标记为 `in_progress`。
2. 新增或修改一个聚焦测试，用它描述下一个所需行为。
3. 明确哪项生产代码变化会让测试通过。
4. 修改生产行为之前运行聚焦测试。
5. 确认测试确实失败，而不是仅仅报错，并且失败原因是目标行为缺失或错误。
6. 记录命令、精简失败原因和退出状态，然后标记为 `red_verified`。

如果测试立即通过，应加强或修正测试。如果失败来自语法、导入、fixture 或环境配置，应修复测试设置并重新运行，直到观察到预期 RED。

### 2. GREEN

1. 只做让已确认失败测试通过所需的生产代码修改。
2. 不添加推测性功能或无关清理。
3. 运行聚焦测试并确认通过。
4. 当修改可能影响相邻行为时，运行相关测试。
5. 记录命令、结果摘要和退出状态，然后标记为 `green_verified`。

有效测试仍然失败时，应修改生产代码。只有需求或测试本身错误时才能修改测试，并在 progress 中记录决定。

### 3. REFACTOR

1. 在不增加行为的前提下消除重复、改善命名或简化结构。
2. 每次有意义的清理后重新运行聚焦测试和相关测试。
3. 任何测试失败时立即回到 GREEN。

### 4. VERIFY

1. 按仓库指令运行允许范围内最强的相关测试套件。
2. 阅读完整结果和退出状态。
3. 同时检查范围符合性和测试质量：
   - 确认全部验收条件均已实现，且没有增加未请求行为。
   - 确认测试验证的是可观察行为，并会在生产行为退化时失败。
4. 将命令、结果摘要和退出状态写入 `progress.md`，但不要粘贴完整日志。
5. 只有证据最新且完整时，才能将 step 标记为 `done`。
6. 进入下一 step 之前，先追加一条精简 history 记录。

## 执行 refactor 和 exempt step

对于 `refactor`，使用对应模板，在修改生产代码前确认 characterization baseline，根据提纲只做保持行为不变的修改，并在每次有意义修改后执行列出的验证。为 baseline 和最终 VERIFY 记录命令、结果摘要和退出状态；不要为了填写表格而添加虚假的 RED 或 GREEN 证据。

对于 `exempt`，使用对应模板，在修改前记录为什么不存在有意义的可执行测试，严格限制范围，并执行可用的最强校验。记录校验命令或人工方法及其结果；执行命令时还要记录退出状态。记录豁免原因和 VERIFY 证据后才能标记完成。

## 完成整个工作项

最后一个 step 完成后：

1. 将该 step 的证据摘要追加到 History。
2. 执行最强的最终验证并记录最新 VERIFY 证据：可执行行为使用相关或完整测试套件；exempt 修改使用有记录的人工方法。
3. 将 Work status 设为 `done`。
4. 将 Current step 设为 `none`，将 Step status 设为 `done`。
5. 将 Next 设为 `None`。已接受的限制记录在 Decisions；如果仍有真正的 blocker，不得将 Work status 设为 `done`。
6. 再次运行文档校验器，之后才能声称完成。

## 处理偏离和阻塞

- 发现新需求时，在实现前更新 plan 或 step 提纲，并在 progress 中记录决定。
- 无法安全继续时，将 work 或 step 标记为 `blocked` 并写明具体原因；不要猜测缺失需求，也不要强行绕过反复失败的验证。
- 如果在确认 RED 前已经修改了生产行为，仅撤销本次违规尝试对生产代码所做的修改，然后从测试重新开始；不得删除或回滚用户原有工作。
- 不信任旧测试输出、前一会话结果或其他 agent 的成功报告。推进状态或宣称完成前，必须亲自重新运行证明命令。

## 校验文档

创建文档后及完成前，使用本 skill 的 `scripts/validate_tdd_docs.py` 校验项目根目录，并通过仓库要求的执行机制调用它：

```text
python <skill-directory>/scripts/validate_tdd_docs.py <project-root>
```

继续工作前先修复结构或证据错误。校验器会检查文档位置、稳定标记、work/step 标识符、单一状态来源，以及各 step 模式所需的证据。
