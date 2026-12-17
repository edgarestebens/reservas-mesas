"""Pruebas HTTP locales: persistencia inyectada, sin Atlas ni .env."""
from datetime import datetime


def test_listar_vacio_y_crear_mesa(client, mesa_body):
    assert client.get("/mesas").status_code == 200
    assert client.get("/mesas").json() == []

    created = client.post("/mesas", json=mesa_body)
    assert created.status_code == 201
    saved = created.json()
    assert saved["numero"] == mesa_body["numero"]
    assert saved["nombre"] == mesa_body["nombre"]
    assert saved["capacidad"] == mesa_body["capacidad"]
    assert "fecha_creada" in saved
    assert saved["fecha_creada"].endswith("Z") or "+00:00" in saved["fecha_creada"]
    datetime.fromisoformat(saved["fecha_creada"].replace("Z", "+00:00"))
    assert client.get("/mesas").json() == [saved]


def test_rechaza_nombre_vacio_sin_guardar(client, mesa_body):
    payload = {**mesa_body, "nombre": " "}
    assert client.post("/mesas", json=payload).status_code == 422
    assert client.get("/mesas").json() == []


def test_rechaza_numero_duplicado(client, mesa_body):
    first = client.post("/mesas", json=mesa_body)
    assert first.status_code == 201
    conflict = client.post("/mesas", json={"numero": 4, "nombre": "Salón", "capacidad": 6})
    assert conflict.status_code == 409
    assert client.get("/mesas").json() == [first.json()]


def test_crud_mesa(client, mesa_body):
    created = client.post("/mesas", json=mesa_body).json()
    assert client.get("/mesas/4").json() == created
    assert client.get("/mesas/99").status_code == 404

    updated = client.put("/mesas/4", json={"nombre": "Ventana", "capacidad": 8})
    assert updated.status_code == 200
    saved = updated.json()
    assert saved["numero"] == 4
    assert saved["nombre"] == "Ventana"
    assert saved["capacidad"] == 8
    assert saved["fecha_creada"] == created["fecha_creada"]

    assert client.delete("/mesas/4").status_code == 204
    assert client.get("/mesas/4").status_code == 404
    assert client.delete("/mesas/4").status_code == 404


def test_reserva_valida_se_guarda(client, mesa_body, reserva_body):
    assert client.post("/mesas", json=mesa_body).status_code == 201
    created = client.post("/reservas", json=reserva_body)
    assert created.status_code == 201
    saved = created.json()
    assert saved["numero_mesa"] == 4
    assert saved["cliente"] == "Ana Ruiz"
    assert saved["comensales"] == 4
    assert "id" in saved
    assert saved["inicio"].endswith("Z") or "+00:00" in saved["inicio"]
    assert client.get("/reservas").json() == [saved]
    assert client.get(f"/reservas/{saved['id']}").json() == saved


def test_cruce_se_rechaza_y_conserva_estado(client, mesa_body, reserva_body, reserva_cruce):
    assert client.post("/mesas", json=mesa_body).status_code == 201
    primera = client.post("/reservas", json=reserva_body)
    assert primera.status_code == 201

    conflict = client.post("/reservas", json=reserva_cruce)
    assert conflict.status_code == 409
    assert client.get("/reservas").json() == [primera.json()]


def test_capacidad_excedida_se_rechaza_sin_guardar(client, mesa_body, reserva_capacidad):
    assert client.post("/mesas", json=mesa_body).status_code == 201
    rechazo = client.post("/reservas", json=reserva_capacidad)
    assert rechazo.status_code == 422
    assert client.get("/reservas").json() == []


def test_reserva_en_mesa_inexistente_es_404(client, reserva_body):
    rechazo = client.post("/reservas", json=reserva_body)
    assert rechazo.status_code == 404
    assert client.get("/reservas").json() == []


def test_reserva_contigua_se_acepta(client, mesa_body, reserva_body, reserva_contigua):
    assert client.post("/mesas", json=mesa_body).status_code == 201
    assert client.post("/reservas", json=reserva_body).status_code == 201
    segunda = client.post("/reservas", json=reserva_contigua)
    assert segunda.status_code == 201
    assert len(client.get("/reservas").json()) == 2


def test_crud_reserva_y_actualizacion_sin_cruce_propio(client, mesa_body, reserva_body):
    assert client.post("/mesas", json=mesa_body).status_code == 201
    created = client.post("/reservas", json=reserva_body).json()
    reserva_id = created["id"]

    updated = client.put(
        f"/reservas/{reserva_id}",
        json={**reserva_body, "cliente": "Luis Mora", "comensales": 2},
    )
    assert updated.status_code == 200
    saved = updated.json()
    assert saved["id"] == reserva_id
    assert saved["cliente"] == "Luis Mora"
    assert saved["comensales"] == 2

    assert client.delete(f"/reservas/{reserva_id}").status_code == 204
    assert client.get(f"/reservas/{reserva_id}").status_code == 404
    assert client.delete(f"/reservas/{reserva_id}").status_code == 404


def test_no_borra_mesa_con_reservas(client, mesa_body, reserva_body):
    created = client.post("/mesas", json=mesa_body).json()
    reserva = client.post("/reservas", json=reserva_body).json()

    assert client.delete("/mesas/4").status_code == 409
    assert client.get("/mesas/4").json() == created
    assert client.get("/reservas").json() == [reserva]


def test_capacidad_menor_que_reserva_existente_no_cambia_mesa(client, mesa_body, reserva_body):
    created = client.post("/mesas", json=mesa_body).json()
    assert client.post("/reservas", json=reserva_body).status_code == 201

    rechazo = client.put("/mesas/4", json={"nombre": "Terraza", "capacidad": 2})
    assert rechazo.status_code == 422
    assert client.get("/mesas/4").json() == created


def test_openapi_expone_mesas_y_reservas_sin_acceso(client):
    spec = client.get("/openapi.json").json()
    assert "/mesas" in spec["paths"]
    assert "/mesas/{numero}" in spec["paths"]
    assert "/reservas" in spec["paths"]
    assert "/reservas/{reserva_id}" in spec["paths"]
    assert "/health" not in spec["paths"]
    assert "/token" not in spec["paths"]
    assert "/me" not in spec["paths"]
    assert client.get("/docs").status_code == 200
