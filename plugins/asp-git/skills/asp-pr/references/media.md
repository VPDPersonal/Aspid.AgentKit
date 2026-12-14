# Pull request media

Show Before / After at matching states and scale, or Result for a new feature.
Use PNG for static UI and a short recording for motion. For Unity Editor visuals use
`asp-unity-capture` directly when available. Keep evidence within the intended audience.
Use supported host attachments first.

For GitHub CLI, check local support with `gh pr create --help` or `gh pr edit --help` before using
`--attach`. If uploads are unavailable, report the limitation; don't use an
external host without permission.

- Keep media next to the body file and use matching relative paths:
  `![Before](./before.png)` and `--attach ./before.png`. HTML image tags are not
  rewritten. Videos can be appended as players, without alt text.
- A partial upload can return a failure after the PR was created or changed.
  Read the actual body and attach only missing files to the existing PR. Do not rerun creation.
- Disclose composed frames or other limitations. Do not present a composed cursor as recorded input.
