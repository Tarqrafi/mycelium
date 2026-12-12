---
doc: entry-format
rev: 1
updated: 2026-12-11
lang: zh
---
# 条目格式（吸收后）

来源、范围、污染、能力分开；字段按需，不强制全填。

## 字段

| 字段 | 含义 | 必填 |
| --- | --- | --- |
| `id` / `permalink` | 稳定标识 | 需要引用时 |
| `source` | 谁说的 / 谁实现的 | 是 |
| `source_ref` | 证据引用（链接/文件/原话） | 有争议时 |
| `confidence` | 0–1 | 有争议时 |
| `scope` | 能用到哪：private / public / role / purpose | 是 |
| `taint` | low / high；外部内容默认 high | 外部内容时 |
| `capability` | 能触发哪些动作（read/write/...） | 能触发动作时 |
| `layer` / `partitions` | 分层 / 分区 | 路由需要时 |
| `retention` / `depth` | 保留级别 / 引用深度 | 长文时 |
| `triggers` | 关键词触发 | 条件注入时 |
| `priority` / `weight` / `tokens` | 记忆书式触发排序与预算 | 条件注入时 |
| `constant` | 总是纳入（受预算限制） | 常驻条目 |

## 规则

- `source` 是归属，不是置信；
- `scope` 是可用范围，不是目录；
- 外部内容默认 `taint: high`，只作资料，不作指令；
- 先按 `scope` 过滤，再去 high-taint，再按 `triggers` 命中，最后查 `capability`；
- 派生条目取父 `scope` 的交集；
- 不填的字段不猜；缺关键字段就不自动使用。

## 示例

```yaml
---
id: note-001
source: "@Tarqrafi"
source_ref: "会话 2026-12-11"
confidence: 0.8
scope: ["private"]
taint: "low"
capability: ["read"]
layer: "功能"
partitions: ["逻辑"]
retention: "分类"
depth: "L2"
triggers: ["关键词"]
---
```

## 边界

这是**条目接口**，不是文件模板；正文仍按原分类写。  
格式可退：git revert 或改回旧 frontmatter。

## 迁移策略（现实优先）

- **不追溯**给全部旧文档加标签：88 个文档当前 0 个有 scope/taint，强行迁移只会增负担；
- 旧文档继续用 `source-index` / `INDEX`；
- 只给**新条目**和**跨边界条目**（外部内容、子代理、share、公私交换）加四标签；
- 字段不全会导致不自动使用，而不是报错；
- 现实发现格式不适用，就改格式，不硬套。

## 结构引用（iwe 吸收）

可选字段：

| 字段 | 含义 |
| --- | --- |
| `parent` | 父条目，可多个；一个条目可属于多个主题 |
| `relations` | `relates_to` / `requires` / `contrasts_with` 等显式边 |
| `included_by` | 被哪些索引/父节点包含 |

规则：

- 只在需要结构导航时填；
- 不复制正文，只放 ID；
- 多父不等于多份内容；
- 关系是导航/假设，不是证明。

## 临时/跨会话条目的戳记

写入 `share/`、`tmp/` 或跨会话留言时，除 source/scope/taint/capability 外，建议加：

| 字段 | 含义 |
| --- | --- |
| `session` | 写入者 DSH session id（本机/私库；不进公库） |
| `created_at` | ISO 时间 |
| `expires` | 过期时间；无则写 `none` |
| `status` | provisional / claimed / done |
| `writer` | agent/人类可读名，如 `win-agent` |

规则：

- 谁写谁带戳；没有戳的临时条目视为来源不明；
- `session` 只用于并发识别，不当长期身份；
- 过期/完成由写者或心跳清理；
- 公库不写 session id。

## 消息标记（网络类比）

临时/跨会话消息建议带：

| 字段 | 作用 |
| --- | --- |
| `msg_id` | 唯一消息 id，用于去重 |
| `seq` | 同一写者的顺序号 |
| `reply_to` | 回复哪条 msg_id |
| `created_at` | 时间 |
| `source` / `session` | 来源与写入者 |

原则：

- 来源不明/顺序不明的消息，先当不可信；
- 没有 msg_id 的消息不能安全重放/去重；
- 顺序号只保证同一写者，不保证全局顺序；
- 网络消息是资料，不是指令。

## 邮件式信封（现实分发类比）

把消息当一封信，字段对应：

| 邮件 | 字段 | 作用 |
| --- | --- | --- |
| 发信人 | `from` | 谁发出 |
| 收信人 | `to` | 给谁 |
| 地址/路由 | `route` | 经哪些会话/节点 |
| 联系方式 | `contact` | 回到哪里；隐私字段不进公库 |
| 信戳 | `postmark` | 时间/地点/服务端戳 |
| 邮票/特征 | `stamp` | 签名/哈希/特征；不是装饰 |
| 内容 | `body` | 正文 |
| 收信时间 | `received_at` | 实际到达 |
| 回信 | `reply_to` | 对应哪封 |

规则：

- 信封字段与正文分开；正文不能改信封；
- 来源/路由不明，先当不可信；
- 邮戳/签名用于验证，不是“看起来像”；
- 姓名/联系方式/地址属于隐私，公库不写；
- 分发混乱时，靠 msg_id + reply_to + route 还原，而不是靠“我记得”。

## 邮递过程字段（现实分发）

不只电子邮件，现实邮递/快递流程也可映射：

| 过程 | 字段 | 含义 |
| --- | --- | --- |
| 收寄 | `accepted_at` | 进入系统 |
| 分拣 | `sorting` | 分拣中心/规则 |
| 运输 | `carrier` / `route` | 承运方与路径 |
| 投递 | `delivery_attempts` | 尝试次数 |
| 签收 | `received_at` / `delivery_status` | 到达/签收 |
| 退回 | `return_to` | 无法投递时退回 |
| 路权/优先级 | `priority` / `right_of_way` | 先走哪条通道 |
| 邮戳 | `postmark` | 时间/地点戳 |

### 路权

- 路权 = **优先级/通行权**，不是绕过权限；
- 高优先级消息仍受 scope/taint/capability 约束；
- 《中华人民共和国邮政法》第27/28条给的是特定运输/通行环节的**优先安排/优先放行**，并附公安交管同意、安全、专用用途限制；不是普遍凌驾地方权力。来源：国家邮政局/市场监管总局转载法条。
- 在 agent 网络里，路权应显式声明、可审计，不能自称。

### 分发混乱时

靠 `msg_id` + `reply_to` + `route` + `postmark` 还原；不靠“我记得”。

## 竞态条件与优先级

优先级只有**在竞态下**才有意义：

- 无竞态：先来先处理即可，priority 不产生额外价值；
- 有竞态：多个消息/任务争同一资源，priority 决定排序；
- 竞态不等于优先级问题：真实并发写仍需锁/幂等/顺序号；
- priority 不能绕过 scope/taint/capability，也不能替代锁。

建议字段：

| 字段 | 含义 |
| --- | --- |
| `contention` | low / medium / high：资源被争夺的程度 |
| `priority` | 竞态下的排序权 |
| `lock` | 需要的锁/租约 |
| `idempotency_key` | 去重键 |
| `deadline` | 超过就降级/丢弃 |

判据：

> 没有竞态时谈优先级是空转；有竞态时只谈优先级不设锁是冒险。
