# C# documentation examples

## Derived type, constructor and property default

```csharp
/// <summary>
/// <see cref="BaseField{TValueType}"/> of <see cref="Type"/> for selecting a type.
/// </summary>
public partial class TypeField : BaseField<Type>
{
    /// <summary>
    /// Gets or sets the predicate applied to each candidate after the <see cref="Types"/> and
    /// <see cref="Allow"/> checks. <see langword="null"/> keeps every matching type.
    /// </summary>
    public Func<Type, bool> Predicate { get; set; }

    /// <summary>
    /// Creates a field bound to <paramref name="property"/>, labeled with its display name.
    /// </summary>
    /// <param name="property">A string property holding the assembly-qualified type name.</param>
    public TypeField(SerializedProperty property)
```

## Fluent extension method

```csharp
/// <summary>
/// Sets the label of the field via <see cref="BaseField{TValueType}.label"/>.
/// </summary>
/// <typeparam name="T">The field type.</typeparam>
/// <param name="element">The element to modify.</param>
/// <param name="value">The label text to set.</param>
/// <returns>The element, for chaining.</returns>
public static T SetLabel<T>(this T element, string value)
```

## Lifecycle hook

```csharp
/// <summary>
/// Called after binding is established and the first value is applied. Override to subscribe to the component.
/// </summary>
protected virtual void OnBound() { }
```

## Conditional exception

```csharp
/// <exception cref="BindSafelyNullReferenceException">
/// Any binder in the array is <see langword="null"/>.
/// In Unity (<c>UNITY_2020_3_OR_NEWER</c>), skips the <see langword="null"/> binder instead of throwing.
/// When <c>DEBUG</c> is also defined, additionally logs an error.
/// </exception>
```

## Attribute with a field example

```csharp
/// <summary>
/// Draws the field with the type-selector window.
/// </summary>
/// <example>
/// <code>
/// [TypeSelector(typeof(MonoBehaviour))]
/// [SerializeField] private string _behaviorType;
/// </code>
/// </example>
public sealed class TypeSelectorAttribute : PropertyAttribute
```

## Matching field and constructor constraints

```csharp
[Tooltip("The volume applied to the AudioSource, clamped to 0..1.")]
[SerializeField] private float _volume;

/// <param name="volume">The volume to apply, clamped to 0..1.</param>
```
