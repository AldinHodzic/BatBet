"""create core tables

Revision ID: 4ac15eca8aca
Revises: 
Create Date: 2026-12-21 19:28:20.323934

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4ac15eca8aca'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("""
        CREATE TABLE players (
            id             BIGSERIAL PRIMARY KEY,
            username       TEXT NOT NULL UNIQUE,
            email          TEXT NOT NULL UNIQUE,
            password_hash  TEXT NOT NULL,
            role           TEXT NOT NULL DEFAULT 'player' CHECK (role IN ('player', 'admin')),
            is_active      BOOLEAN NOT NULL DEFAULT TRUE,
            created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
            last_login_at  TIMESTAMPTZ
        );

        CREATE TABLE wallets (
            id          BIGSERIAL PRIMARY KEY,
            player_id   BIGINT NOT NULL UNIQUE REFERENCES players(id),
            balance     BIGINT NOT NULL DEFAULT 0 CHECK (balance >= 0),
            currency    TEXT NOT NULL DEFAULT 'CREDITS',
            updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE TABLE bets (
            id               BIGSERIAL PRIMARY KEY,
            player_id        BIGINT NOT NULL REFERENCES players(id),
            game             TEXT NOT NULL CHECK (game IN ('dice', 'roulette', 'slots', 'blackjack', 'poker')),
            stake            BIGINT NOT NULL CHECK (stake > 0),
            payout           BIGINT CHECK (payout >= 0),
            status           TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'settled')),
            details          JSONB,
            idempotency_key  TEXT UNIQUE,
            created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
            settled_at       TIMESTAMPTZ
        );

        CREATE TABLE transactions (
            id             BIGSERIAL PRIMARY KEY,
            wallet_id      BIGINT NOT NULL REFERENCES wallets(id),
            bet_id         BIGINT REFERENCES bets(id),
            type           TEXT NOT NULL CHECK (type IN ('deposit', 'bet', 'payout', 'bonus', 'adjustment')),
            amount         BIGINT NOT NULL CHECK (amount <> 0),
            balance_after  BIGINT NOT NULL CHECK (balance_after >= 0),
            created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE TABLE game_states (
            id          BIGSERIAL PRIMARY KEY,
            bet_id      BIGINT NOT NULL UNIQUE REFERENCES bets(id),
            state       JSONB NOT NULL,
            updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
        );

        CREATE INDEX idx_bets_player_created ON bets (player_id, created_at DESC);
        CREATE INDEX idx_transactions_wallet_created ON transactions (wallet_id, created_at DESC);
    """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("""
        DROP TABLE IF EXISTS game_states, transactions, bets, wallets, players CASCADE;
    """)
