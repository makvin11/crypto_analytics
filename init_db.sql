-- ╔══════════════════════════════════════════════════════╗
-- ║  init_db.sql — Crypto Analytics (SQLite/PostgreSQL)  ║
-- ║  Практическая работа 2 — Мустафа                     ║
-- ╚══════════════════════════════════════════════════════╝

-- Таблица активов (криптовалют)
CREATE TABLE IF NOT EXISTS analytics_asset (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker  VARCHAR(10) UNIQUE NOT NULL,
    name    VARCHAR(50) NOT NULL
);

-- Таблица трейдеров (500 записей)
CREATE TABLE IF NOT EXISTS analytics_trader (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           VARCHAR(100) NOT NULL,
    email          VARCHAR(254) UNIQUE NOT NULL,
    country        VARCHAR(50) NOT NULL,
    registered_at  DATE NOT NULL,
    is_active      BOOLEAN NOT NULL DEFAULT 1,
    balance_usd    DECIMAL(15,2) NOT NULL DEFAULT 0
);

-- Таблица транзакций
CREATE TABLE IF NOT EXISTS analytics_transaction (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    trader_id    INTEGER REFERENCES analytics_trader(id) ON DELETE CASCADE,
    asset_id     INTEGER REFERENCES analytics_asset(id) ON DELETE CASCADE,
    dt           TIMESTAMP NOT NULL,
    tx_type      VARCHAR(10) NOT NULL CHECK(tx_type IN ('Buy','Sell')),
    close_price  DECIMAL(18,2) NOT NULL,
    volume       DECIMAL(20,2) NOT NULL,
    daily_change DECIMAL(10,2) NOT NULL,
    tx_count     INTEGER NOT NULL DEFAULT 0,
    status       VARCHAR(20) NOT NULL CHECK(status IN ('Success','Pending','Failed'))
);

-- Индексы для ускорения запросов
CREATE INDEX IF NOT EXISTS idx_tx_dt       ON analytics_transaction(dt);
CREATE INDEX IF NOT EXISTS idx_tx_asset    ON analytics_transaction(asset_id);
CREATE INDEX IF NOT EXISTS idx_tx_trader   ON analytics_transaction(trader_id);
CREATE INDEX IF NOT EXISTS idx_tx_status   ON analytics_transaction(status);

-- Начальные данные: активы
INSERT OR IGNORE INTO analytics_asset (ticker, name) VALUES
  ('BTC',  'Bitcoin'),
  ('ETH',  'Ethereum'),
  ('SOL',  'Solana'),
  ('ADA',  'Cardano'),
  ('DOGE', 'Dogecoin');
