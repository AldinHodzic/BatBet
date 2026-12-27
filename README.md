# BatBet

Start of a great journey, join now and get 200 free spins

## Docker

To start using BatBet:

```bash
# Clone the repository:
git clone https://github.com/AldinHodzic/BatBet.git

# Move inside the folder:
cd BatBet

# Start the app:
docker compose up --build
```

Now it is available at [http://localhost:8000](http://localhost:8000).

## Database

- `database.py`: engine, `SessionLocal`, `Base` and `get_db()`
- `models.py`: one class per table (`Player`, `Wallet`, `Bet`, `Transaction`, `GameState`)
- `migrations/`: Alembic migrations, the only place where tables are created or changed

Create the tables (first start, or after pulling a new migration):

```bash
docker compose exec batbet alembic upgrade head
```

### Use the database in a route

Use a normal `def` route, because the session is synchronous:

```python
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Player

@app.get("/players/count")
def count_players(db: Session = Depends(get_db)):
    return {"count": len(db.scalars(select(Player.id)).all())}
```

`get_db()` closes the session for you. Call `db.commit()` yourself after a write.

### Change a table

1. Edit the class in `models.py`.
2. Generate a migration: `docker compose exec batbet alembic revision --autogenerate -m "describe the change"`
3. Read the new file in `migrations/versions/` and fix it if needed. Alembic does not detect `CHECK` constraint changes, so add those by hand.
4. Apply it: `docker compose exec batbet alembic upgrade head`
5. Check that nothing is left: `docker compose exec batbet alembic check`
