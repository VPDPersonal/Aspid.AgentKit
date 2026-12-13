---
name: asp-xmldoc
description: Write or review C# XML documentation (///) for public APIs and Unity Inspector [Tooltip] attributes.
user-invocable: false
---

# C# XML documentation

During review, report misplaced or missing documentation without editing files.
When editing documentation, limit changes to the requested members.
Use English and explain behavior callers cannot infer from the signature.
Follow additional project rules. See [examples](references/examples.md) for worked declarations.

## Scope

- Document externally accessible `public`, `protected` and `protected internal` APIs.
  Check containing types too. Ignore friend assembly access through `InternalsVisibleTo`.
- Omit XML docs for `internal`, `private` and `private protected` members and inaccessible nested APIs.
  Only remove existing docs on such members when their documentation is in scope.
- For explicit interface implementations, use `<inheritdoc/>`. Document a partial type in one part only.

## Structure

Order tags as `<summary>`, `<remarks>`, `<typeparam>`, `<param>`, `<returns>`, `<exception>`, `<example>`.
Describe properties in the summary and omit `<value>`.
Use one sentence ending with a period, with exceptions for hooks and property defaults.
Put multiline summary tags on their own lines.

- Root classes and same-family abstractions such as descendants of `SerializableTypeBase` use
  “Represents …” or a noun phrase without an article. Interfaces use “Defines …”,
  enums “Specifies …” and delegates “Represents the method that …”.
- Start other derived types with `<see cref="Parent"/>` followed by “that …”, “for …” or a participle.
  Describe only the specialization. For fixed generic arguments, use
  “Concrete `<see cref="Parent{T, TBoxed}"/>` that fixes `<c>TBoxed</c>` to `<see cref="Enum"/>`.”
  Link a wrapped member directly, e.g. `<see cref="Transform.parent"/>`.
- For attributes, describe the effect with a third-person verb even on derived types.
  For extension and utility classes, use “Provides extension methods for …” or “Provides utility methods for …”.
- Constructors use “Creates …” and describe what the overload configures.
  Methods use a third-person verb such as “Returns”, “Creates” or “Sets”.
- Properties use “Gets …”, “Gets or sets …” or “Gets a value indicating whether …”.
  A second sentence can explain a non-obvious default or the meaning of `null`.
- Events use “Occurs when …”. Raising methods use “Raises the `<see cref="X"/>` event.”
- Hooks use “Called [when]. Override to [purpose].” Framework callbacks use “Called when [event] to [effect].”
  Describe distinct override behavior directly.

## Parameters and inheritance

- Document each parameter, including new ones in overrides. Explain optional nulls and flag effects,
  e.g. “When `<see langword="true"/>`, [effect].” Describe the expected type in each `<typeparam>`.
- Use `<paramref name="x"/>` and `<typeparamref name="T"/>` for parameters in prose.
  Use `<c>` for a base type parameter outside the member or declaring type's scope.
- Describe success and fallback values, including both boolean outcomes.
  For fluent returns use “The element, for chaining.”
  Document the result of `Task<T>` and `ValueTask<T>` directly. Omit `<returns>` for plain `Task`.
- Use `<inheritdoc/>` when the contract is unchanged, including delegating sealed overrides and
  forwarding constructors. Write full docs for changed behavior or a different constructor surface.
  Use `<inheritdoc cref="..."/>` for an equivalent member elsewhere. Omit `path`.
  Combining inherited docs with partial parameter coverage can cause CS1573.

## Additional tags

- Reserve remarks for non-obvious constraints such as thread affinity, build conditions, Editor differences,
  defaults or required base calls. Avoid repeating other tags or including history.
  Use `<para>` for separate topics in remarks. Keep it out of summaries.
- In `<exception cref="T">` state the condition directly. For conditional behavior, give the throwing case,
  the alternative and its build symbol, then any additional debug logging.
- Use `<example>` only for attributes and serializable field types declared by consumers.
  Give one short `<code>` field declaration with attributes per variant, without commentary.
- Use bullet or table lists for three or more items. Reserve `<seealso>` for related types absent from the text.

## References

- Use `<see langword="null"/>` for language keywords and `<see cref="int"/>` for type aliases.
  Use `<c>` for literals, paths, build symbols, UI labels, attribute syntax, flags and inaccessible types.
  Escape XML characters in labels.
- Link enum members using `<see cref="Enum.Member"/>`. Supply a label when the name is unclear.
  Include parameter types for overloads.
- Link open generic types using declared parameter names. Give concrete arguments outside the reference,
  e.g. `<see cref="BaseField{TValueType}"/>` of `<see cref="int"/>`.
  A concrete argument in braces can be parsed as a parameter name or cause CS1584 and CS1658.

## Unity Inspector

Add an English `[Tooltip]` to each serialized field in scope, including `[SerializeField]`,
`[SerializeReference]` and serializable public fields. Externally accessible fields also need a summary.
Use one or two short phrases, preferably a noun phrase for stored values.
Omit implementation details, default values and enum inventories.
Explain clamping, ignored inputs and fallback conditions. Repeat each constraint in the corresponding constructor parameter.
