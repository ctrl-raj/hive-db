# Hive DB

**Status: Offline for development**

Hive DB will be back online once the finished version is ready. The current CLI is an early development version.

Hive DB is a Python CLI that adds virtual folders to MySQL tables. For example, `hr/Staff` identifies the `Staff` table in the `hr` folder. MySQL stores the actual table under a generated name, such as `hive_t_1`.

## Requirements

- Git to clone the repository
- [uv](https://docs.astral.sh/uv/getting-started/installation/) to install and run the Python project. The project uses Python 3.12 or newer, and uv can install Python if needed.
- A running local [MySQL server](https://dev.mysql.com/doc/mysql-getting-started/en/) on its default port and a MySQL account with permission to create a database and manage its tables
- A working system credential store. Hive uses Keychain on macOS, Credential Manager on Windows, and a Secret Service provider such as GNOME Keyring on Linux.

Hive currently connects to `localhost`. Remote hosts and custom ports are not configurable in the CLI.

## Install

Install MySQL Server using the [MySQL installation guide](https://dev.mysql.com/doc/mysql-getting-started/en/). Start the server and make sure you know the username and password for a MySQL account. Installing the MySQL client alone does not start a server.

### macOS and Linux

Open Terminal. If uv is not installed, install it with the [official installer](https://docs.astral.sh/uv/getting-started/installation/).

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Open a new terminal if `uv` is not found. Clone the repository and install the project.

```sh
git clone https://github.com/ctrl-raj/hive-db.git
cd hive-db
uv sync
uv run hive --help
```

On Linux, log in to a desktop session with an unlocked Secret Service keyring. Headless environments need an available D-Bus session and a configured Secret Service provider for login to work.

### Windows

Open PowerShell. If uv is not installed, install it using the [official installer](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a new PowerShell window if `uv` is not found. Clone the repository and install the project.

```powershell
git clone https://github.com/ctrl-raj/hive-db.git
cd hive-db
uv sync
uv run hive --help
```

Start the MySQL Windows service configured during installation. Credential Manager must be available to your Windows account.

## Try it

Run these commands from the project directory on any supported operating system. Replace the login placeholders with your MySQL credentials. A successful login confirms that Hive can connect to MySQL.

```text
uv run hive login YOUR_MYSQL_USER YOUR_MYSQL_PASSWORD
uv run hive -n hive_test
uv run hive hive_test "CREATE TABLE hr/Staff (id INT PRIMARY KEY, name VARCHAR(100))"
uv run hive hive_test "INSERT INTO hr/Staff (id, name) VALUES (1, 'Raj')"
uv run hive hive_test "SELECT * FROM hr/Staff"
```

The last command should display a row containing `1` and `Raj`. The project name is the MySQL database name. `-n` creates a new database, so choose a different name if `hive_test` already exists. The `hr` folder is created implicitly when the table is created.

Hive takes the password as a command-line argument. It may be visible in shell history or to other processes. Avoid using a sensitive production account. Hive checks the login, stores the password in the system credential store and saves the username in `~/.hive-db/session.json`.

Wrap each SQL query in double quotes so your shell passes it as one argument. To remove the test table and log out, run:

```text
uv run hive hive_test "DROP TABLE hr/Staff"
uv run hive logout
```

Logging out removes the saved login. The `hive_test` database remains in MySQL.

## Commands

| Command | Purpose |
| --- | --- |
| `uv run hive login <user> <password>` | Check and save MySQL credentials |
| `uv run hive -n <project_name>` | Create a database and its Hive metadata table |
| `uv run hive <project_name> "<query>"` | Translate and execute one SQL statement |
| `uv run hive logout` | Remove the current saved login |
| `uv run hive --help` | Display usage |

## How it works

Here is an example of how tables appear in virtual folders.

```mermaid
flowchart TD
    DB[Database] --> Sales[Sales folder]
    DB --> HR[HR folder]
    Sales --> Orders[Orders]
    Sales --> Customers[Customers]
    HR --> Staff[Staff]
    HR --> Payroll[Payroll]
```

Each Hive project has a `hive_metadata` table. It maps a folder and table name to a physical table name.

| folder_path | table_name | physical_name |
| --- | --- | --- |
| hr | Staff | hive_t_1 |
| sales | Orders | hive_t_2 |

For example, Hive translates `SELECT * FROM hr/Staff` into ``SELECT * FROM `hive_t_1` `` and sends it to MySQL. Folder names are virtual and do not create filesystem directories. Direct access to the physical tables through MySQL remains possible.

The current parser handles `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `CREATE TABLE` and `DROP TABLE` with one-level folder paths. It supports a limited SQL syntax, including single-table `SELECT` queries without aliases, joins, subqueries or `UNION`. SQL comments and nested folders are not supported. MySQL and Hive metadata can become inconsistent if tables are changed directly in MySQL.

## Troubleshooting

- **Connection failed** — Check that MySQL Server is running locally and accepts connections on its default port. Confirm your MySQL username and password.
- **Access denied or database creation failed** — Confirm the account has the necessary MySQL permissions and the project database does not already exist.
- **Credential store error** — Unlock the system credential store. On Linux, check that a Secret Service provider is running in your desktop or D-Bus session.
- **Command not found** — Open a new terminal after installing uv, check `uv --version`, and run `uv run hive --help` from the project directory.
