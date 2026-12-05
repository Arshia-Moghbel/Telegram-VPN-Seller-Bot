# Vpnifi — Telegram VPN Seller Bot

[![XERJ Corpus Contributor](https://hub.xerj.org/contributors/Arshia-Moghbel/badge.svg)](https://hub.xerj.org/contributors/Arshia-Moghbel)

A Persian/English Telegram bot for selling and managing VPN subscriptions, built with Python, aiogram 3, and SQLAlchemy.

**Telegram bot:** [@Vpnifi26_bot](https://t.me/Vpnifi26_bot)

> On `/start`, the bot asks each user to choose Persian or English. It reads the
> account's Telegram display name automatically and uses it in the welcome
> message; it does not ask the user to provide a name.

## Overview

Vpnifi provides a modular workflow for browsing VPN plans, placing orders, submitting payment receipts, and managing orders through an administrator interface. It supports multiple VPN server records and selects an eligible, least-loaded server when an order is approved.

VPN configuration delivery is currently manual. Automatic provisioning is not enabled until a specific VPN panel and its API credentials are configured.

## Features

### User
- User registration
- Browse VPN plans and tariffs
- Create orders and submit payment receipts
- View available VPN servers
- Read connection guides for Android, iOS, Windows, macOS, and Linux
- Contact support

### Admin
- Manage orders and verify payments
- Send VPN configurations
- Manage users and broadcast messages
- View sales statistics
- Manage VPN server records, including location, protocol, priority, and capacity

## Technology

- Python 3.12
- aiogram 3
- SQLAlchemy 2 (async)
- SQLite for the standard single-instance Docker setup
- PostgreSQL for the separate production Compose deployment
- Alembic for PostgreSQL schema migrations
- Docker and Docker Compose

## Run with Docker Compose

Docker Compose is the recommended way to run Vpnifi on a personal computer or a single Linux server. The standard Compose setup runs the bot with SQLite and a separate scheduled backup service.

### Requirements

Install [Docker Desktop](https://docs.docker.com/get-started/get-docker/) on macOS or Windows, or Docker Engine and Docker Compose v2 on Linux. Python is not required on the host machine.

### 1. Clone the repository

~~~bash
git clone https://github.com/Arshia-Moghbel/Telegram-VPN-Seller-Bot.git
cd Telegram-VPN-Seller-Bot
~~~

### 2. Configure environment variables

Create your local environment file:

~~~bash
cp .env.example .env
~~~

Edit .env and provide the two required values:

~~~dotenv
BOT_TOKEN=your_telegram_bot_token
ADMIN_ID=123456789
~~~

- **BOT_TOKEN:** Create a bot with [@BotFather](https://t.me/BotFather) and paste its token.
- **ADMIN_ID:** Your numeric Telegram user ID. This account receives administrator access.

The application validates both values at startup and exits if either is missing or invalid.

Optional settings:

| Variable | Purpose | Default |
|---|---|---|
| LOG_LEVEL | Logging verbosity | INFO |
| LOG_FILE | Optional log file path | Empty (console logging) |
| PAYMENT_CARD | Payment card information shown in the payment flow | Empty |
| CARD_OWNER | Payment card owner name | Empty |
| SUPPORT_USERNAME | Support Telegram username | Empty |
| BACKUP_RETENTION_DAYS | Number of days to retain SQLite backups | 14 |
| BACKUP_INTERVAL_SECONDS | Delay between automatic backups | 86400 (24 hours) |

The standard Docker Compose file sets DATABASE_URL and INSTANCE_LOCK_PATH inside the container. You normally do not need to change those values in .env for this setup.

Keep .env private. Never commit your bot token, administrator details, payment information, or other secrets.

### 3. Build and start

Run from the repository root:

~~~bash
docker compose up -d --build
~~~

Compose starts two services:

- **bot** — builds the Python image, initializes the database, and starts Telegram polling.
- **backup** — creates SQLite database backups and removes backups older than the configured retention period.

The database is stored on the host in ./data/vpnifi.db. Backups are stored in ./backups/. Both directories persist when containers are recreated.

### 4. Check status and logs

~~~bash
docker compose ps
docker compose logs -f bot
~~~

To follow backup-service logs:

~~~bash
docker compose logs -f backup
~~~

The bot health check calls Telegram's getMe API using the configured token. A healthy status therefore requires the container to reach Telegram successfully.

When the bot is running, open [@Vpnifi26_bot](https://t.me/Vpnifi26_bot) in Telegram and send /start.

### 5. Stop, restart, and update

Stop and remove containers while preserving host database and backup files:

~~~bash
docker compose down
~~~

Start again:

~~~bash
docker compose up -d
~~~

Restart only the bot:

~~~bash
docker compose restart bot
~~~

Update the source and rebuild:

~~~bash
git pull
docker compose up -d --build
~~~

Do not use docker compose down -v for routine shutdowns or updates. Removing volumes can permanently delete database data in deployments that use named volumes.

## Database and backups

### SQLite persistence

The standard compose.yaml uses:
- Container database: /app/data/vpnifi.db
- Host database: ./data/vpnifi.db
- Host backup directory: ./backups/

The bot and backup containers mount the same database directory. The backup container mounts it read-only and writes backup files to ./backups.

A backup is created when the backup service starts, then at the interval configured by BACKUP_INTERVAL_SECONDS. The default retention period is 14 days.

### Create a manual backup

~~~bash
docker compose exec backup python scripts/backup_sqlite.py
~~~

The command prints the path of the created backup.

### Restore a backup

Stop the services before replacing the live database:

~~~bash
docker compose down
cp ./backups/NAME_OF_BACKUP.db ./data/vpnifi.db
docker compose up -d
~~~

Replace NAME_OF_BACKUP.db with the actual backup filename. Keep a separate copy of the current database before restoring if you may need to roll back.

### Move an existing local SQLite database into Docker

If you previously ran the application directly on your host and want to use that database in Docker, copy it before the first Docker start:

~~~bash
mkdir -p data
cp vpnifi.db data/vpnifi.db
docker compose up -d --build
~~~

Host execution and Docker use different database files by default. They remain separate unless you migrate the file as shown above.

## PostgreSQL deployment

A separate Compose file is provided for a PostgreSQL-backed deployment. It starts PostgreSQL 17 and runs Alembic migrations before starting the bot.

1. Create and configure the root .env file as described above.
2. Add a strong database password:

~~~dotenv
POSTGRES_DB=vpnifi
POSTGRES_USER=vpnifi
POSTGRES_PASSWORD=replace_with_a_strong_password
~~~

3. Run from the repository root:

~~~bash
docker compose -f deploy/compose.production.yaml up -d --build
~~~

4. Inspect services and logs:

~~~bash
docker compose -f deploy/compose.production.yaml ps
docker compose -f deploy/compose.production.yaml logs -f bot
docker compose -f deploy/compose.production.yaml logs -f db
~~~

This deployment uses named Docker volumes for PostgreSQL data, bot data, and bot logs. The SQLite backup service from the standard Compose file is not included here. Configure and test a PostgreSQL backup strategy before relying on this deployment for production data.

Use a strong password that is safe to place in a PostgreSQL connection URL. If it contains URL-reserved characters, URL-encode it before using it in the connection URL.

## Troubleshooting

### Missing configuration error

Check that .env exists in the repository root and contains a valid BOT_TOKEN and numeric ADMIN_ID. After editing environment values, recreate the bot container:

~~~bash
docker compose up -d --force-recreate bot
~~~

### Cannot connect to Telegram

Check the token, Docker's internet connectivity, and whether Telegram's API is reachable from your network:

~~~bash
docker compose logs --tail=100 bot
docker compose ps
~~~

The health check also depends on Telegram API connectivity.

### Database appears empty after switching run modes

Host execution and Docker use different database files by default. Copy your existing vpnifi.db into ./data/vpnifi.db before starting Docker, as described in the migration section.

### Another bot process is already running

Vpnifi uses an instance lock to prevent multiple polling processes from consuming updates for the same bot. Stop the other instance before starting another one. Do not run multiple bot containers against the same SQLite database.

### Rebuild after changing dependencies or Docker configuration

~~~bash
docker compose down
docker compose up -d --build
~~~

## Development without Docker

For local Python development, use Python 3.12:

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
~~~

Set BOT_TOKEN and ADMIN_ID in .env, then run:

~~~bash
python main.py
~~~

On Windows PowerShell, activate the virtual environment with:

~~~powershell
.\.venv\Scripts\Activate.ps1
~~~

The default local database URL is sqlite+aiosqlite:///vpnifi.db. This is not the same file used by the standard Docker Compose setup.

## GitHub Actions

GitHub Actions verifies syntax and runs the isolated smoke tests. It does not
start Telegram polling or use the production bot token.

For a manual, temporary run, use **Actions → Run VPNifi temporarily - select duration → Run
workflow** and select 5, 15, or 30 minutes. GitHub shows this selector only
when you press **Run workflow**; an automated trigger uses its default of 15
minutes. Add the `BOT_TOKEN` and `ADMIN_ID`
repository secrets first; `PAYMENT_CARD`, `CARD_OWNER`, and `SUPPORT_USERNAME`
remain optional. The runner's database is deleted when that run ends, so this
mode is only suitable for demonstration or short-term use. Do not run it while
the same token is polling from Docker or a server, because Telegram permits
only one polling process per bot token.

For a persistent bot, use Docker Compose or the supplied systemd unit. Their
`restart: unless-stopped` / `Restart=always` policies start the bot after a
server reboot and retain users, language preferences, orders, and settings in
the deployment database. GitHub-hosted runners are deleted after every run, so
they cannot retain user data between temporary executions.

## Project structure

~~~text
Telegram-VPN-Seller-Bot/
├── .github/
├── database/
├── deploy/
│   ├── compose.production.yaml
│   └── systemd/
├── Filters/
├── handlers/
├── keyboards/
├── models/
├── scripts/
│   ├── backup_loop.sh
│   ├── backup_sqlite.py
│   └── healthcheck.py
├── services/
├── states/
├── tests/
├── .dockerignore
├── .env.example
├── Dockerfile
├── compose.yaml
├── config.py
├── db.py
├── main.py
└── requirements.txt
~~~

## Architecture

~~~text
Telegram Users
      |
      v
Telegram Bot / aiogram Handlers
      |
      v
Service Layer
      |
      v
SQLAlchemy
      |
      v
SQLite or PostgreSQL
~~~

## Current status

- [x] Modular bot structure
- [x] Persian/English onboarding, saved language preference, and account-name welcome
- [x] Bilingual editable customer texts, guides (including Linux), and button labels; each override can be restored to its built-in default
- [x] User registration and VPN plans
- [x] Order creation and payment receipt submission
- [x] Admin order and user management
- [x] Multiple VPN server records and capacity-aware server selection
- [x] Docker Compose deployment
- [x] PostgreSQL deployment configuration and Alembic migration workflow
- [x] Temporary GitHub Actions polling runs for 5, 15, or 30 minutes, with isolated smoke tests
- [ ] Automatic VPN provisioning through a VPN panel API
- [ ] A GitHub-hosted runner is not persistent hosting: it stops at the selected duration and its database is discarded
- [ ] No hosted VPN panel, server credentials, domain, or automatic subscription provisioning is included in this repository

## License

This project is licensed under the [MIT License](LICENSE).
