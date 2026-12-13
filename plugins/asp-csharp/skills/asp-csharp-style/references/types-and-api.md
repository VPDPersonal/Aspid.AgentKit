# Types and API

## Types

- One hand-written class per file; extract independent logic into its own type.
  `partial` is for generated code; by hand only for large classes with extension methods (as in Aspid.MVVM) and Unity editor classes.
- In an `internal` class, assembly API is `public`, implementation `private`. Mark an `internal` class with no subclasses `sealed`.
- Simple class with a dependency, C# 12+: primary constructor, field initialized from the parameter.
  Property set only in the constructor: get-only auto-property.
- A value group passed between methods or processing stages as one input or result: named `readonly struct`, not a nested tuple.
  A short-lived local pair may stay a tuple.

## Member order

1. Fields: `const` → `static readonly` → other `static` → instance `readonly` → mutable instance.
   Inside a group: `public` → `internal` → `protected internal` → `protected` → `private protected` → `private`, then by meaning.
2. Field-like events, then auto-properties.
3. Constructors.
4. Events with `add` / `remove`, then computed and hand-implemented properties.
5. Methods. Unity lifecycle methods first, in phase order. Otherwise follow neighbouring code;
   in a new class public methods first, then implementation.
6. Nested private classes and enums.

- Private field assigned only at declaration or in the constructor: `readonly`. Unity serialized fields stay writable.
- Omit initializers that repeat the default value.
- Event pairs by operation moment (`Saving`, `Saved`); handlers `On` + event name (`OnSaved`). Event with a new value: `Action<T>`.

## Enums

- Top-level `enum` in its own same-named file, even with a single user.
- Plain `enum`: `None` first (zero), implicit numbering.
- `[Flags]`: explicit `None = 0` first, decimal powers of two (`1`, `2`, `4`, `8`), names for common combinations (`ReadWrite = Read | Write`).
  Check with `access.HasFlag(required)`; in Unity per-frame code `HasFlag` may box, so use `(access & required) == required`.

## Methods

- Short overload calls the full one with defaults. If that cannot keep both behaviours, extract a private method.
  Optional parameter whose default is its type's default: `= default` (`CancellationToken cancellationToken = default`).
- Short helper with one caller: local function, `static` when nothing is captured (C# 8+).
- Use a method group when it keeps the behaviour. Single lambda parameter with inferred type: drop the parentheses.
- Public lookup of one object by key where absence is expected: pair `TryGet...` (returns `bool`, object via `out`)
  and `Get...` (throws `KeyNotFoundException`). With nullable annotations: `[NotNullWhen(true)] out Player? player` if available.
- Methods returning `Task` / `Task<T>`: `Async` suffix, even without a sync twin. Cancellation parameter: `cancellationToken`.
  With both `IProgress<T>` and `CancellationToken` required, `progress` goes first.
- A private method continuing a cancellable operation takes the caller's token as a required parameter.
  Intentional no-cancel call: pass `CancellationToken.None`.

## Arguments and exceptions

- Validate public arguments with the target API's throw helpers: `ArgumentNullException.ThrowIfNull(name)`,
  `ArgumentOutOfRangeException.ThrowIfNegativeOrZero(count)`. Without one: `if` plus the matching exception with `nameof`.
- Conditions on exception data go in a `when` filter:
  `catch (HttpRequestException ex) when (ex.StatusCode == HttpStatusCode.NotFound)`.
  Name the variable `ex`; omit it when neither filter nor body uses it.
- Different exception types with the same handling: separate `catch` blocks calling a shared method.
