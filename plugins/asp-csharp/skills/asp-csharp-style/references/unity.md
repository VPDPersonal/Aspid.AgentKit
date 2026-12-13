# Unity

These rules override the other references.

## Lifecycle and object checks

- In the main runtime assembly make classes and methods, lifecycle methods included, `public` where C# allows.
- Order lifecycle methods by phase: `Awake`, `OnEnable`, `Start`, `FixedUpdate`, `Update`, `LateUpdate`, `OnDisable`, `OnDestroy`.
- Subscribe to C# events in `OnEnable`, unsubscribe in `OnDisable`.
- `UnityEngine.Object` liveness: `target != null` / `target == null`, keeping the Unity static type so the overloaded operator runs.
  Never `if (target)`, `is null`, `ReferenceEquals`, `?.` or `??` for this check.

## Inspector and components

- Inspector values and component references: private `[SerializeField]` fields; public read via a property, `public float Speed => _speed;`.
- Renaming a serialized field already used in scenes or prefabs: add `[FormerlySerializedAs("_oldName")]`.
- Same-`GameObject` component: fill in `Reset` via `GetComponent<T>()`; required one: `[RequireComponent(typeof(Rigidbody))]`.
  Another object's component: assign in the Inspector.
- `[DisallowMultipleComponent]` only when a second instance would break behaviour.
- `int` / `float` with both bounds known: `[Range]`; lower bound only: `[Min]`. `[Header]` when many fields need grouping.
- Designer-assigned reaction: serialized `UnityEvent` field in the component.
- Optional component: `TryGetComponent<T>(out var component)`. Registered tag: `CompareTag`.
- Log with context: `Debug.LogWarning(message, this)`, caught exception `Debug.LogException(ex, this)`.

## Repeated calls and coroutines

- Temporary list for own per-frame work: `private readonly` field, `Clear()` before filling by hand.
  Pass a reused list to `GetComponents` without `Clear()`: Unity clears it.
- Animator parameters and shader properties used by name repeatedly: `private static readonly int` IDs from
  `Animator.StringToHash` / `Shader.PropertyToID`, passed to the getters and setters.
- Start: `StartCoroutine(FadeOut())`. To stop, keep the returned `Coroutine` in a field for `StopCoroutine`.
  Wait for a nested coroutine: `yield return FadeOut();`.
- Next frame: `yield return null;`. Wait for a condition: `WaitUntil` when checking between `Update` and `LateUpdate` fits.
  Constant delay in a loop: create one `WaitForSeconds` before the loop and reuse it.
