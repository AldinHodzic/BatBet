"""Preveri, ali lahko modeli pišejo v bazo in berejo iz nje.

Zagon: docker compose exec batbet python -m scripts.check_models
Vse se razveljavi, zato v bazi ne ostanejo testni podatki.
"""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models import Player, Wallet

USERNAME = "check_models_test"


def new_player(email: str) -> Player:
    return Player(username=USERNAME, email=email, password_hash="not-a-real-hash")


with SessionLocal() as db:
    # 1. Pisanje: flush() pošlje INSERT, vendar ga ne shrani trajno.
    player = new_player("check1@example.com")
    db.add(player)
    db.flush()
    db.add(Wallet(player_id=player.id))
    db.flush()
    print("OK  inserted player and wallet")

    # 2. Branje: pozabi objekte v Pythonu in naloži vrstice iz baze.
    db.expire_all()
    wallet = db.scalars(
        select(Wallet).join(Player, Player.id == Wallet.player_id).where(Player.username == USERNAME)
    ).one()
    assert wallet.balance == 0 and wallet.currency == "CREDITS"
    print("OK  read them back, database filled in balance and currency")

    # 3. Drugi igralec z istim uporabniškim imenom mora biti zavrnjen.
    db.add(new_player("check2@example.com"))
    try:
        db.flush()
    except IntegrityError:
        print("OK  duplicate username rejected")
    else:
        raise SystemExit("FAIL  duplicate username was accepted")
    finally:
        db.rollback()

    # 4. Za testom ne ostane nič.
    assert db.scalar(select(Player).where(Player.username == USERNAME)) is None
    print("OK  test data removed")
