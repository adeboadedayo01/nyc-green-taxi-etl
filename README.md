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

 Clone the repository:
git clone <repository-url>
cd nyc-green-taxi-etl2. (Optional) Configure environment variables by copying `.env.example` to `.env` and modifying as needed:h
cp .env.example .env
# Edit .env file with your preferred settings3. Start the pipeline:
docker-compose up --build4. Access pgAdmin:
   - URL: http://localhost:8080
   - Email: `admin@admin.com` (or your `PGADMIN_DEFAULT_EMAIL`)
   - Password: `root` (or your `PGADMIN_DEFAULT_PASSWORD`)

Connect to PostgreSQL in pgAdmin:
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

## How It Works

1. **PostgreSQL Service**: Starts a PostgreSQL 13 database with persistent storage
2. **Pipeline Service**: 
   - Waits for PostgreSQL to be ready
   - Downloads green taxi trip data (if not already present)
   - Loads trip data in chunks for efficiency
   - Loads taxi zone lookup data from CSV
   - Creates indexes for better query performance
   - Verifies data was loaded successfully
3. **pgAdmin Service**: Provides web-based database administration

## Data Schema

### green_taxi_trips
Contains green taxi trip records with columns including:
- `lpep_pickup_datetime`, `lpep_dropoff_datetime`
- `PULocationID`, `DOLocationID` (pickup/dropoff location IDs)
- `trip_distance`, `fare_amount`, `total_amount`
- And other trip metrics

### taxi_zones
Contains taxi zone lookup data with columns:
- `LocationID`: Unique zone identifier
- `Borough`: Borough name
- `Zone`: Zone name
- `service_zone`: Service zone type

## Troubleshooting

### Database connection issues
- Ensure PostgreSQL container is healthy before pipeline runs
- Check that ports 5433 (PostgreSQL) and 8080 (pgAdmin) are not in use
- Verify environment variables are set correctly
- Check logs: `docker-compose logs postgres`

### Data download issues
- Check internet connection
- Verify the data URL is accessible
- Check available disk space in `data/` directory
- The pipeline will skip download if file already exists
- Check logs: `docker-compose logs pipeline`

### Pipeline fails to start
- Check Docker logs: `docker-compose logs pipeline`
- Verify all required files are present
- Ensure Docker has sufficient resources allocated
- Check if data directory exists and is accessible

### Port conflicts
- Check if ports are in use: `lsof -i :8080` and `lsof -i :5433`
- Change ports in `.env` file if conflicts occur
- Stop conflicting services or change port mappings in `docker-compose.yml`

### Data persistence
- Database data is stored in a Docker volume named `postgres_data`
- To reset data: `docker-compose down -v` (warning: deletes all data)
- To backup data: `docker-compose exec postgres pg_dump -U root ny_taxi > backup.sql`
- To restore data: `docker-compose exec -T postgres psql -U root ny_taxi < backup.sql`

## Development

### Running the pipelineh
# Run pipeline in foreground (see logs)
docker-compose up --build

# Run pipeline in detached mode (background)
docker-compose up --build -d

# View logs
docker-compose logs -f pipeline

# Stop services
docker-compose down
### Modifying the pipeline
1. Edit `pipeline.py`
2. Rebuild the container: `docker-compose up --build pipeline`

### Resetting the environmentsh
# Stop and remove containers, networks, and volumes
docker-compose down -v

# Restart fresh
docker-compose up --build### Testing changes
# Rebuild only the pipeline container
docker-compose build pipeline

# Restart only the pipeline service
docker-compose up pipeline## Performance Notes

- Data is loaded in chunks (default: 100,000 rows) for memory efficiency
- Indexes are automatically created on location IDs for faster joins
- Connection pooling is used for better database performance
- Downloads are skipped if files already exist (idempotent operation)
- Persistent volumes ensure data survives container restarts

## Data Source

- **NYC TLC Green Taxi Trip Data**: https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- Data is downloaded from: https://d37ci6vzurychx.cloudfront.net/trip-data/
- Taxi zone lookup data is included in the repository

## License

All rights reserved.

## Support

For issues and questions, please open an issue on GitHub.

