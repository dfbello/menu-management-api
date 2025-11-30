from pymongo import MongoClient
import config

client = MongoClient(config.MONGO_URI)
db = client[config.MONGO_DB_NAME]
menus_collection = db[config.MONGO_COLLECTION]

