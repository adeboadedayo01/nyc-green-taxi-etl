# NYC Green Taxi Data Pipeline

A Dockerized ETL pipeline that downloads and loads NYC green taxi trip data into PostgreSQL for analysis.

## Features

- Downloads NYC green taxi trip data (October 2019)
- Loads trip data into PostgreSQL in optimized chunks
- Loads taxi zone lookup data
- Provides pgAdmin web interface for data exploration
- Health checks and retry logic for robust execution
- Persistent database storage with Docker volumes
- Configurable via environment variables
- Automatic index creation for better query performance
- Idempotent operations (skips download if file exists)

## Prerequisites

- Docker and Docker Compose installed
- At least 2GB of free disk space for data
- Internet connection (for downloading data)

## Quick Start

1. Clone the repository:
git clone <repository-url>
cd nyc-green-taxi-etl2. (Optional) Configure environment variables by copying `.env.example` to `.env` and modifying as needed:h
cp .env.example .env
# Edit .env file with your preferred settings3. Start the pipeline:
docker-compose up --build4. Access pgAdmin:
   - URL: http://localhost:8080
   - Email: `admin@admin.com` (or your `PGADMIN_DEFAULT_EMAIL`)
   - Password: `root` (or your `PGADMIN_DEFAULT_PASSWORD`)

5. Connect to PostgreSQL in pgAdmin:
   - Host: `postgres` (when connecting from pgAdmin container)
   - Port: `5432`
   - Database: `ny_taxi`
   - Username: `root` (or your `POSTGRES_USER`)
   - Password: `root` (or your `POSTGRES_PASSWORD`)

## Environment Variables

Create a `.env` file in the project root to customize configuration:

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_USER` | PostgreSQL username | `root` |
| `POSTGRES_PASSWORD` | PostgreSQL password | `root` |
| `POSTGRES_DB` | Database name | `ny_taxi` |
| `POSTGRES_PORT` | PostgreSQL port (host) | `5433` |
| `PGADMIN_DEFAULT_EMAIL` | pgAdmin login email | `admin@admin.com` |
| `PGADMIN_DEFAULT_PASSWORD` | pgAdmin login password | `root` |
| `DATA_CHUNK_SIZE` | Rows per chunk for loading | `100000` |
| `TAXI_DATA_URL` | URL to download taxi data | (see pipeline.py) |

## Project Structure
