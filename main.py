from pymongo import MongoClient
import json
from bson import ObjectId, Binary, json_util
from datetime import datetime
import base64

def json_converter(obj):
    if isinstance(obj, ObjectId):
        return str(obj)  
    elif isinstance(obj, datetime):
        return obj.isoformat()  
    elif isinstance(obj, Binary):
        return base64.b64encode(obj).decode('utf-8')  
    raise TypeError(f"Type {obj.__class__.__name__} not serializable")

live_client = MongoClient("mongodb://ec2-13-48-249-184.eu-north-1.compute.amazonaws.com:27017/")
live_databases = live_client.list_database_names()

for db_name in live_databases:
    live_db = live_client[db_name]
    collections = live_db.list_collection_names()
    
    for collection_name in collections:
        live_collection = live_db[collection_name]
        data = list(live_collection.find())    
        
        file_name = f"./data/{db_name}_{collection_name}.json"
        with open(file_name, "w") as file:
            file.write(json_util.dumps(data))
        
        print(f"Exported {collection_name} from {db_name} to {file_name}")

local_client = MongoClient("mongodb://localhost:27017")

for db_name in live_databases:
    local_db = local_client[db_name]
    collections = live_client[db_name].list_collection_names()

    for collection_name in collections:
        file_name = f"./data/{db_name}_{collection_name}.json"
        
        with open(file_name, "r") as file:
            data = json_util.loads(file.read())

        local_collection = local_db[collection_name]
        for document in data:
            try:
                local_collection.replace_one({'_id': document['_id']}, document, upsert=True)
            except Exception as e:
                print(f"Error processing document with _id {document['_id']}: {e}")
        
        print(f"Imported {collection_name} into {db_name} locally")