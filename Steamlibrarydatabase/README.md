A self-learning project, making a database about my personal steam library. The goal of the project is to have a database to show all the games I have in my library, their initial cost, their current cost, play time, amount of achievements, etc.
Another goal is to showcase my technical skills and keep learning.



\## Current Implementation



The Steam Library Database is a Python-based ETL project that extracts data from the Steam Web API, transforms and validates the retrieved information, and loads it into a relational PostgreSQL database.



\### Implemented Features



\- Steam library and playtime extraction

\- Achievement definitions and account-specific achievement progress

\- Relational database design with primary and foreign key constraints

\- JSON transformation and UTC timestamp conversion

\- Data quality validation and reconciliation between API endpoints

\- Parameterized SQL queries and batch database operations

\- Transactional data loading

\- Idempotent imports using PostgreSQL upserts

\- Database-driven batch processing

\- Incremental initial ingestion based on persistent import status

\- Custom exception handling and API error classification

\- Persistent execution logging

\- Configurable batch sizes through command-line arguments

\- Bounded retry eligibility with cooldown periods

\- Analytical and operational monitoring SQL queries



\### Database Schema



| Table | Purpose |

|---|---|

| games | General game information |

| library | Account-specific playtime and library information |

| achievements | Game achievement definitions |

| user\_achievements | Personal achievement progress |

| achievement\_import\_status | Persistent ETL execution metadata |



\### Running the Pipeline



Import or update the Steam library:



`python src/main.py`



Import achievement data for the next ten eligible played games:



`python src/import\_all\_achievements.py --limit 10`



The pipeline records execution outcomes using three statuses:



\- SUCCESS: Achievement data successfully imported.

\- NO\_STATS: Steam reports that the game does not expose statistics.

\- FAILED: An unsuccessful import requiring investigation or an eligible retry.



Execution logs are stored locally in `logs/etl.log`.



\### Current Limitations and Future Development



\- Expand achievement ingestion to the entire eligible Steam library.

\- Test and improve retry policies.

\- Implement periodic refreshes for previously imported achievement records.

\- Introduce historical execution tracking.

\- Integrate game pricing and purchase information.

\- Develop automated tests and scheduled pipeline execution.

\- Create a Power BI dashboard.

\- Explore cloud-based data ingestion and processing.

