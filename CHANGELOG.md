# Changelog

All notable changes to TraceOS.

## [0.1.0] — 2026-06-29

### Added

#### Core
- Experiment Specification (RFC-0001): standardized YAML format for AI experiments
- Domain model: ExperimentSpec, Run, ArtifactSet, EvaluationResult, AnalysisObject, Event
- ID system: UUID7 with type prefixes (exp_, run_, ds_, mdl_, evt_, etc.)
- Event Store: JSONL-based append-only event log with 18 event types

#### CLI
- `experiment run <config>`: one-command experiment execution
- `experiment train <config>`: training only
- `experiment evaluate <run-id>`: evaluation only
- `experiment report <run-id>`: HTML/JSON report generation
- `experiment analyze <run-id>`: capability vector + failure taxonomy + recommendations
- `experiment compare <id1> <id2>`: cross-run dimension comparison
- `experiment datasets list|download|info`: dataset management
- `experiment runs list|info|delete|clean`: run history management
- `experiment plugins list|info|validate`: plugin management
- `experiment config show|init|validate`: configuration management

#### Adapter SDK
- DatasetAdapter, ModelAdapter, TrainerAdapter, EvaluatorAdapter, Analyzer ABCs
- Mock Adapter: deterministic fake data (CPU-only, instant demo)
- ABC Adapter: wraps amazon-far/abc training pipeline via subprocess
- Dummy Adapter: minimal example (45 lines, proves SDK independence)

#### Artifacts
- Standardized output directory structure (RFC-0004)
- Per-run artifacts.json index
- RunRegistry: JSON-based experiment catalog with filtering
- Experiment config snapshot

#### Reports
- HTML report: self-contained, no external CSS/JS dependencies
- JSON report: structured summary with events, evaluation, config
- Trace Report branding

#### Analytics Engine (Trace Intelligence)
- CapabilityAnalyzer: domain-agnostic capability scoring
- RoboticsCapabilityAnalyzer: success rate, precision, speed, robustness
- FailureAnalyzer: grasp/placement/timeout classification
- ComparisonAnalyzer: dimension-by-dimension delta analysis
- TrendAnalyzer: metric evolution tracking
- RecommendationAnalyzer: evidence-based improvement suggestions

#### Platform
- Stage-Gated development process (6 Gates)
- System Stability Gate (SSGS v1.0) with 5 invariants
- Final Acceptance Test Suite with 5 acceptance tests
- 97 unit/integration tests

### Known Limitations
- ABC Adapter requires GPU (8x H100/H200) and ABC repository setup
- Plugin discovery uses hardcoded if/elif (not entry_points yet)
- Failure classification uses simplified duration-based heuristics
- Capability schema currently only supports "robotics" domain
- Windows terminal may display Unicode characters incorrectly
