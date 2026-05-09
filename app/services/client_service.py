from app.db.models.client import Client
from app.core.exceptions import AppException


def create_client(db, payload):
    if db.query(Client).filter_by(client_code=payload.client_code).first():
        raise AppException("Client already exists")

    obj = Client(**payload.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_all_clients(db):
    return db.query(Client).filter(Client.is_active == True).all()


def get_client_by_id(db, id):
    obj = db.query(Client).filter(Client.id == id).first()
    if not obj:
        raise AppException("Client not found")
    return obj


def update_client(db, id, payload):
    obj = get_client_by_id(db, id)

    if not obj.is_active:
        raise AppException("Cannot update inactive client")

    update_data = payload.dict(exclude_unset=True)

    if "client_code" in update_data:
        existing = db.query(Client).filter(
            Client.client_code == update_data["client_code"],
            Client.id != id
        ).first()

        if existing:
            raise AppException("Client code already exists")

    for k, v in update_data.items():
        setattr(obj, k, v)

    db.commit()
    db.refresh(obj)

    return obj


def soft_delete_client(db, id: int):
    obj = db.query(Client).filter(Client.id == id).first()

    if not obj:
        raise AppException("Client not found")

    if not obj.is_active:
        raise AppException("Client already inactive")

    obj.is_active = False

    db.commit()
    db.refresh(obj)

    return obj