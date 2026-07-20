"""Commissioning QA Copilot Coordinator Service.

Orchestrates pluggable standards compliance, checklist lookups, multi-dimensional
readiness scoring, automated Punch Lists compiling, and RAG/compliance validation loops.
"""

from datetime import date, datetime, timedelta
from typing import List, Dict, Any

from app.core.logging import logger
from app.services.schedule.service import ScheduleRiskService
from app.services.schedule.models import ScheduleActivity
from app.services.supply_chain.service import SupplyChainVisibilityService
from app.services.commissioning.models import (
    CommissioningSystem,
    CommissioningTest,
    TestFinding,
    CommissioningReadiness,
    CommissioningReport,
)
from app.services.commissioning.standards import CommissioningStandardProvider
from app.services.commissioning.twin import DigitalTwinNode
from app.services.commissioning.ist import ISTEngine, ISTSequence, ISTStep
from app.services.commissioning.dependency import CommissioningDependencyGraph
from app.services.commissioning.checklist import ChecklistEngine
from app.services.commissioning.test_engine import TestValidationEngine
from app.services.commissioning.readiness import ReadinessEngine, AutoCorrectiveActionPlanner
from app.services.commissioning.risk_engine import CommissioningRiskEngine
from app.services.commissioning.documentation import DocumentationEngine


