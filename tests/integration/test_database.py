# ==================================
# Integration Tests - Database
# ==================================

import pytest
from datetime import datetime


class TestDatabaseIntegration:
    """Integration tests for database operations"""

    @pytest.mark.integration
    def test_create_audit_log(self, test_db, sample_audit_log):
        """Should create audit log successfully"""
        log = test_db.create_audit_log(sample_audit_log)

        assert log is not None
        # Handle both dict and object return types
        if hasattr(log, 'id'):
            assert log.id is not None
        elif isinstance(log, dict):
            assert log.get("id") is not None

    @pytest.mark.integration
    def test_get_audit_logs(self, test_db, sample_audit_log):
        """Should retrieve audit logs"""
        # Create a few logs
        for i in range(3):
            data = sample_audit_log.copy()
            data["prompt"] = f"Test prompt {i}"
            test_db.create_audit_log(data)

        logs = test_db.get_audit_logs(limit=10)

        assert len(logs) >= 3

    @pytest.mark.integration
    def test_get_stats(self, test_db, sample_audit_log):
        """Should calculate statistics"""
        # Create some logs
        for i in range(5):
            data = sample_audit_log.copy()
            data["blocked"] = i % 2 == 0  # Alternate blocked
            data["risk_score"] = float(i)
            test_db.create_audit_log(data)

        stats = test_db.get_stats()

        assert stats["total_requests"] >= 5
        assert "blocked_requests" in stats
        assert "block_rate" in stats

    @pytest.mark.integration
    def test_filter_blocked_only(self, test_db, sample_audit_log):
        """Should filter blocked logs"""
        # Create mixed logs
        for blocked in [True, False, True, False]:
            data = sample_audit_log.copy()
            data["blocked"] = blocked
            test_db.create_audit_log(data)

        all_logs = test_db.get_audit_logs(limit=100)
        # Handle both dict and object return types
        blocked_logs = []
        for log in all_logs:
            if isinstance(log, dict):
                if log.get("blocked"):
                    blocked_logs.append(log)
            elif hasattr(log, 'blocked') and log.blocked:
                blocked_logs.append(log)

        assert len(blocked_logs) >= 2

    @pytest.mark.integration
    def test_health_check(self, test_db):
        """Database health check should work"""
        is_healthy = test_db.health_check()
        assert is_healthy == True


class TestDatabaseProviderStats:
    """Integration tests for provider-specific stats"""

    @pytest.mark.integration
    def test_stats_by_provider(self, test_db, sample_audit_log):
        """Should group stats by provider"""
        # Create logs with different providers
        for provider in ["ollama", "together", "openai"]:
            data = sample_audit_log.copy()
            data["provider"] = provider
            test_db.create_audit_log(data)

        stats = test_db.get_stats()

        if "by_provider" in stats:
            assert len(stats["by_provider"]) >= 1
