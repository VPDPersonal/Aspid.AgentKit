# Компактный README библиотеки

Добавляй строки карточек в ту же таблицу. Задай ширину столбцов один раз.
Оставляй пустые строки вокруг Markdown внутри HTML, чтобы GitHub правильно его отобразил.

````markdown
<table>
<tr><th colspan="2" align="left"><h3>{{FEATURE_TITLE}}</h3></th></tr>
<tr>
<td width="60%" valign="top">

```csharp
{{CODE_EXAMPLE}}
```

</td>
<td width="40%" valign="top">

{{USER_TASK_AND_RESULT}}

[Full example →]({{SAMPLE_PATH}})

</td>
</tr>
</table>
````
