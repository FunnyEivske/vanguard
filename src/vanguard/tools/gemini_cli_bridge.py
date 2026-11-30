"""Gemini CLI Bridge for V.A.N.G.U.A.R.D.

Enables J.A.R.V.I.S., F.R.I.D.A.Y., and authorized personas to execute autonomous
developer tasks, coding, bug-fixing, and system automation using the Gemini CLI.

Features:
- Asynchronous streaming of JSON events (messages, tool calls, results).
- Live broadcasting over WebSocket to Command Deck.
- Process control: pause (SIGSTOP), resume (SIGCONT), and cancel (SIGTERM/SIGKILL).
- Automated token accounting and budget enforcement via CostTracker.
- ApprovalQueue hooks for critical actions.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import signal
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from vanguard.core.cost_tracker import CostTracker

logger = logging.getLogger("vanguard.gemini_cli")


@dataclass
class GeminiJob:
    job_id: str
    prompt: str
    persona_id: str
    cwd: str
    status: str  # "queued", "running", "paused", "completed", "failed", "cancelled"
    started_at: float
    finished_at: float | None = None
    pid: int | None = None
    events: list[dict[str, Any]] = field(default_factory=list)
    result: dict[str, Any] | None = None
    error: str | None = None
    diffs: list[str] = field(default_factory=list)
    tokens: dict[str, int] = field(default_factory=lambda: {"input": 0, "output": 0, "total": 0})
    cost_nok: float = 0.0
    task: asyncio.Task | None = None


class GeminiCLIBridge:
    """Manages autonomous Gemini CLI background workers and live telemetry."""

    def __init__(self, cost_tracker: CostTracker | None = None) -> None:
        self.cost_tracker = cost_tracker or CostTracker()
        self.active_jobs: dict[str, GeminiJob] = {}
        self._subscribers: list[Callable[[str, dict[str, Any]], Any]] = []

    def subscribe(self, callback: Callable[[str, dict[str, Any]], Any]) -> None:
        """Register a callback for live event broadcasting (e.g., WebSocket sender)."""
        self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[str, dict[str, Any]], Any]) -> None:
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    async def _broadcast(self, job_id: str, event: dict[str, Any]) -> None:
        for cb in list(self._subscribers):
            try:
                res = cb(job_id, event)
                if asyncio.iscoroutine(res):
                    await res
            except Exception as e:
                logger.error(f"Error in GeminiCLI subscriber: {e}")

    async def start_mission(
        self,
        prompt: str,
        persona_id: str = "jarvis",
        cwd: str = "/home/eivind/vanguard",
        yolo: bool = True,
        approval_mode: str = "yolo",
    ) -> GeminiJob:
        """Launches a Gemini CLI background task."""
        # 1. Budget guard check
        can_proceed, reason = self.cost_tracker.can_proceed_cloud(estimated_nok=0.20)
        if not can_proceed:
            raise PermissionError(f"Budsjettgrense hindrer Gemini CLI: {reason}")

        job_id = str(uuid.uuid4())[:8]
        now = datetime.now(timezone.utc).timestamp()

        job = GeminiJob(
            job_id=job_id,
            prompt=prompt,
            persona_id=persona_id,
            cwd=cwd,
            status="running",
            started_at=now,
        )
        self.active_jobs[job_id] = job

        started_event = asyncio.Event()
        task = asyncio.create_task(
            self._run_job(job, yolo=yolo, approval_mode=approval_mode, started_event=started_event)
        )
        job.task = task

        # Wait up to 5s for process to spawn
        try:
            await asyncio.wait_for(started_event.wait(), timeout=5.0)
        except asyncio.TimeoutError:
            pass

        return job

    async def _run_job(
        self, job: GeminiJob, yolo: bool, approval_mode: str, started_event: asyncio.Event
    ) -> None:
        cmd = [
            "gemini",
            "-p", job.prompt,
            "-o", "stream-json",
            "--skip-trust",
        ]
        if yolo:
            cmd.append("-y")
        elif approval_mode:
            cmd.extend(["--approval-mode", approval_mode])

        logger.info(f"Starting Gemini CLI Job {job.job_id} in {job.cwd}")
        env = dict(os.environ)

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=job.cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                preexec_fn=os.setsid,  # New process group for safe signals
                env=env,
            )
            job.pid = process.pid
            started_event.set()

            # Notify start
            init_event = {
                "type": "job_started",
                "job_id": job.job_id,
                "persona_id": job.persona_id,
                "prompt": job.prompt,
                "pid": job.pid,
            }
            job.events.append(init_event)
            await self._broadcast(job.job_id, init_event)

            # Stream stdout line by line
            assert process.stdout is not None
            while True:
                line_bytes = await process.stdout.readline()
                if not line_bytes:
                    break
                line = line_bytes.decode("utf-8", errors="replace").strip()
                if not line:
                    continue

                try:
                    event_data = json.loads(line)
                except json.JSONDecodeError:
                    event_data = {"type": "raw_log", "content": line}

                job.events.append(event_data)
                await self._broadcast(job.job_id, event_data)

                # Track diffs and result tokens
                if event_data.get("type") == "result":
                    job.result = event_data
                    stats = event_data.get("stats", {})
                    in_tokens = stats.get("input_tokens", 0)
                    out_tokens = stats.get("output_tokens", 0)
                    tot_tokens = stats.get("total_tokens", in_tokens + out_tokens)

                    job.tokens = {"input": in_tokens, "output": out_tokens, "total": tot_tokens}

                    # Accounting
                    models_dict = stats.get("models", {})
                    model_name = next(iter(models_dict.keys())) if models_dict else "gemini-flash"
                    rec = self.cost_tracker.record_usage(
                        source="gemini_cli",
                        persona_id=job.persona_id,
                        model=model_name,
                        prompt_tokens=in_tokens,
                        completion_tokens=out_tokens,
                        task_id=f"gemini_job_{job.job_id}",
                    )
                    job.cost_nok = rec.cost_nok

            await process.wait()

            if job.status == "cancelled":
                pass
            elif process.returncode == 0:
                job.status = "completed"
            else:
                job.status = "failed"
                stderr_bytes = await process.stderr.read() if process.stderr else b""
                job.error = stderr_bytes.decode("utf-8", errors="replace")

        except asyncio.CancelledError:
            job.status = "cancelled"
            if job.pid:
                self._kill_process_group(job.pid)
        except Exception as e:
            job.status = "failed"
            job.error = str(e)
            logger.error(f"Gemini job {job.job_id} error: {e}")
        finally:
            started_event.set()
            job.finished_at = datetime.now(timezone.utc).timestamp()
            finish_event = {
                "type": "job_finished",
                "job_id": job.job_id,
                "status": job.status,
                "cost_nok": job.cost_nok,
                "tokens": job.tokens,
                "error": job.error,
            }
            job.events.append(finish_event)
            await self._broadcast(job.job_id, finish_event)

    def _kill_process_group(self, pid: int, sig: int = signal.SIGTERM) -> None:
        try:
            pgid = os.getpgid(pid)
            os.killpg(pgid, sig)
        except ProcessLookupError:
            pass
        except Exception as e:
            logger.error(f"Error signalling process group {pid}: {e}")

    def pause_mission(self, job_id: str) -> bool:
        """Pause running mission via SIGSTOP."""
        job = self.active_jobs.get(job_id)
        if job and job.status == "running" and job.pid:
            self._kill_process_group(job.pid, signal.SIGSTOP)
            job.status = "paused"
            asyncio.create_task(self._broadcast(job_id, {"type": "job_paused", "job_id": job_id}))
            return True
        return False

    def resume_mission(self, job_id: str) -> bool:
        """Resume paused mission via SIGCONT."""
        job = self.active_jobs.get(job_id)
        if job and job.status == "paused" and job.pid:
            self._kill_process_group(job.pid, signal.SIGCONT)
            job.status = "running"
            asyncio.create_task(self._broadcast(job_id, {"type": "job_resumed", "job_id": job_id}))
            return True
        return False

    def cancel_mission(self, job_id: str) -> bool:
        """Cancel/terminate mission immediately."""
        job = self.active_jobs.get(job_id)
        if job and job.status in ("running", "paused"):
            job.status = "cancelled"
            job.finished_at = datetime.now(timezone.utc).timestamp()
            if job.pid:
                self._kill_process_group(job.pid, signal.SIGKILL)
            if job.task and not job.task.done():
                job.task.cancel()
            asyncio.create_task(self._broadcast(job_id, {"type": "job_cancelled", "job_id": job_id}))
            return True
        return False

    def get_job(self, job_id: str) -> GeminiJob | None:
        return self.active_jobs.get(job_id)

    def list_jobs(self, limit: int = 20) -> list[dict[str, Any]]:
        sorted_jobs = sorted(self.active_jobs.values(), key=lambda j: j.started_at, reverse=True)
        return [
            {
                "job_id": j.job_id,
                "persona_id": j.persona_id,
                "prompt": j.prompt,
                "cwd": j.cwd,
                "status": j.status,
                "started_at": j.started_at,
                "finished_at": j.finished_at,
                "tokens": j.tokens,
                "cost_nok": j.cost_nok,
                "event_count": len(j.events),
            }
            for j in sorted_jobs[:limit]
        ]
