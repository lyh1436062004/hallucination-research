---
title: "{{title}}"
aliases:
  - "{{title}}"
authors: "{% if creators.length > 1 %}{{ creators[0].lastName | default(creators[0].name) }} 等{% elif creators.length == 1 %}{{ creators[0].lastName | default(creators[0].name) }}{% endif %}"
year: {{date | format("YYYY")}}
itemType: {{itemType}}
journal: "{{ publisher or archive or repository or journalAbbreviation or shortTitle or publicationTitle }}"
category: "{% for c in collections %}{{c.name}}{% if not loop.last %}, {% endif %}{% endfor %}"
citekey: {{citekey}}
tags:
  - literature-note
{% if tags.length > 0 %}  - {% for t in tags %}{{t.tag}}{% if not loop.last %}, {% endif %}{% endfor %}{% endif %}
---

# {{title}}

## 📖 基础信息
- **作者:** {{authors}}
- **年份:** {{date | format("YYYY")}}
- **期刊/会议:** {{publicationTitle}}
- **DOI:** {% if doi %}[{{doi}}](https://doi.org/{{doi}}){% endif %}
- **Zotero 链接:** [打开本地文献]({{localLibrary}})

## 📝 摘要
> {{abstractNote}}

---
## 📌 核心笔记与批注

{% macro calloutHeader(type, color) -%}
{% if type == "highlight" -%}
<mark style="background-color: {{color}}">{{type}}</mark>
{%- endif -%}
{%- endmacro %}

{% persist "annotations" %}
{% set annotations = annotations | filterby("date", "dateadded") %}
{% if annotations.length > 0 %}

### 🟨 核心论点 (黄色标注)
{% for annotation in annotations %}{% if annotation.color == "#ffd400" %}
- 📌 {{annotation.annotatedText}} {% if annotation.comment %}
  - 💡 **我的思考:** {{annotation.comment}} {% endif %} [📄 Page {{annotation.page}}]({{annotation.zoteroLocation}})
{% endif %}{% endfor %}

### 🟩 未来可能有用的内容 (绿色标注)
{% for annotation in annotations %}{% if annotation.color == "#5fb236" %}
- 💡 {{annotation.annotatedText}} {% if annotation.comment %}
  - 💡 **我的思考:** {{annotation.comment}} {% endif %} [📄 Page {{annotation.page}}]({{annotation.zoteroLocation}})
{% endif %}{% endfor %}

### 🟥 疑问 / 读不懂的地方 (红色标注)
{% for annotation in annotations %}{% if annotation.color == "#ff6666" %}
- ❓ {{annotation.annotatedText}} {% if annotation.comment %}
  - 💡 **我的思考:** {{annotation.comment}} {% endif %} [📄 Page {{annotation.page}}]({{annotation.zoteroLocation}})
{% endif %}{% endfor %}

### 🖼️ 截图与图表 (框选工具)
{% for annotation in annotations %}{% if annotation.type == "image" %}
![[{{annotation.imageRelativePath}}]]
{% if annotation.comment %} *图注: {{annotation.comment}}* {% endif %} [📄 Page {{annotation.page}}]({{annotation.zoteroLocation}})
{% endif %}{% endfor %}

{% endif %}
{% endpersist %}