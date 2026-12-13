# Layout

## Declarations and wrapping

- Separate adjacent properties with a blank line. Put property attributes, `[field: ...]` included, above the declaration.
- On a field's line allow only short plain attributes: `[SerializeField]`, `[SerializeReference]`, `[NonSerialized]`, `[Min(0)]`.
  Put long or descriptive ones, such as `[Tooltip("...")]`, above the field, with a blank line before them.
- Long signature: break after `(`, one parameter per line.
  Multiline call chain: each call on a new line starting with `.`. Long `if`: break before `&&` / `||`.
- Trailing comma in multiline `enum`, `switch` expressions and object, array and collection initializers.
- `=>` property on one line. Single-expression method: `=>` ends the signature, the expression goes on the next line.
  Ternary body: condition stays on the `=>` line, each branch on its own indented line.

```csharp
public int Score => _score;

public int GetTotal() =>
    Score + Bonus;

public int GetReward(bool eligible) => eligible
    ? GetTotal()
    : 0;
```

## Conditions and loops

- No braces around one simple single-line statement. Braces for several statements, a multiline statement or a nested condition.
- On the `if` or loop header line allow only `break;`, `continue;`, `return;` or `return` with a literal or `default`
  (`return null;`, `return false;`, `return default;`).
  A short single statement after `else` goes on the `else` line; if too long, use a block.
- If one branch of an `if` / `else if` / `else` chain needs braces, brace every branch of that chain. A separate `if` is independent.

```csharp
if (items.Count == 0) return;

if (isReady)
    Start();
else Wait();
```

## Patterns and null

- Ordinary references: `is null`, `is not null`, `?.`, `??`. For `UnityEngine.Object` see [unity.md](unity.md).
- Declare the variable in a type check: `if (item is not ISelectable selectable) return;` (C# 9+).
- C# 9+: `state is State.Idle or State.Paused`, `count is >= 1 and <= 10`.
  Property patterns: `player is { IsAlive: true, HasControl: true }`; nested in C# 10+: `player is { Weapon.IsReady: true }`.
- Resource until the method ends: `using var`. Release before the next operation: a `using (...)` block.
