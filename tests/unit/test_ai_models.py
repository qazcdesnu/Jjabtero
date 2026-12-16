"""Gemini 무료 등급 모델 목록의 가격표 읽기와 매일 갱신을 검증한다.

@doc: knowledge/semantic/design/AiChat.md#7-테스트
"""

from datetime import datetime, timedelta
from pathlib import Path

import httpx2
import pytest

from common.ai import PRICING
from jjabtero.ai_models import SEOUL, FreeModelCatalog, FreeModelsError, ModelPrice, parse_free_models, parse_free_prices

LIVE_TABS = """
## Gemini 3.8 Flash {% id="gemini-3.8-flash" %}
*[`gemini-3.8-flash`](/docs/models/gemini-3.8-flash)*
{% hr /%}
{% tabs %}
  {% tab title="Batch" %}
  {% table %}
  * Feature
  * Free Tier
  * Paid Tier
  ---
  * Input price
  * Not available
  * $0.1
  {% /table %}
  {% /tab %}
  {% tab title="Standard" %}
  {% table %}
  * Feature
  * Free Tier
  * Paid Tier
  ---
  * Input price
  * Free of charge
  * $0.2
  {% /table %}
  {% /tab %}
{% /tabs %}

## Gemini 3.1 Pro Preview {% id="gemini-3.1-pro-preview" %}
*[`gemini-3.1-pro-preview`](/m) [`gemini-3.1-pro-preview-customtools`](/m)*
{% hr /%}
{% table %}
* Feature
* Free Tier
* Paid Tier
---
* Input price
* Not available
* $2
{% /table %}

## Pricing for tools
Some text without models.
"""


# 2026-12-15부터의 가격표 모양. 표는 이스케이프된 HTML이고, 탭 이름이 표 앞 줄에 있다(이슈 H5).
HTML_TABS = """
## Gemini 4 Argon {#gemini-4-argon}

*[`gemini-4-argon`](/docs/models/gemini-4-argon)*

&gt; Requests to `gemini-4-argon` route to [Gemini 4 Carbon (`gemini-4-carbon`)](/docs/models/gemini-4-carbon).

Batch

&lt;table&gt;
&lt;tbody&gt;
&lt;tr&gt;&lt;th&gt;Feature&lt;/th&gt;&lt;th&gt;Free Tier&lt;/th&gt;&lt;th&gt;Paid Tier&lt;/th&gt;&lt;/tr&gt;
&lt;tr&gt;&lt;th&gt;Input price&lt;/th&gt;&lt;th&gt;Not available&lt;/th&gt;&lt;th&gt;$0.1&lt;/th&gt;&lt;/tr&gt;
&lt;/tbody&gt;
&lt;/table&gt;

Standard

&lt;table&gt;
&lt;tbody&gt;
&lt;tr&gt;&lt;th&gt;Feature&lt;/th&gt;&lt;th&gt;Free Tier&lt;/th&gt;&lt;th&gt;Paid Tier&lt;/th&gt;&lt;/tr&gt;
&lt;tr&gt;
&lt;th&gt;

Input price

&lt;/th&gt;
&lt;th&gt;

Free of charge

&lt;/th&gt;
&lt;th&gt;

$1.00 through December 31, 2026. \\
$2.00 starting January 1, 2027

&lt;/th&gt;
&lt;/tr&gt;
&lt;tr&gt;&lt;td&gt;Output price ([details](/docs/x))&lt;/td&gt;&lt;td&gt;Free of charge&lt;/td&gt;&lt;td&gt;$5.00&lt;/td&gt;&lt;/tr&gt;
&lt;/tbody&gt;
&lt;/table&gt;

## Gemini 3.1 Pro Preview {#gemini-3.1-pro-preview}

*[`gemini-3.1-pro-preview`](/docs/models/gemini-3.1-pro-preview)*

&lt;table&gt;
&lt;tr&gt;&lt;th&gt;Feature&lt;/th&gt;&lt;th&gt;Free Tier&lt;/th&gt;&lt;th&gt;Paid Tier&lt;/th&gt;&lt;/tr&gt;
&lt;tr&gt;&lt;th&gt;Input price&lt;/th&gt;&lt;th&gt;Not available&lt;/th&gt;&lt;th&gt;$2.00&lt;/th&gt;&lt;/tr&gt;
&lt;/table&gt;
"""


