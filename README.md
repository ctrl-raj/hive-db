# Hive DB

A CLI that puts MySQL tables into virtual folders. For example, `hr/Staff` is the `Staff` table in the `hr` folder.

```mermaid
flowchart TD
    DB[Database] --> Sales[Sales folder]
    DB --> HR[HR folder]
    Sales --> Orders[Orders]
    Sales --> Customers[Customers]
    HR --> Staff[Staff]
    HR --> Payroll[Payroll]
```

Hive DB is offline for development and will be back when the finished version is ready.

## Start it

1. Start MySQL Server and install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Clone the project and install it:

   ```bash
   git clone https://github.com/ctrl-raj/hive-db.git
   cd hive-db
   uv sync
   ```

3. Log in with your MySQL credentials and create a project:

   ```bash
   uv run hive login YOUR_MYSQL_USER YOUR_MYSQL_PASSWORD
   uv run hive -n hive_test
   ```

4. Create a table and query it:

   ```bash
   uv run hive hive_test "CREATE TABLE hr/Staff (id INT, name VARCHAR(100))"
   uv run hive hive_test "SELECT * FROM hr/Staff"
   ```

These commands work on macOS, Linux and Windows. Hive uses your system credential store. On Linux, a Secret Service keyring must be available and unlocked. Your password may appear in shell history when logging in.
