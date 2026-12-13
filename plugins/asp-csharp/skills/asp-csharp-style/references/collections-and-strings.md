# Collections and strings

## Creation

- Field initialized with its own type: `new(...)` (C# 9+). `T[]` / `List<T>` fields with known items: `[1, 2, 3]` (C# 12+).
- Locals: `var levels = new[] { 1, 2, 3 };`, `var levels = new List<int> { 1, 2, 3 };`.
- Known number of `Add` calls in a loop: pass the capacity to the list constructor.

## Parameters and results

- Public parameter types: one pass → `IEnumerable<T>`; iteration plus `Count` → `IReadOnlyCollection<T>`;
  index access → `IReadOnlyList<T>`; output via `Add` → `ICollection<T>`.
- A search returning a collection returns an empty one on no match: `return [];` (C# 12+), else `Array.Empty<T>()`.
  Concatenate two arrays: `return [..teamA, ..teamB];` (C# 12+).

## Queries

- Emptiness: list `Count > 0`, array `Length > 0`, `IEnumerable<T>` `Any()`.
- `List<T>` with a predicate: `Any(predicate)`, `FirstOrDefault(predicate)`. Unity per-frame code: `Exists`, `Find` or a loop, no LINQ.
- Possibly missing key: `TryGetValue(key, out var item)`. Add keeping the existing value: `TryAdd(key, item)` if available.
- Iterate a dictionary as `foreach (var (id, player) in players)` if `KeyValuePair.Deconstruct` exists, else `pair.Key` / `pair.Value`.
  Values only: `players.Values`.

## Strings

- Empty string: `string.Empty`; `""` in constant expressions.
- Compare identifiers with `==`; case-insensitive: `string.Equals(id, expected, StringComparison.OrdinalIgnoreCase)`.
- Short text with variables: interpolation with the format inside, `$"Time: {seconds:F2}"`.
- Joined collection: `string.Join`. Many or unknown appends in a loop: `StringBuilder`. A few known short appends: `+=`.
