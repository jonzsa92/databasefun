\# Changelog



All notable changes to the Steam Library Database project will be documented in this file.



\## \[0.2.0] - 2026-11-26



\### Added



\- Steam achievement API integration.

\- Achievement definitions and personal achievement progress tables.

\- Dedicated JSON transformation and data validation modules.

\- Batch achievement imports using parameterized SQL.

\- Transactional achievement loading with upsert functionality.

\- Database-driven game selection.

\- Persistent execution logging.

\- Configurable batch sizes using command-line arguments.

\- Incremental initial ingestion.

\- Persistent achievement import status tracking.

\- Custom exception handling for games without Steam statistics.

\- Conditional retry eligibility with attempt limits and cooldowns.

\- Analytical and operational monitoring queries.



\### Fixed



\- PostgreSQL parameter type ambiguity through explicit type casting.

\- Incorrect classification of games without Steam statistics as unexpected import failures.

\- Repeated selection of games already classified as having no statistics.



\## \[0.1.0]



\### Added



\- Initial PostgreSQL database schema.

\- Steam Web API integration for owned games and playtime.

\- Reusable PostgreSQL connection module.

\- Environment-based configuration.

\- Initial Steam library ETL pipeline.

\- Upsert functionality for repeatable library imports.

\- Python dependency management and Git ignore configuration.

