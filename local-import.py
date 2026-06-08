import os
from pymongo import MongoClient
from bson import json_util

# client = MongoClient("mongodb://localhost:27017/")
client = MongoClient("mongodb://ec2-13-48-249-184.eu-north-1.compute.amazonaws.com:27017/")

folder_path = r"D:\mongo export\data"

DATABASE_PREFIXES = [
    "Dyno_Db",
    "new_files_dd",
    "original_db"
]

for filename in os.listdir(folder_path):

    if not filename.endswith(".json"):
        continue

    if "README" in filename.upper():
        continue

    base_name = os.path.splitext(filename)[0]

    db_name = None
    collection_name = None

    for prefix in DATABASE_PREFIXES:

        if base_name.startswith(prefix + "_"):
            db_name = prefix
            collection_name = base_name[len(prefix) + 1:]
            break

        elif base_name == prefix:
            db_name = prefix
            collection_name = prefix
            break

    if not db_name:
        print(f"Skipping: {filename}")
        continue

    print(f"DB: {db_name} | Collection: {collection_name}")

    try:
        with open(os.path.join(folder_path, filename), "r", encoding="utf-8") as f:
            data = json_util.loads(f.read())

        collection = client[db_name][collection_name]

        # Optional: clear existing records
        # collection.delete_many({})

        if isinstance(data, list):
            if data:
                collection.insert_many(data, ordered=False)
        else:
            collection.insert_one(data)

        print("✓ Imported")

    except Exception as e:
        print(f"✗ Error in {filename}")
        print(e)

print("Import completed.")