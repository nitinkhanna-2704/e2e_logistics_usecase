import os 
import urllib
import requests
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine,text
from sqlalchemy.orm import sessionmaker
from langchain_core.tools import tool
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS


script_dir = Path(__file__).parent #points to experiment/phase-0
project_dir = script_dir.parent #climbs up 1 level to project root directory

load_dotenv(project_dir / ".env")

FAISS_INDEX_PATH = os.getenv('FAISS_INDEX_PATH', project_dir / 'output' / 'faiss_index') #points to faiss_index folder in output folder
EMBEDDINGS_MODEL = os.getenv('EMBEDDINGS_MODEL', 'ollama/embeddings') #default embeddings model is ollama/embeddings

db_host = os.getenv('SQL_SERVER_HOST')
db_port = os.getenv('SQL_SERVER_PORT')
db_user = os.getenv('AGENT_SQL_USER')
db_password = os.getenv('AGENT_SQL_PASSWORD')


print("FAISS_INDEX_PATH:", FAISS_INDEX_PATH)
print("EMBEDDINGS_MODEL:", EMBEDDINGS_MODEL)
vectorstore = FAISS.load_local(FAISS_INDEX_PATH, 
                               OllamaEmbeddings(model=EMBEDDINGS_MODEL),
                               allow_dangerous_deserialization=True) #load the faiss index from local storage
retriever = vectorstore.as_retriever(search_kwargs={"k": 3}) #create a retriever from the faiss index with k=3
print("Retriever created with k=3")


######################
## Core FDE AGENET Tools
#######################

@tool
def query_telemetry_data(query: str)->list:
    """
    Executes a SQL SELECT query against the FDE_VIEWS.VW_ACTIVE_FLEET view.
    Columns available:
    Timestamp, Latitude, Longitude, Current_Temperature_C, Cargo_Condition_Code,
    Risk_Classification, Delay_Probability, Port_Congestion_Level, Route_Risk_Index.
    Always write standard T-SQL queries.

    Example:
    SELECT Latitude, Longitude, Current_Temperature_C FROM FDE_VIEWS.VW_ACTIVE_FLEET limit 2;

    Latitude and Longitude are the GPS coordinates of the vehicle.
    Current_Temperature_C is the temperature of the vehicle.
    Cargo_Condition_Code is the condition of the cargo.
    Risk_Classification is the risk classification of the vehicle.
    Delay_Probability is the probability of delay of the vehicle.
    Port_Congestion_Level is the congestion level of the port.
    Route_Risk_Index is the risk index of the route.
    TIMESTAMP is the timestamp of the data.

    Example Output:
    COLUMNS: Timestamp, Latitude, Longitude, Current_Temperature_C, Cargo_Condition_Code, Risk_Classification, Delay_Probability, Port_Congestion_Level, Route_Risk_Index
    (2026-09-20 10:00:00, 33.77, -118.19, 20.0, 1, 0.5, 0.1, 0.2, 0.3)
    (2026-09-20 10:00:00, 33.77, -118.19, 20.0, 1, 0.5, 0.1, 0.2, 0.3)

    Example Error:
    SECURITY BLOCK: Only SELECT operations are authorized on this view.

    Example Error:
    Database Error: Invalid SQL query.


    """
    try:
        # Create a connection to the MYSQL database
        connection_string = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/FDE_VIEWS"
        engine = create_engine(connection_string)
        Session = sessionmaker(bind=engine)
        session = Session()

        # Execute the query
        result = session.execute(text(query))
        rows = result.fetchall()
        columns = list(result.keys())

        # Convert the result to a list of dictionaries
        data = [dict(zip(columns, row)) for row in rows]

        return data

    except Exception as e:
        print(f"Error querying telemetry data: {e}")
        return []



@tool
def fetch_corridor_condition(lattitude: float, longitude: float) -> str:
    """
    Fetches the corridor real time weather for a given latitude and longitude.
    Returns a string describing the corridor condition. Provides temerpature, wind speed, precipitation, and other relevant weather information.
    """
    try:
        # Example API endpoint (replace with actual endpoint)
        api_url = f"https://api.open-meteo.com/v1/forecast?latitude={lattitude}&longitude={longitude}"

       
        response = requests.get(api_url,timeout=10)
        response.raise_for_status()  # Raise an error for bad responses
        data = response.json()
        print(data)
        return data.get("elevation", "No condition data available.")
    except Exception as e:
        print(f"Error fetching corridor condition: {e}")
        return "Error fetching corridor condition."



@tool 
def search_compliance_sop(query: str) -> list:
    """
    Searches the SOP document for relevant information based on the query.
    Returns a list of relevant chunks from the SOP document. Document is indexed in FAISS vector store and retrieved using embeddings. The search is performed using the retriever created from the FAISS index.
    """
    try:
        # Use the retriever to search for relevant chunks
        results = retriever.invoke(query)
        results = sorted(results, key=lambda x: x.metadata.get('score', 0), reverse=True)  # Sort by score if available
        return [doc.page_content for doc in results]
    except Exception as e:
        print(f"Error searching compliance SOP: {e}")
        return []



import streamlit as st

@st.cache_resource(show_spinner=False)
def get_cached_ollama_embeddings(model_name: str):
    """
    Loads Ollama embeddings once and reuses the cached instance
    across Streamlit reruns.
    """

    print(f"Memory Seed: Loading Ollama model {model_name}")

    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(
        model=model_name
    )

if __name__ == "__main__":
    # Test the tools
    print("Testing query_telemetry_data tool...")
    test_query = "SELECT Latitude, Longitude, Current_Temperature_C FROM FDE_VIEWS.VW_ACTIVE_FLEET limit 2;"
    telemetry_data = query_telemetry_data.invoke({
    "query": test_query
})
    print("Telemetry Data:", telemetry_data)

    print("\nTesting fetch_corridor_condition tool...")
    test_latitude = 33.77
    test_longitude = -118.19
    corridor_condition = fetch_corridor_condition.invoke({
        "lattitude": test_latitude,
        "longitude": test_longitude
    })
    print("Corridor Condition:", corridor_condition)

    print("\nTesting search_compliance_sop tool...")
    test_sop_query = "What are the safety protocols for handling hazardous materials?"
    sop_results = search_compliance_sop.invoke({
        "query": test_sop_query
    })
    print("SOP Search Results:", sop_results)