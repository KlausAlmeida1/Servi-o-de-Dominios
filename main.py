from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import boto3
from botocore.exceptions import ClientError
import os

app = FastAPI()

# Configuração do DynamoDB Local
# A variável de ambiente DYNAMODB_URL será injetada pelo Docker
dynamodb_url = os.getenv("DYNAMODB_URL", "http://localhost:8000")
dynamodb = boto3.resource(
    "dynamodb", 
    endpoint_url=dynamodb_url,
    region_name="us-east-1",
    aws_access_key_id="dummy",     # DynamoDB Local aceita qualquer coisa
    aws_secret_access_key="dummy"
)
TABLE_NAME = "Domains"

# Modelo de Dados (Pydantic)
class Domain(BaseModel):
    id: str = Field(..., min_length=4, max_length=4, description="ID de 4 caracteres ex: logi")
    name: str
    budget: int

# Função para criar a tabela se não existir (Startup)
@app.on_event("startup")
def startup_db():
    try:
        table = dynamodb.create_table(
            TableName=TABLE_NAME,
            KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[{'AttributeName': 'id', 'AttributeType': 'S'}],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        print("Tabela criada com sucesso!")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("Tabela já existe.")
        else:
            raise e

# --- ENDPOINTS ---

@app.get("/domain")
def list_domains():
    table = dynamodb.Table(TABLE_NAME)
    response = table.scan()
    return response.get('Items', [])

@app.get("/domain/{domain_id}")
def get_domain(domain_id: str):
    table = dynamodb.Table(TABLE_NAME)
    response = table.get_item(Key={'id': domain_id})
    if 'Item' not in response:
        raise HTTPException(status_code=404, detail="Dominio não encontrado")
    return response['Item']

@app.post("/domain")
def create_domain(domain: Domain):
    table = dynamodb.Table(TABLE_NAME)
    # Verifica se já existe para não sobrescrever sem querer
    existing = table.get_item(Key={'id': domain.id})
    if 'Item' in existing:
        raise HTTPException(status_code=400, detail="ID já existe")
    
    table.put_item(Item=domain.dict())
    return domain

@app.patch("/domain/{domain_id}/budget/{budget}")
def update_budget(domain_id: str, budget: int):
    table = dynamodb.Table(TABLE_NAME)
    try:
        response = table.update_item(
            Key={'id': domain_id},
            UpdateExpression="set budget = :b",
            ExpressionAttributeValues={':b': budget},
            ConditionExpression="attribute_exists(id)", # Garante que o ID existe antes de atualizar
            ReturnValues="UPDATED_NEW"
        )
        return {"id": domain_id, "updated_budget": budget}
    except ClientError as e:
        if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
             raise HTTPException(status_code=404, detail="Dominio não encontrado")
        raise e