def test_parse_reads_standard_tab_input_price() -> None:
    """표준 탭의 입력 가격 무료 등급만 본다. 다른 탭의 값과 모델 없는 절은 무시한다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    assert parse_free_models(PRICING) == {"gemini-2.5-flash"}
    assert parse_free_models(LIVE_TABS) == {"gemini-3.8-flash"}
    assert parse_free_models("<html>바뀐 페이지</html>") == set()
    assert parse_free_prices(PRICING) == {
        "gemini-2.5-flash": ModelPrice(input="$0.30 (text / image / video); $1.00 (audio)", output="$2.50")
    }


class Pages:
    """가격표 응답을 차례로 주는 가짜 웹. 응답이 정수면 그 상태 코드로 실패한다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """

    def __init__(self, *pages: str | int) -> None:
        self.pages = list(pages)
        self.calls = 0

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        page = self.pages[min(self.calls, len(self.pages) - 1)]
        self.calls += 1
        if isinstance(page, int):
            return httpx2.Response(page)
        return httpx2.Response(200, text=page)


class Clock:
    """바꿀 수 있는 한국 시각.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """

    def __init__(self) -> None:
        self.now = datetime(2026, 11, 19, 23, 30, tzinfo=SEOUL)

    def __call__(self) -> datetime:
        return self.now


def _catalog(tmp_path: Path, web: Pages, clock: Clock) -> FreeModelCatalog:
    return FreeModelCatalog(httpx2.Client(transport=httpx2.MockTransport(web)), tmp_path / "free.json", clock)


def test_current_refreshes_once_per_day_and_caches(tmp_path: Path) -> None:
    """같은 날에는 다시 읽지 않고, 날짜가 바뀌면 다시 읽는다. 읽은 목록은 파일에 남아 다시 띄워도 쓴다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    web, clock = Pages(PRICING, LIVE_TABS), Clock()
    catalog = _catalog(tmp_path, web, clock)
    assert catalog.current().names == {"gemini-2.5-flash"}
    clock.now += timedelta(minutes=20)
    assert catalog.current().names == {"gemini-2.5-flash"}
    assert web.calls == 1
    clock.now += timedelta(minutes=20)  # 다음 날 0시 10분
    assert catalog.current().names == {"gemini-3.8-flash"}
    assert web.calls == 2
    reopened = _catalog(tmp_path, Pages(500), clock)
    assert reopened.current().names == {"gemini-3.8-flash"}
    assert reopened.current().prices["gemini-3.8-flash"].input == "$0.2"


def test_old_cache_without_prices_is_read_again(tmp_path: Path) -> None:
    """가격이 없는 예전 캐시 파일은 버리고 가격표를 다시 읽는다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    clock = Clock()
    (tmp_path / "free.json").write_text('{"checked_at": "%s", "models": ["gemini-2.5-pro"]}' % clock.now.isoformat())
    web = Pages(PRICING)
    assert _catalog(tmp_path, web, clock).current().names == {"gemini-2.5-flash"}
    assert web.calls == 1


def test_failed_refresh_keeps_last_list_as_stale(tmp_path: Path) -> None:
    """가격표를 못 읽거나 무료 모델이 하나도 없으면 지난 목록을 `stale`로 쓰고, 지난 목록도 없으면 오류다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    clock = Clock()
    with pytest.raises(FreeModelsError):
        _catalog(tmp_path, Pages(503), clock).current()
    catalog = _catalog(tmp_path, Pages(PRICING, "<html/>"), clock)
    catalog.current()
    clock.now += timedelta(days=1)
    stale = catalog.current()
    assert stale.names == {"gemini-2.5-flash"}
    assert stale.stale is True


def test_seconds_until_seoul_midnight(tmp_path: Path) -> None:
    """다음 한국 자정까지 남은 초를 센다.

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    clock = Clock()
    catalog = _catalog(tmp_path, Pages(PRICING), clock)
    assert catalog.seconds_until_midnight() == 30 * 60
    clock.now = datetime(2026, 11, 20, 0, 0, tzinfo=SEOUL)
    assert catalog.seconds_until_midnight() == 24 * 3600


def test_parse_reads_html_tables() -> None:
    """HTML 표 모양에서도 표준 표의 무료 등급과 가격을 읽고, 안내 글의 다른 모델 ID는 섞지 않는다(이슈 H5).

    @doc: knowledge/semantic/design/AiChat.md#7-테스트
    """
    assert parse_free_prices(HTML_TABS) == {
        "gemini-4-argon": ModelPrice(
            input="$1.00 through December 31, 2026; $2.00 starting January 1, 2027", output="$5.00"
        )
    }
