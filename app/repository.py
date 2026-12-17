"""Persistencia en memoria y acceso a MongoDB para mesas y reservas."""

from copy import deepcopy
from datetime import datetime
from typing import Any

from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError


class MemoryStore:
    persistencia = "memoria"

    def __init__(self):
        self.mesas = MesaMemoryRepository()
        self.reservas = ReservaMemoryRepository()
        self.client = None

    def ping(self) -> None:
        return None

    def close(self) -> None:
        return None


class MongoStore:
    def __init__(
        self,
        client: MongoClient,
        database: str,
        mesa_collection: str,
        reserva_collection: str,
        persistencia: str = "mongodb",
    ):
        self.client = client
        self.persistencia = persistencia
        self.mesas = MesaMongoRepository(client, database, mesa_collection)
        self.reservas = ReservaMongoRepository(client, database, reserva_collection)

    def ping(self) -> None:
        self.client.admin.command("ping")

    def close(self) -> None:
        self.client.close()


class MesaMemoryRepository:
    def __init__(self):
        self.items: dict[int, dict[str, Any]] = {}

    def insert(self, mesa: dict[str, Any]) -> dict[str, Any]:
        if mesa["numero"] in self.items:
            raise DuplicateKeyError("numero duplicado")
        self.items[mesa["numero"]] = deepcopy(mesa)
        return deepcopy(self.items[mesa["numero"]])

    def list_all(self) -> list[dict[str, Any]]:
        return [deepcopy(self.items[numero]) for numero in sorted(self.items)]

    def get(self, numero: int) -> dict[str, Any] | None:
        mesa = self.items.get(numero)
        return deepcopy(mesa) if mesa else None

    def update(self, numero: int, cambios: dict[str, Any]) -> dict[str, Any] | None:
        mesa = self.items.get(numero)
        if mesa is None:
            return None
        mesa.update(deepcopy(cambios))
        return deepcopy(mesa)

    def delete(self, numero: int) -> bool:
        return self.items.pop(numero, None) is not None


class ReservaMemoryRepository:
    def __init__(self):
        self.items: dict[str, dict[str, Any]] = {}

    def insert(self, reserva: dict[str, Any]) -> dict[str, Any]:
        self.items[reserva["id"]] = deepcopy(reserva)
        return deepcopy(self.items[reserva["id"]])

    def list_all(self) -> list[dict[str, Any]]:
        return [
            deepcopy(item)
            for item in sorted(self.items.values(), key=lambda item: (item["inicio"], item["id"]))
        ]

    def get(self, reserva_id: str) -> dict[str, Any] | None:
        reserva = self.items.get(reserva_id)
        return deepcopy(reserva) if reserva else None

    def list_by_mesa(self, numero_mesa: int) -> list[dict[str, Any]]:
        return [item for item in self.list_all() if item["numero_mesa"] == numero_mesa]

    def has_overlap(
        self,
        numero_mesa: int,
        inicio: datetime,
        fin: datetime,
        exclude_id: str | None = None,
    ) -> bool:
        for item in self.items.values():
            if exclude_id is not None and item["id"] == exclude_id:
                continue
            if item["numero_mesa"] != numero_mesa:
                continue
            if item["inicio"] < fin and item["fin"] > inicio:
                return True
        return False

    def replace(self, reserva_id: str, reserva: dict[str, Any]) -> dict[str, Any] | None:
        if reserva_id not in self.items:
            return None
        guardada = {**deepcopy(reserva), "id": reserva_id}
        self.items[reserva_id] = guardada
        return deepcopy(guardada)

    def delete(self, reserva_id: str) -> bool:
        return self.items.pop(reserva_id, None) is not None


class MesaMongoRepository:
    def __init__(self, client: MongoClient, database: str, collection: str):
        self.client = client
        self.collection = client[database][collection]
        self.collection.create_index("numero", unique=True)

    def insert(self, mesa: dict[str, Any]) -> dict[str, Any]:
        document = {
            "_id": mesa["numero"],
            "numero": mesa["numero"],
            "nombre": mesa["nombre"],
            "capacidad": mesa["capacidad"],
            "fecha_creada": mesa["fecha_creada"],
        }
        self.collection.insert_one(document)
        return self.get(mesa["numero"])

    def list_all(self) -> list[dict[str, Any]]:
        return [self._to_public(document) for document in self.collection.find().sort("numero", 1)]

    def get(self, numero: int) -> dict[str, Any] | None:
        document = self.collection.find_one({"numero": numero})
        return self._to_public(document) if document else None

    def update(self, numero: int, cambios: dict[str, Any]) -> dict[str, Any] | None:
        result = self.collection.find_one_and_update(
            {"numero": numero},
            {"$set": cambios},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_public(result) if result else None

    def delete(self, numero: int) -> bool:
        return self.collection.delete_one({"numero": numero}).deleted_count == 1

    @staticmethod
    def _to_public(document: dict[str, Any]) -> dict[str, Any]:
        return {
            "numero": document["numero"],
            "nombre": document.get("nombre") or f"Mesa {document['numero']}",
            "capacidad": document["capacidad"],
            "fecha_creada": document["fecha_creada"],
        }


class ReservaMongoRepository:
    def __init__(self, client: MongoClient, database: str, collection: str):
        self.client = client
        self.collection = client[database][collection]

    def insert(self, reserva: dict[str, Any]) -> dict[str, Any]:
        document = {**reserva, "_id": reserva["id"]}
        del document["id"]
        self.collection.insert_one(document)
        return self.get(reserva["id"])

    def list_all(self) -> list[dict[str, Any]]:
        return [self._to_public(document) for document in self.collection.find().sort("inicio", 1)]

    def get(self, reserva_id: str) -> dict[str, Any] | None:
        document = self.collection.find_one({"_id": reserva_id})
        return self._to_public(document) if document else None

    def list_by_mesa(self, numero_mesa: int) -> list[dict[str, Any]]:
        return [
            self._to_public(document)
            for document in self.collection.find({"numero_mesa": numero_mesa}).sort("inicio", 1)
        ]

    def has_overlap(
        self,
        numero_mesa: int,
        inicio: datetime,
        fin: datetime,
        exclude_id: str | None = None,
    ) -> bool:
        query: dict[str, Any] = {
            "numero_mesa": numero_mesa,
            "inicio": {"$lt": fin},
            "fin": {"$gt": inicio},
        }
        if exclude_id is not None:
            query["_id"] = {"$ne": exclude_id}
        return self.collection.find_one(query, {"_id": 1}) is not None

    def replace(self, reserva_id: str, reserva: dict[str, Any]) -> dict[str, Any] | None:
        document = {**reserva, "_id": reserva_id}
        result = self.collection.replace_one({"_id": reserva_id}, document)
        if result.matched_count == 0:
            return None
        return self.get(reserva_id)

    def delete(self, reserva_id: str) -> bool:
        return self.collection.delete_one({"_id": reserva_id}).deleted_count == 1

    @staticmethod
    def _to_public(document: dict[str, Any]) -> dict[str, Any]:
        return {"id": document["_id"], **{key: value for key, value in document.items() if key != "_id"}}
