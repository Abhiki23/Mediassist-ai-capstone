"""Structured logging and latency tracing utilities."""
import logging
import time
from contextlib import contextmanager
from typing import Dict, Generator


def setup_logging(level: str = "INFO") -> logging.Logger:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    return logging.getLogger("mediassist")


@contextmanager
def track_latency(step_name: str, timings: Dict[str, float]) -> Generator[None, None, None]:
    """Context manager to record execution duration in milliseconds for observability."""
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        timings[step_name] = elapsed_ms
