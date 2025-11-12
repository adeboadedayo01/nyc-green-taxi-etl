import os
import time
import pandas as pd
import urllib.request
from sqlalchemy import create_engine, text

def wait_for_db(max_retries=30, retry_interval=2):
    """Wait for PostgreSQL to be ready"""
    print("⏳ Waiting for PostgreSQL...")
    for i in range(max_retries):
        try:
            engine = create_engine('postgresql://root:root@postgres:5432/ny_taxi')
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ PostgreSQL is ready!")
            return True
        except Exception as e:
            if i < max_retries - 1:
                print(f"   Attempt {i+1}/{max_retries}...")
                time.sleep(retry_interval)
            else:
                print(f"❌ PostgreSQL failed to start: {e}")
                return False

def download_file(url, local_path):
    """Download file using Python's urllib"""
    try:
        print(f"📥 Downloading from: {url}")
        urllib.request.urlretrieve(url, local_path)
        print(f"✅ Download complete: {local_path}")
        return True
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return False

def load_green_taxi_data():
    """Load green taxi data directly without subprocess"""
    try:
        engine = create_engine('postgresql://root:root@postgres:5432/ny_taxi')
        
        print("📊 Loading green taxi data...")
        df = pd.read_parquet('/app/data/green_tripdata_2019-10.parquet')
        print(f"📁 Loaded {len(df):,} rows from parquet")
        
        # Handle datetime columns
        datetime_cols = ['tpep_pickup_datetime', 'tpep_dropoff_datetime', 
                       'lpep_pickup_datetime', 'lpep_dropoff_datetime']
        for col in datetime_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
        
        # Load to database in chunks
        chunk_size = 100000
        total_rows = len(df)
        
        for i in range(0, total_rows, chunk_size):
            start_time = time.time()
            chunk = df[i:i + chunk_size]
            
            if_exists = "replace" if i == 0 else "append"
            chunk.to_sql(
                name='green_taxi_trips',
                con=engine,
                if_exists=if_exists,
                index=False,
                method="multi"
            )
            
            elapsed = time.time() - start_time
            percent = min(i + len(chunk), total_rows) / total_rows * 100
            
            print(f"✅ Chunk {i//chunk_size + 1}: {len(chunk):,} rows ({elapsed:.1f}s) - {percent:.1f}%")
        
        print(f"🎉 Successfully loaded {total_rows:,} rows into green_taxi_trips")
        return True
        
    except Exception as e:
        print(f"❌ Error loading green taxi data: {e}")
        return False

def main():
    print("🚀 Starting NYC Taxi Data Pipeline")
    print("=" * 50)
    
    # Wait for database
    if not wait_for_db():
        return
    
    # Download green taxi data using Python
    print("📥 Downloading green taxi data...")
    url = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2019-10.parquet"
    local_path = "/app/data/green_tripdata_2019-10.parquet"
    
    if not download_file(url, local_path):
        return
    
    # Load green taxi data directly
    print("\n🚕 Loading Green Taxi Data...")
    if not load_green_taxi_data():
        print("❌ Failed to load green taxi data")
        # Continue to load taxi zones anyway
    
    # Load taxi zones from local CSV file
    print("\n🗺️ Loading Taxi Zones from local CSV...")
    engine = create_engine('postgresql://root:root@postgres:5432/ny_taxi')
    
    taxi_zones_path = "/app/data/taxi_zone_lookup.csv"
    
    if os.path.exists(taxi_zones_path):
        print(f"📁 Reading taxi zones from: {taxi_zones_path}")
        df_taxi_zones = pd.read_csv(taxi_zones_path)
        print(f"📊 Loaded {len(df_taxi_zones)} taxi zones from CSV")
        print(f"📋 Columns in CSV: {df_taxi_zones.columns.tolist()}")
        
        df_taxi_zones.to_sql(
            name='taxi_zones',
            con=engine,
            if_exists='replace',
            index=False
        )
        print("✅ Taxi zones loaded from local CSV file")
    else:
        print(f"❌ Taxi zones file not found at: {taxi_zones_path}")
        return
    
    # Final verification
    print("\n📊 Final Verification:")
    with engine.connect() as conn:
        # Check taxi zones
        try:
            result = conn.execute(text("SELECT COUNT(*) FROM taxi_zones"))
            zones_count = result.scalar()
            print(f"✅ Taxi Zones: {zones_count} rows")
        except Exception as e:
            print(f"❌ Taxi zones table error: {e}")
        
        # Check green taxi trips
        try:
            result = conn.execute(text("SELECT COUNT(*) FROM green_taxi_trips"))
            green_count = result.scalar()
            print(f"✅ Green Taxi Trips: {green_count:,} rows")
        except Exception as e:
            print(f"❌ Green taxi trips table error: {e}")
        
        # Show sample data
        print("\n📍 Sample Taxi Zones:")
        try:
            result = conn.execute(text("SELECT * FROM taxi_zones LIMIT 3"))
            for row in result:
                print(f"   {row}")
        except Exception as e:
            print(f"   Error reading taxi zones: {e}")
    
    print("\n🎉 PIPELINE COMPLETE!")
    print("   Access your data at: http://localhost:8080")
    print("   PostgreSQL Port: 5433")
    print("   Username: admin@admin.com")
    print("   Password: root")

if __name__ == "__main__":
    main()