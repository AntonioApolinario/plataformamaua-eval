from __future__ import annotations

from typing import Optional

from langfuse import Langfuse


class LangfuseReporter:
    def __init__(
        self,
        public_key: Optional[str],
        secret_key: Optional[str],
        host: Optional[str],
    ):
        self.enabled = bool(public_key and secret_key and host)
        self.client = (
            Langfuse(public_key=public_key, secret_key=secret_key, host=host)
            if self.enabled
            else None
        )

    def create_trace(
        self,
        *,
        name: str,
        session_id: str,
        input_data: dict,
        metadata: dict,
    ) -> Optional[str]:
        if not self.enabled or not self.client:
            return None
        trace = self.client.trace(
            name=name,
            session_id=session_id,
            input=input_data,
            metadata=metadata,
        )
        return getattr(trace, "id", None)

    def score(
        self,
        *,
        trace_id: Optional[str],
        name: str,
        value: float,
        comment: str = "",
        metadata: Optional[dict] = None,
    ) -> None:
        if not self.enabled or not self.client or not trace_id:
            return
        self.client.score(
            trace_id=trace_id,
            name=name,
            value=float(value),
            comment=comment,
            metadata=metadata or {},
        )

    def flush(self) -> None:
        if self.enabled and self.client:
            self.client.flush()
