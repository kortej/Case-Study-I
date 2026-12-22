from abc import ABC, abstractmethod

from tinydb import Query
from database_connector import DatabaseConnector


class Serializable(ABC):
    # Name der Tabelle, wird in jeder Unterklasse gesetzt
    table_name = ""

    def __init__(self, id):
        self.id = id

    @abstractmethod
    def to_dict(self) -> dict:
        pass

    @classmethod
    @abstractmethod
    def from_dict(cls, data: dict):
        pass

    @classmethod
    def get_table(cls):
        return DatabaseConnector().get_table(cls.table_name)

    def store_data(self):
        # aktualisieren, wenn die id schon existiert, sonst neu einfügen
        self.get_table().upsert(self.to_dict(), Query().id == self.id)

    def delete(self):
        self.get_table().remove(Query().id == self.id)

    @classmethod
    def find_all(cls) -> list:
        return [cls.from_dict(data) for data in cls.get_table().all()]

    @classmethod
    def find_by_attribute(cls, by_attribute: str, attribute_value) -> list:
        result = cls.get_table().search(Query()[by_attribute] == attribute_value)
        return [cls.from_dict(data) for data in result]

    @classmethod
    def find_by_id(cls, id):
        # gibt das Objekt zurück oder None
        result = cls.find_by_attribute("id", id)
        if len(result) > 0:
            return result[0]
        return None
