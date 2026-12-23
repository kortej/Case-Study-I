import os

from tinydb import TinyDB
from tinydb.storages import JSONStorage
from tinydb_serialization import SerializationMiddleware
from tinydb_serialization.serializers import DateTimeSerializer, DateSerializer


# Serializer für Datumswerte, da JSON kein Datum kennt
serializer = SerializationMiddleware(JSONStorage)
serializer.register_serializer(DateTimeSerializer(), 'TinyDateTime')
serializer.register_serializer(DateSerializer(), 'TinyDate')


class DatabaseConnector:
    # Singleton: Es gibt nur ein Objekt dieser Klasse und damit nur eine Datenbankverbindung
    __instance = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            # Pfad relativ zu dieser Datei, damit es egal ist, von wo das Programm gestartet wird
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.json')
            cls.__instance.db = TinyDB(path, storage=serializer, encoding="utf-8")
        return cls.__instance

    def get_table(self, table_name: str):
        return self.db.table(table_name)
