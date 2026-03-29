# Changelog

All notable changes to Anima AIOS will be documented in this file.

## [Unreleased]

### v6.2.4 (2026-03-29)
- Hook system infrastructure
  - HookManager: Unified hook framework
  - HookStore: SQLite-based persistence
  - Built-in hooks: learning_logger, auth_check, error_handler
  - Triggers: PRE_EXECUTE, POST_EXECUTE, ON_ERROR, ON_SUCCESS
  - Priority ordering: CRITICAL > HIGH > MEDIUM > LOW
  - Timeout and retry support
- Learning log system
  - LearningLogger: Standardized learning behavior logging
  - LearningExtractor: Pattern-based learning from memory files
  - Categories: CORRECTION, INSIGHT, KNOWLEDGE_GAP, BEST_PRACTICE, ERROR
  - .learnings/ directory sync (compatible with self-improving-agent)
  - HookLearningBridge: Hook system integration
- Integration tests: All 4 phases passed

### v6.2.3 (2026-03-26)
- Documentation transparency improvements
- Environment variable unification
- Privacy default protection (team_mode=false)

### v6.2.2 (2026-03-26)
- Quality assessment system
- Per-Agent configuration override

### v6.2.1 (2026-03-26)
- Cognitive progress visualization
- Security and privacy fixes

## [6.2.0] - 2026-03-26

### Added
- 5-Layer Memory Architecture (L1-L5)
- Knowledge Palace with 5-level spatial structure
- Pyramid knowledge organization (Instance→Rule→Pattern→Ontology)
- Ebbinghaus memory decay function
- 5-Dimensional cognitive profile
- Health system (5 modules)
- LLM-powered processing (quality assessment, dedup, classification)
- Native memory import from OpenClaw

### Changed
- "Zero-intrusion" to "Low-intrusion" (documentation transparency)
- team_mode default to false (privacy protection)

## [6.1.0] - 2026-03-25
### Added
- Basic memory sync
- EXP tracking
- Level system
- Daily quests

## [6.0.0] - 2026-03-24
### Added
- Initial release
- 5-Layer memory architecture concept
- Knowledge Palace prototype
