---
name: asp-csharp-style
description: "Aspid C# and Unity code style: formatting, naming, member order, API shape, collections, strings and Unity rules. Use when writing, editing or reviewing any `.cs` file, or when installing or merging the Aspid `.editorconfig`."
---

# Aspid C# style

The target project wins: its C# version, available APIs, active `.editorconfig` and neighbouring code override this skill.

## Core rules

- Explicit access modifiers. File-scoped namespaces, `using` outside them. No `this.` qualification.
- Private fields `_camelCase`; constants `PascalCase`, private ones too.
- `var` wherever the type is inferred; target-typed `new()` when the type is evident.
- Sort `using` by length, then alphabetically, within each scope and `#if` group.
  Rider and `dotnet format` sort alphabetically, so restore the order after Optimize Imports or Code Cleanup.
- Braces on their own lines, including empty bodies and accessors with bodies.
- Keep auto-properties and interface properties with bodyless accessors on one line, e.g. `public int Score { get; private set; }`.

## References

Read only the files the change touches. In a Unity project always add `unity.md`: it overrides the others.

| File | Read for |
|---|---|
| [layout.md](references/layout.md) | wrapping, attributes, `=>`, `if` and loops, patterns, `null` checks, `using` statements |
| [types-and-api.md](references/types-and-api.md) | new types and files, member order, `enum`, overloads, events, `TryGet`, async, exceptions |
| [collections-and-strings.md](references/collections-and-strings.md) | collection types, initialization, emptiness checks, dictionaries, strings |
| [unity.md](references/unity.md) | any Unity code |
| [.editorconfig](references/.editorconfig) | installing the profile only |

## Verify

In SDK-style projects, group changed C# files by project and pass them together to each check:

```bash
dotnet format whitespace Project.csproj --include First.cs Second.cs --verify-no-changes
dotnet format style Project.csproj --include First.cs Second.cs --severity info --verify-no-changes
```

`dotnet format` ignores `resharper_*` keys. If Rider MCP is available, run `lint_files` on changed files
and fix every finding the change caused, `WEAK WARNING` included.
Unity-generated `.csproj` files may be missing or stale: then check the rules by hand.

## Install the profile

Copy `references/.editorconfig` to the project root as `.editorconfig`.
If one exists, merge the rules into its `[*.cs]` section (or add that section after general ones such as `[*]`),
keep its other rules, never add a second `root = true`, and check nested `.editorconfig` files that may override it.
In Unity, for embedded third-party packages under `Packages/`, add a nested `.editorconfig` with their old settings
or scope the section, for example `[Assets/**.cs]`.

## Review

Report each issue as `file:line`, rule, fix. Separate issues the change introduced from pre-existing ones;
do not demand fixes outside the change.
