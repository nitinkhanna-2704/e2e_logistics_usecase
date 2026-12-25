1. Install Floci if not installed
iwr https://floci.io/install.ps1 | iex

2. Start floci by floci start (aws) or floci az start or floci gcp start
Check status using floci az status

3. Run MySQL Flexible Server using below powershell commands
$body = @{
    location = "eastus"
    properties = @{
        administratorLogin = "mysqladmin"
        administratorLoginPassword = "Str0ng!Passw0rd"
        version = "8.0"
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
    -Method Put `
    -Uri "http://localhost:4577/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/my-rg/providers/Microsoft.DBforMySQL/flexibleServers/my-server?api-version=2023-06-30" `
    -ContentType "application/json" `
    -Body $body


4. Get conn details by 
Invoke-RestMethod `
    -Uri "http://localhost:4577/devstoreaccount1-mysql/flexibleServers/my-server/connect"


It will give something like 

server  : my-server
host    : floci-az-mysql-my-server
port    : 3306
jdbcUrl : jdbc:mysql://floci-az-mysql-my-server:3306/floci?user=mysqladmin&password=Str0ng!Passw0rd&useSSL=false&allowP
          ublicKeyRetrieval=true
uri     : mysql://mysqladmin:Str0ng!Passw0rd@floci-az-mysql-my-server:3306/floci
mysql   : mysql -h floci-az-mysql-my-server -P 3306 -u mysqladmin -pStr0ng!Passw0rd floci
dotNet  : Server=floci-az-mysql-my-server;Port=3306;Database=floci;Uid=mysqladmin;Pwd=Str0ng!Passw0rd;SslMode=none;



docker inspect floci-az-mysql-my-server
-- get real hostname and port




Agentic Workflow:

How can we make a secure workflow such that no agent deletes the data or insert random data.
agent -> unnecessary actions
       ? databases can have multiple users and each user can has multiple levels of access
       ? for agents that should have only read or read+update access, give only those accesses

We have 2 different data sources : 1. RDBMS with data : connect with mcp based tools. (how many tools to make? ) . OR text2SQL
2. SOP in policy.  RAG, modification or deletion property


SOP Ingestion 
1. API from olllama and which VDB to use
2. Currently using FAISS

