"""Unit and Integration Tests for V.A.N.G.U.A.R.D. v3 Architecture.

Tests:
- CostTracker token accounting, budget thresholds, and local model 0-cost guarantees.
- GeminiCLIBridge job lifecycle and event streaming.
- HomeAssistantBridge & RaspberryPiBridge diagnostics and fallback topology.
- TopologyEngine full snapshotting in Tier 3 SQLite.
"""

from __future__ import annotations

import asyncio
import pytest

from vanguard.core.cost_tracker import CostTracker
from vanguard.tools.gemini_cli_bridge import GeminiCLIBridge
from vanguard.tools.ha_bridge import HomeAssistantBridge
from vanguard.tools.pi_bridge import RaspberryPiBridge
from vanguard.core.topology import TopologyEngine


class TestCostTracker:
    def test_local_model_zero_cost(self):
        tracker = CostTracker(":memory:")
        rec = tracker.record_usage(
            source="persona_chat",
            persona_id="friday",
            model="ollama:dolphin-llama3:8b",
            prompt_tokens=4000,
            completion_tokens=500,
        )
        assert rec.cost_usd == 0.0
        assert rec.cost_nok == 0.0
        assert rec.total_tokens == 4500

    def test_cloud_model_cost_calculation(self):
        tracker = CostTracker(":memory:")
        rec = tracker.record_usage(
            source="gemini_cli",
            persona_id="jarvis",
            model="gemini-flash",
            prompt_tokens=1_000_000,
            completion_tokens=100_000,
        )
        assert rec.cost_usd > 0.10
        assert rec.cost_nok > 1.0

    def test_budget_thresholds_and_guards(self):
        tracker = CostTracker(":memory:")
        tracker.daily_budget_nok = 10.0

        # Normal usage
        tracker.record_usage("api", "jarvis", "gemini-flash", 1000, 100)
        daily = tracker.get_daily_summary()
        assert daily["budget_status"] == "healthy"
        can_run, msg = tracker.can_proceed_cloud()
        assert can_run is True

        # Heavy usage pushing over daily budget
        tracker.record_usage("api", "jarvis", "gemini-pro", 10_000_000, 1_000_000)
        daily_after = tracker.get_daily_summary()
        assert daily_after["budget_status"] == "exceeded"
        can_run_after, reason = tracker.can_proceed_cloud()
        assert can_run_after is False
        assert "Dagsbudsjett" in reason


class TestBridgesAndTopology:
    @pytest.mark.asyncio
    async def test_home_assistant_bridge_offline_truth(self):
        ha = HomeAssistantBridge("http://127.0.0.1:9999", "invalid_token")
        summary = await ha.get_summary()
        # Truth contract: Zero fake entities when unreachable or unauthenticated
        assert summary["counts"]["total_entities"] == 0
        assert summary["counts"]["lights_total"] == 0
        assert len(summary["lights"]) == 0
        assert summary["connection"]["online"] is False

    @pytest.mark.asyncio
    async def test_pi_bridge_offline_truth(self):
        pi = RaspberryPiBridge("127.0.0.1", 9999, "invalid", "invalid")
        telemetry = await pi.get_telemetry()
        # Truth contract: Zero fake temperatures or stats when SSH fails
        assert telemetry["online"] is False
        assert telemetry["temperature_c"] is None
        assert telemetry["memory"] is None
        assert telemetry["connection"]["online"] is False

    @pytest.mark.asyncio
    async def test_topology_engine_snapshot_and_real_gpu(self):
        engine = TopologyEngine(":memory:")
        topo = await engine.get_full_topology()
        assert len(topo["nodes"]) == 2
        eico = topo["nodes"][0]
        pi = topo["nodes"][1]
        assert eico["id"] == "node_eico"
        assert pi["id"] == "node_pi"

        # Genuine hardware checks:
        if eico["gpu"]:
            assert "GTX 1060" in eico["gpu"]["name"]
            assert "RTX 4070" not in eico["gpu"]["name"]

        # Verify DB snapshot
        cursor = engine.conn.execute("SELECT COUNT(*) FROM topology_snapshots")
        count = cursor.fetchone()[0]
        assert count == 1


class TestGeminiCLIBridge:
    @pytest.mark.asyncio
    async def test_gemini_job_lifecycle(self):
        tracker = CostTracker(":memory:")
        bridge = GeminiCLIBridge(tracker)

        events_received = []

        def on_event(job_id, evt):
            events_received.append((job_id, evt.get("type")))

        bridge.subscribe(on_event)

        job = await bridge.start_mission(
            prompt="Hils med ordet OK",
            cwd="/tmp",
            yolo=True,
        )

        assert job.status == "running"
        assert bridge.get_job(job.job_id) is not None

        # Test pause & resume controls
        if job.pid:
            paused = bridge.pause_mission(job.job_id)
            assert paused is True
            assert job.status == "paused"

            resumed = bridge.resume_mission(job.job_id)
            assert resumed is True
            assert job.status == "running"

        # Test cancellation
        cancelled = bridge.cancel_mission(job.job_id)
        assert cancelled is True
        assert job.status == "cancelled"
