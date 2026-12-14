"""Window layout and the single queue of simulator operations."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import partial
import logging


@dataclass(frozen=True)
class Viewport:
    scale: float
    left: float
    top: float

    @classmethod
    def fit(cls, width, height, fill=False):
        width, height = max(1, width), max(1, height)
        scale = min(width / 1280, height / 720)
        if fill:
            return cls(scale, 0, 0)
        return cls(scale, (width - 1280 * scale) / 2, (height - 720 * scale) / 2)

    def pointer(self, x, y):
        return (x - self.left) / self.scale, (y - self.top) / self.scale


class WindowTasks:
    """Start work after painting the pending state. Deliver results on the UI thread."""

    def __init__(self):
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="vaultify")
        self.label = ""
        self.future = self.work = self.complete = None

    def start(self, label, callback, operation, *args, **kwargs):
        if self.label:
            return
        self.label = label
        self.work = partial(operation, *args, **kwargs)
        self.complete = callback

    def dispatch(self):
        if self.work:
            self.future = self.pool.submit(self.work)
            self.work = None

    def poll(self, on_error):
        if self.future is None or not self.future.done():
            return
        future, callback, label = self.future, self.complete, self.label
        self.future = self.complete = None
        self.label = ""
        try:
            result = future.result()
        except Exception:
            logging.exception("Background operation failed")
            on_error(label)
        else:
            callback(result)

    def close(self):
        self.dispatch()
        self.pool.shutdown(wait=True)