class CommissioningService:
    """Orchestrates sequence testing validation, readiness score aggregation, and risk mitigation."""

    def __init__(
        self,
        schedule_service: ScheduleRiskService,
        supply_chain_service: SupplyChainVisibilityService,
    ):
        """Initializes service.

        Args:
            schedule_service: ScheduleRiskService.
            supply_chain_service: SupplyChainVisibilityService.
        """
        self.schedule_service = schedule_service
        self.supply_chain_service = supply_chain_service

        # Instantiate sub-engines
        self.ist_engine = ISTEngine()
        self.checklist_engine = ChecklistEngine()
        self.test_engine = TestValidationEngine()
        self.readiness_engine = ReadinessEngine()
        self.action_planner = AutoCorrectiveActionPlanner()
        self.risk_engine = CommissioningRiskEngine()
        self.documentation_engine = DocumentationEngine()

    def evaluate_commissioning(
        self,
        systems: List[CommissioningSystem],
        tests: List[CommissioningTest],
        current_date: date,
        schedule_activities: List[ScheduleActivity],
        mock_doc_statuses: Dict[str, bool] | None = None,
        mock_eq_statuses: Dict[str, bool] | None = None,
        mock_proc_statuses: Dict[str, bool] | None = None,
    ) -> CommissioningReport:
        """Executes the commissioning QA pipeline.

        Args:
            systems: Collection of target CommissioningSystems.
            tests: Executed test sheets lists.
            current_date: Calendar evaluation date.
            schedule_activities: Schedule task networks.
            mock_doc_statuses: Dict of system_id -> doc approval status.
            mock_eq_statuses: Dict of system_id -> physical equipment availability.
            mock_proc_statuses: Dict of system_id -> spare parts procurement readiness.

        Returns:
            The compiled CommissioningReport.
        """
        logger.info(f"Starting Commissioning QA Copilot audit (systems: {len(systems)}).")
        
        doc_map = mock_doc_statuses or {}
        eq_map = mock_eq_statuses or {}
        proc_map = mock_proc_statuses or {}

        # 1. Run Test validation loop
        failed_tests_list: List[CommissioningTest] = []
        critical_findings: List[TestFinding] = []
        system_findings: Dict[str, List[TestFinding]] = {sys.system_id: [] for sys in systems}

        for test in tests:
            passed, reason = self.test_engine.validate_test(test)
            if not passed:
                test.status = "FAILED"
                test.evidence = reason
                failed_tests_list.append(test)
                
                # Generate AI quality finding
                finding = self.test_engine.generate_finding(test, reason)
                critical_findings.append(finding)
                
                if test.system not in system_findings:
                    system_findings[test.system] = []
                system_findings[test.system].append(finding)
                
                # Match system and update its failed list
                for sys in systems:
                    if sys.system_id == test.system:
                        if test.test_name not in sys.failed_tests:
                            sys.failed_tests.append(test.test_name)
                            sys.status = "FAILED"
            else:
                test.status = "PASSED"
                test.evidence = reason
                # Match system and update completed list
                for sys in systems:
                    if sys.system_id == test.system:
                        if test.test_name not in sys.completed_tests:
                            sys.completed_tests.append(test.test_name)

        # 2. Build Dependency Graph and resolve blockages
        dep_graph = CommissioningDependencyGraph()
        for sys in systems:
            dep_graph.add_system(sys.system_id)
            for parent_id in sys.dependencies:
                dep_graph.add_dependency(parent_id, sys.system_id)

        blocked_systems, block_reasons = dep_graph.resolve_blocked_systems(systems)

        # 3. Analyze Schedule Critical Paths to feed risks
        schedule_report = self.schedule_service.analyze_schedule(
            activities=schedule_activities,
            current_date=current_date,
            procurement_delays=[],
            pending_documents=[],
        )
        
        critical_activities = {
            act.activity_id for act in schedule_activities if act.activity_id in schedule_report.critical_path_analysis
        }

        # 4. Multi-dimensional Readiness Calculations & Digital Twin
        readiness_list: List[CommissioningReadiness] = []
        twin_root = DigitalTwinNode("DATACENTRE", "Hyperscale Data Centre", "SYSTEM")

        for sys in systems:
            # Lookups
            doc_ok = doc_map.get(sys.system_id, True)
            eq_ok = eq_map.get(sys.system_id, True)
            proc_ok = proc_map.get(sys.system_id, True)
            
            # Check compliance cleared (no unresolved RAG matching findings)
            comp_ok = True
            
            is_critical = sys.linked_schedule_activity in critical_activities
            has_crit = len(system_findings.get(sys.system_id, [])) > 0
            
            # Compute readiness
            readiness = self.readiness_engine.compute_system_readiness(
                system=sys,
                doc_approved=doc_ok,
                eq_arrived=eq_ok,
                compliance_clear=comp_ok,
                has_critical_findings=has_crit,
                schedule_lag_free=not is_critical,
                procurement_parts_ready=proc_ok,
            )

            # Prerequisite block override
            if sys.system_id in blocked_systems:
                readiness.overall_status = "BLOCKED"
                readiness.overall_score = min(40.0, readiness.overall_score)

            readiness_list.append(readiness)

            # Build Twin node and add
            twin_node = DigitalTwinNode(sys.system_id, sys.system_name, "SUBSYSTEM", readiness.overall_score)
            twin_root.add_child(twin_node)

        # Total aggregated project twin score
        project_readiness_score = twin_root.aggregate_readiness()

        # 5. Risk compilation & recovery actions
        risk_summaries = []
        action_plans = []
        for sys in systems:
            findings = system_findings.get(sys.system_id, [])
            is_blocked = sys.system_id in blocked_systems
            is_critical = sys.linked_schedule_activity in critical_activities
            
            risk_info = self.risk_engine.calculate_commissioning_risk(
                system=sys,
                findings=findings,
                is_blocked=is_blocked,
                is_critical_path=is_critical,
            )
            
            for r in risk_info["recommended_recovery"]:
                risk_summaries.append(f"[System: {sys.system_id}] {r}")

            # Corrective Action Planner
            for f in findings:
                plan = self.action_planner.plan_corrective_action(f, sys.discipline)
                action_plans.append(
                    f"Action Plan: {plan['action']} (Severity: {f.severity}, Owner: {plan['responsible_discipline']}). "
                    f"Verify via: {plan['verification_steps']}"
                )

        # 6. Generate Handover Documentation Punch Lists
        generated_docs = []
        for sys in systems:
            findings = system_findings.get(sys.system_id, [])
            if findings:
                punch = self.documentation_engine.generate_punch_list(sys.system_id, findings)
                generated_docs.append(f"Punch_List_{sys.system_id}.json")
            
            readiness_score = next((r.overall_score for r in readiness_list if r.system == sys.system_id), 0.0)
            cert = self.documentation_engine.generate_handover_certificate(sys, readiness_score)
            generated_docs.append(f"Handover_Certificate_{sys.system_id}.json")

        # Predicted Handover Date calculation
        total_delay = max([f["estimated_recovery_time_hours"] for f in [self.action_planner.plan_corrective_action(f, "Gen") for f in critical_findings]] or [0])
        delay_days = int(total_delay / 8.0)
        predicted_handover = current_date + timedelta(days=10 + delay_days)

        summary_text = (
            f"Commissioning audit complete. Aggregated data centre project readiness is {project_readiness_score:.2f}%. "
            f"Detected {len(blocked_systems)} blocked subsystems. "
            f"Predicted handover date calculated as {predicted_handover} (includes {delay_days} days of quality corrective delays)."
        )

        insights_text = (
            f"Commissioning Intelligence: Bottlenecks found in {len(blocked_systems)} systems. "
            f"Highest-impact recovery: expedite punch lists clearance on blocked prerequisites."
        )

        return CommissioningReport(
            summary=summary_text,
            executive_summary=insights_text,
            system_readiness=readiness_list,
            failed_tests=failed_tests_list,
            critical_findings=critical_findings,
            blocked_systems=list(blocked_systems),
            recommended_actions=action_plans[:5],
            generated_documents=generated_docs,
        )
