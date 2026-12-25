from pathlib import Path
import pandas as pd
import logging
import urllib 
import os 
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sqlalchemy.orm import sessionmaker

script_dir = Path(__file__).parent #points to experiment/phase-0
project_dir = script_dir.parent #climbs up 1 level to project root directory


print(project_dir,"\n",script_dir)


load_dotenv(dotenv_path=project_dir / '.env') #load environment variables from .env file

data_path = project_dir / 'data' #points to data folder in project root directory







from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus


db_host = os.getenv('SQL_SERVER_HOST')
db_port = os.getenv('SQL_SERVER_PORT')
db_user = os.getenv('SQL_SERVER_USER')
db_password = os.getenv('SQL_SERVER_PASSWORD')
db_database = os.getenv('SQL_SERVER_DATABASE')

df = pd.read_csv(data_path / 'dynamic_supply_chain_logistics_dataset.csv') #read the CSV file into a DataFrame

print("DataFrame loaded successfully. Number of rows:", len(df))

legacy_mapping = {
    'timestamp': 'TS_UTC',
    'vehicle_gps_latitude': 'V_LAT',
    'vehicle_gps_longitude': 'V_LON',
    'iot_temperature': 'IOT_TEMP_VAL_C',
    'cargo_condition_status': 'CARGO_COND_CD',
    'risk_classification': 'RISK_CLS_TXT',
    'delay_probability': 'DELAY_PROB_DEC',
    'port_congestion_level': 'PRT_CONG_LVL',
    'route_risk_level': 'RT_RSK_TDX'
}
df = df.rename(columns=legacy_mapping)
df['SYS_INGEST_FLAG'] = 'Y' #add a new column SYS_INGEST_FLAG with value 'Y'



DATABASE_URL =  (
    f"mysql+pymysql://{db_user}:{db_password}"
    f"@{db_host}:{db_port}/{db_database}"
    "?charset=utf8mb4"
)



engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=True
)
SessionLocal = sessionmaker(bind=engine)

df.to_sql('TBL_SC_FKEET_HIST_RAW', con=engine, if_exists='replace', index=False) #write the DataFrame to the database table 'source_data'



def test_connection():
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT VERSION(), DATABASE(), NOW()")
            )
            print("Connection successful!")
            print(result.fetchone())

    except Exception as e:
        print("Connection failed:", e)

test_connection()    


loaded_df = pd.read_sql('SELECT * FROM TBL_SC_FKEET_HIST_RAW', con=engine) #read the data back from the database to verify
print("Data loaded into the database successfully. Number of rows:", len(loaded_df))
print("Data migration completed successfully.")

