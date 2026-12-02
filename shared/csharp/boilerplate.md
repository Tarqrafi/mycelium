---
doc: boilerplate
rev: 1
updated: 2026-11-26
applies_to: ["**/*.cs"]
lang: zh
---
# C# 模板（样板代码）

定位：产出是「架构/模式的可读最小实例」，不是业务系统。**可编译不是目标。**

## 1 规则（T）

| ID | 规则 | 判据（可否决的客观条件） |
| --- | --- | --- |
| T-01 | 只保留体现该模式核心特征的最小结构 | 删掉任一类型模式即不成立 → 该类型留下；否则删掉 |
| T-02 | 不补外围设施：无 csproj、DI 注册、配置、数据库 | 出现 `Startup`、`builder.Services`、`appsettings` → 违反 |
| T-03 | 命名与组织 MUST 直接暴露关键角色与协作关系 | 只看类型列表即可说出谁依赖谁 |
| T-04 | 核心类与核心函数 MUST 有真实逻辑且可被调用；NEVER 空壳或纯注释占位 | 方法体真的执行（哪怕是日志/计算） |
| T-05 | 外部系统、IO、网络、日志可占位：省略、改日志打印、或安全抛出 | 占位处 MUST 显式标注 `// 占位` |

样板代码 ≠ 测试代码：样板是可读的最小结构示例（可编译不是目标，`T-01`），测试代码是可运行的可行性验证代码（`N-11` 例外），转正前须按正式规则重写。

## 2 规范样例（canonical；写代码时以此为准，规则见 `rules.md`）

### A 内嵌形态（定义端）

```csharp
namespace OrderService;

[SerializableAttribute]
public sealed class Order
{
    private const int MAX_RETRY_COUNT = 3;

    private readonly Repository _repository;
    private int _attemptCount;

    public Order(Repository repository) => _repository = repository;

    public int AttemptCount => _attemptCount;

    public void Submit()
    {
        bool Persist()
        {
            _repository.Save(this);
            return true;
        }

        for (_attemptCount = 0; _attemptCount < MAX_RETRY_COUNT; _attemptCount++)
        {
            if (Persist())
            {
                return;
            }
        }
    }

    /// <summary>仅服务于 Order：内嵌，用嵌套限定，不占用命名空间里的名字。</summary>
    public interface Repository
    {
        void Save(Order order);
    }
}

public sealed class User
{
    private readonly Repository _repository;

    public User(Repository repository) => _repository = repository;

    public void Register() => _repository.Save(this);

    public interface Repository
    {
        void Save(User user);
    }
}
```

### B 外部引用冲突（引用端，只改本文件）

```csharp
using OrderRepository = OrderService.Order.Repository;
using UserRepository = OrderService.User.Repository;

namespace OrderService.Storage;

public sealed class InMemoryOrderRepository : OrderRepository
{
    public void Save(Order order)
    {
        // 持久化占位
    }
}

public sealed class InMemoryUserRepository : UserRepository
{
    public void Save(User user)
    {
        // 持久化占位
    }
}
```

### C 命名空间内通用（无法内嵌时的加词形态）

```csharp
namespace OrderService;

public interface OrderRepository
{
    void Save(Order order);
}

public interface UserRepository
{
    void Save(User user);
}
```

## 3 常见退化（发现即返工）

| 退化现象 | 违反 |
| --- | --- |
| 为「能跑」补 csproj / NuGet / DI | `R-02`、`T-02` |
| 只服务一个类型的 `Repository` 被平铺到命名空间 | `X-01` |
| 核心方法体只留 `// TODO` 或注释 | `T-04` |
| 两个接口都叫 `Repository` | `X-00` |
| 出现 `IUserRepository`、`_count` 当属性名 | `N-02`、`N-08` |
