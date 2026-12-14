Core database
=============

The first website pass is browsing-only. No user accounts, saved properties,
saved searches, or alerts are part of the active database scope.

The SQLite initializer remains available for local development, but there are
currently no active migrations or seed data. User-specific schema and demo data
have been retained under the repository-root archive/ directory for possible
reuse in a later product phase. They are not loaded by init_sqlite.py.

Files
-----

- migrations/ - active, ordered SQL schema migrations (currently empty)
- seeds/ - optional controlled reference data (currently empty)
- tests/ - schema and integration tests
- hintel.sqlite3 - local database file (generated, not source-controlled)
- init_sqlite.py - create or migrate the database
- publish_sqlite.py - reserved placeholder for future dbt Gold publication

Initialize
----------

From the repository root:

    python database/core/init_sqlite.py

When dbt Gold contracts and the website-serving data requirements are defined,
introduce and test migrations for those browsing needs. Do not add raw Bronze
or Silver datasets to this database.

Do not commit hintel.sqlite3. Keep credentials and secrets outside source
control.
