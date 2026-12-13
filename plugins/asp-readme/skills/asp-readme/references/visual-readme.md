# README с иллюстрациями

## Установка через Unity UPM

````markdown
<table>
<tr>
<td width="56%" valign="top"><img src="{{INSTALL_PREVIEW_PATH}}" alt="{{INSTALL_PREVIEW_DESCRIPTION}}" width="100%"></td>
<td width="44%" valign="top">
<ol>
<li>Open <b>Window → Package Manager</b>.</li>
<li>Choose <b>+ → Install package from git URL…</b>.</li>
<li>Paste the URL and press <b>Install</b>.</li>
</ol>
</td>
</tr>
</table>

```text
{{INSTALL_URL}}
```

{{UPDATE_AND_VERSION_OPTIONS}}

Minimum Unity version: {{MIN_UNITY_VERSION}}.
````

## Карточки возможностей

Добавляй строки карточек в ту же таблицу. Задай ширину столбцов один раз.

```html
<table>
<tr><th colspan="2" align="left"><h3>{{FEATURE_TITLE}}</h3></th></tr>
<tr>
<td width="56%" valign="top"><img src="{{FEATURE_PREVIEW_PATH}}" alt="{{VISIBLE_ACTION_AND_RESULT}}" width="100%"></td>
<td width="44%" valign="top">
<p>{{USER_TASK_AND_RESULT}}</p>
<p><a href="{{FEATURE_DOCS_PATH}}">Read more →</a></p>
</td>
</tr>
</table>
```
