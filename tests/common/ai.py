"""test_ai 단위·통합 테스트가 함께 쓰는 도우미.

@doc: knowledge/semantic/design/AiChat.md#7-테스트
"""


PRICING = """
## Gemini 2.5 Pro {% id=&quot;gemini-2.5-pro&quot; %}
*[`gemini-2.5-pro`](/docs/models/gemini-2.5-pro)*
{% hr /%}
{% tabs %}
  {% tab title=&quot;Standard&quot; %}
  {% table %}
  * Feature
  * Free Tier
  * Paid Tier
  ---
  * Input price
  * Not available
  * $1.25
  {% /table %}
  {% /tab %}
{% /tabs %}

## Gemini 2.5 Flash {% id=&quot;gemini-2.5-flash&quot; %}
*[`gemini-2.5-flash`](/docs/models/gemini-2.5-flash)*
{% hr /%}
{% tabs %}
  {% tab title=&quot;Standard&quot; %}
  {% table %}
  * Feature
  * Free Tier
  * Paid Tier
  ---
  * Input price (text, image, video)
  * Free of charge
  * $0.30 (text / image / video)
  $1.00 (audio)
  ---
  * Output price (including thinking tokens)
  * Free of charge
  * $2.50
  {% /table %}
  {% /tab %}
{% /tabs %}
"""
