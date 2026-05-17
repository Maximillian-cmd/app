from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from threading import Lock
from time import perf_counter

from config import settings

HTTP_BUCKETS = (
    0.005,
    0.01,
    0.025,
    0.05,
    0.1,
    0.25,
    0.5,
    1.0,
    2.5,
    5.0,
    10.0,
)
EXTERNAL_BUCKETS = (0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)


def _format_label_value(value: object) -> str:
    return str(value).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def _labels(**labels: object) -> str:
    rendered = ",".join(
        f'{name}="{_format_label_value(value)}"' for name, value in labels.items()
    )
    return f"{{{rendered}}}"


@dataclass
class MetricsRegistry:
    _lock: Lock = field(default_factory=Lock)
    _http_in_flight: int = 0
    _http_total: defaultdict[tuple[str, str, str], int] = field(
        default_factory=lambda: defaultdict(int)
    )
    _http_duration_sum: defaultdict[tuple[str, str], float] = field(
        default_factory=lambda: defaultdict(float)
    )
    _http_duration_count: defaultdict[tuple[str, str], int] = field(
        default_factory=lambda: defaultdict(int)
    )
    _http_duration_buckets: defaultdict[tuple[str, str, float], int] = field(
        default_factory=lambda: defaultdict(int)
    )
    _cache_events_total: defaultdict[tuple[str, str, str], int] = field(
        default_factory=lambda: defaultdict(int)
    )
    _cbr_total: defaultdict[str, int] = field(default_factory=lambda: defaultdict(int))
    _cbr_duration_sum: float = 0.0
    _cbr_duration_count: int = 0
    _cbr_duration_buckets: defaultdict[float, int] = field(
        default_factory=lambda: defaultdict(int)
    )

    def start_timer(self) -> float:
        return perf_counter()

    def start_http_request(self) -> None:
        with self._lock:
            self._http_in_flight += 1

    def observe_http_request(
        self,
        *,
        method: str,
        path: str,
        status_code: int,
        duration_seconds: float,
    ) -> None:
        status = str(status_code)
        method = method.upper()

        with self._lock:
            self._http_in_flight = max(0, self._http_in_flight - 1)
            self._http_total[(method, path, status)] += 1
            self._http_duration_sum[(method, path)] += duration_seconds
            self._http_duration_count[(method, path)] += 1

            for bucket in HTTP_BUCKETS:
                if duration_seconds <= bucket:
                    self._http_duration_buckets[(method, path, bucket)] += 1
            self._http_duration_buckets[(method, path, float("inf"))] += 1

    def observe_cache_event(self, *, mode: str, operation: str, result: str) -> None:
        with self._lock:
            self._cache_events_total[(mode, operation, result)] += 1

    def observe_cbr_request(self, *, result: str, duration_seconds: float) -> None:
        with self._lock:
            self._cbr_total[result] += 1
            self._cbr_duration_sum += duration_seconds
            self._cbr_duration_count += 1

            for bucket in EXTERNAL_BUCKETS:
                if duration_seconds <= bucket:
                    self._cbr_duration_buckets[bucket] += 1
            self._cbr_duration_buckets[float("inf")] += 1

    def render(self) -> str:
        with self._lock:
            lines: list[str] = [
                "# HELP currency_app_info Метаданные приложения.",
                "# TYPE currency_app_info gauge",
                (
                    "currency_app_info"
                    f"{_labels(
                        service=settings.SERVICE_NAME,
                        version=settings.VERSION,
                    )} 1"
                ),
                "# HELP currency_http_requests_in_flight Текущие выполняющиеся HTTP-запросы.",
                "# TYPE currency_http_requests_in_flight gauge",
                f"currency_http_requests_in_flight {self._http_in_flight}",
                "# HELP currency_http_requests_total Всего HTTP-запросов.",
                "# TYPE currency_http_requests_total counter",
            ]

            for (method, path, status), value in sorted(self._http_total.items()):
                lines.append(
                    "currency_http_requests_total"
                    f"{_labels(method=method, path=path, status=status)} {value}"
                )

            lines.extend(
                [
                    "# HELP currency_http_request_duration_seconds "
                    "Длительность HTTP-запроса.",
                    "# TYPE currency_http_request_duration_seconds histogram",
                ]
            )
            for method, path in sorted(self._http_duration_count):
                for bucket in (*HTTP_BUCKETS, float("inf")):
                    value = self._http_duration_buckets[(method, path, bucket)]
                    le = "+Inf" if bucket == float("inf") else str(bucket)
                    lines.append(
                        "currency_http_request_duration_seconds_bucket"
                        f"{_labels(method=method, path=path, le=le)} {value}"
                    )
                lines.append(
                    "currency_http_request_duration_seconds_sum"
                    f"{_labels(method=method, path=path)} "
                    f"{self._http_duration_sum[(method, path)]:.9f}"
                )
                lines.append(
                    "currency_http_request_duration_seconds_count"
                    f"{_labels(method=method, path=path)} "
                    f"{self._http_duration_count[(method, path)]}"
                )

            lines.extend(
                [
                    "# HELP currency_cache_events_total События кэша Redis.",
                    "# TYPE currency_cache_events_total counter",
                ]
            )
            for (mode, operation, result), value in sorted(
                self._cache_events_total.items()
            ):
                lines.append(
                    "currency_cache_events_total"
                    f"{_labels(mode=mode, operation=operation, result=result)} {value}"
                )

            lines.extend(
                [
                    "# HELP currency_cbr_requests_total Запросы к вышестоящему CBR.",
                    "# TYPE currency_cbr_requests_total counter",
                ]
            )
            for result, value in sorted(self._cbr_total.items()):
                lines.append(
                    f"currency_cbr_requests_total{_labels(result=result)} {value}"
                )

            lines.extend(
                [
                    "# HELP currency_cbr_request_duration_seconds "
                    "Длительность запроса к CBR.",
                    "# TYPE currency_cbr_request_duration_seconds histogram",
                ]
            )
            for bucket in (*EXTERNAL_BUCKETS, float("inf")):
                value = self._cbr_duration_buckets[bucket]
                le = "+Inf" if bucket == float("inf") else str(bucket)
                lines.append(
                    "currency_cbr_request_duration_seconds_bucket"
                    f"{_labels(le=le)} {value}"
                )
            lines.append(
                f"currency_cbr_request_duration_seconds_sum {self._cbr_duration_sum:.9f}"
            )
            lines.append(
                f"currency_cbr_request_duration_seconds_count {self._cbr_duration_count}"
            )

            return "\n".join(lines) + "\n"


metrics_registry = MetricsRegistry()