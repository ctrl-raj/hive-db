# Hive DB

**Status: Offline for development**

Hive DB will be back online once the finished version is ready. This repository will be updated when it returns.

## Planned architecture

Hive DB is planned as a Python CLI that organizes MySQL tables into virtual folders. The architecture below describes the intended design. It has not been implemented yet.

```mermaid
flowchart LR
    A[User SQL] --> B[Hive DB CLI]
    B --> C[Parse table paths]
    C --> D[Look up hive_table]
    D --> E[Rewrite SQL]
    E --> F[MySQL]
    F --> G[Display results in CLI]
```

### Folders and tables

Each database will have a `hive_table` metadata table that maps a folder and table name to a physical MySQL table. For example,

| folder_path | table_name | physical_name |
| --- | --- | --- |
| sales_folder | Orders | hive_t_1 |
| sales_folder | Customers | hive_t_2 |
| hr_folder | Staff | hive_t_3 |
| hr_folder | Payroll | hive_t_4 |

Physical names allow different folders to contain tables with the same logical name. Folders are virtual and do not require filesystem directories.

### Query syntax

Users will reference tables with `folder/table` syntax.

```sql
SELECT * FROM hr_folder/Staff;
```

The CLI will check the mapping and send the translated query to MySQL.

```sql
SELECT * FROM `hive_t_3`;
```

The parser will recognize paths in table references while preserving division operators and quoted values. The CLI can require paths for its own queries. Direct MySQL access remains possible for users with MySQL permissions.

### Stack and first release

- Python for the CLI and query handling
- MySQL and MySQL Connector/Python for storage and connectivity
- `argparse` for command-line arguments and `input()` for the interactive shell
- `pyproject.toml` for packaging

The first milestone is a working `SELECT` through a folder path. The planned MVP uses one database connection and one folder level. It will add `CREATE TABLE` and `DROP TABLE` handling to maintain metadata, followed by `INSERT`, `UPDATE`, and `DELETE`. Nested folders and broader SQL syntax can follow later.

