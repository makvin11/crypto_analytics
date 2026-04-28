-- ╔══════════════════════════════════════════════════════════════════╗
-- ║  queries.sql — 30 SQL запросов по криптовалютной аналитике      ║
-- ║  Практическая работа 2 | Мустафа                                ║
-- ╚══════════════════════════════════════════════════════════════════╝

-- ═══════════════════════════════════════════════
-- БЛОК 1: Простые SELECT с WHERE (5 запросов)
-- ═══════════════════════════════════════════════

-- 1. Все транзакции по Bitcoin
SELECT t.*, a.ticker FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
WHERE a.ticker = 'BTC';

-- 2. Транзакции где цена закрытия выше $30,000
SELECT dt, close_price, status
FROM analytics_transaction
WHERE close_price > 30000
ORDER BY close_price DESC;

-- 3. Все активные трейдеры из Казахстана
SELECT name, email, balance_usd
FROM analytics_trader
WHERE country = 'Kazakhstan' AND is_active = 1;

-- 4. Транзакции со статусом Failed (потенциальный fraud)
SELECT t.dt, tr.name, a.ticker, t.close_price, t.volume
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
JOIN analytics_asset a ON t.asset_id = a.id
WHERE t.status = 'Failed'
ORDER BY t.dt DESC;

-- 5. Трейдеры с балансом выше $100,000
SELECT name, country, balance_usd
FROM analytics_trader
WHERE balance_usd > 100000
ORDER BY balance_usd DESC;

-- ═══════════════════════════════════════════════
-- БЛОК 2: Агрегации GROUP BY с HAVING (5 запросов)
-- ═══════════════════════════════════════════════

-- 6. Средняя цена закрытия по каждому активу
SELECT a.ticker, a.name,
       ROUND(AVG(t.close_price), 2) AS avg_price,
       ROUND(MIN(t.close_price), 2) AS min_price,
       ROUND(MAX(t.close_price), 2) AS max_price
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
GROUP BY a.ticker, a.name;

-- 7. Суммарный объём торгов по активам, где объём > 2 млрд
SELECT a.ticker, ROUND(SUM(t.volume), 0) AS total_volume
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
GROUP BY a.ticker
HAVING SUM(t.volume) > 2000000000;

-- 8. Количество сделок по статусам и типу (Buy/Sell)
SELECT status, tx_type, COUNT(*) AS cnt
FROM analytics_transaction
GROUP BY status, tx_type
ORDER BY cnt DESC;

-- 9. Страны трейдеров с суммарным балансом > $500,000
SELECT country, COUNT(*) AS traders_count,
       ROUND(SUM(balance_usd), 2) AS total_balance
FROM analytics_trader
GROUP BY country
HAVING SUM(balance_usd) > 500000
ORDER BY total_balance DESC;

-- 10. Активы с волатильностью (avg abs daily_change) > 2%
SELECT a.ticker,
       ROUND(AVG(ABS(t.daily_change)), 4) AS avg_volatility
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
GROUP BY a.ticker
HAVING AVG(ABS(t.daily_change)) > 2;

-- ═══════════════════════════════════════════════
-- БЛОК 3: Многотабличные JOIN (10 запросов)
-- ═══════════════════════════════════════════════

-- 11. Полный профиль каждой транзакции (трейдер + актив)
SELECT tr.name AS trader, a.ticker, t.dt, t.tx_type,
       t.close_price, t.volume, t.status
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
JOIN analytics_asset a ON t.asset_id = a.id
ORDER BY t.dt DESC
LIMIT 20;

-- 12. Топ-10 трейдеров по суммарному объёму
SELECT tr.name, tr.country,
       ROUND(SUM(t.volume), 0) AS total_volume,
       COUNT(t.id) AS num_trades
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
GROUP BY tr.name, tr.country
ORDER BY total_volume DESC
LIMIT 10;

-- 13. Трейдеры, которые НЕ совершали сделок (LEFT JOIN)
SELECT tr.name, tr.email, tr.country
FROM analytics_trader tr
LEFT JOIN analytics_transaction t ON tr.id = t.trader_id
WHERE t.id IS NULL;

-- 14. Средняя цена Ethereum за каждый месяц
SELECT STRFTIME('%Y-%m', t.dt) AS month,
       ROUND(AVG(t.close_price), 2) AS avg_eth_price
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
WHERE a.ticker = 'ETH'
GROUP BY month
ORDER BY month;

-- 15. Все сделки типа Buy с прибылью (daily_change > 0)
SELECT tr.name, a.ticker, t.close_price, t.daily_change
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
JOIN analytics_asset a ON t.asset_id = a.id
WHERE t.tx_type = 'Buy' AND t.daily_change > 0
ORDER BY t.daily_change DESC
LIMIT 15;

-- 16. Количество уникальных трейдеров по каждому активу
SELECT a.name, COUNT(DISTINCT t.trader_id) AS unique_traders
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
GROUP BY a.name;

-- 17. Сделки трейдеров из США с объёмом > $10M
SELECT tr.name, t.dt, a.ticker, t.volume
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
JOIN analytics_asset a ON t.asset_id = a.id
WHERE tr.country = 'USA' AND t.volume > 10000000
ORDER BY t.volume DESC;

-- 18. Общий объём и среднее кол-во транзакций по стране трейдера
SELECT tr.country,
       ROUND(SUM(t.volume), 0) AS total_vol,
       ROUND(AVG(t.tx_count), 1) AS avg_tx_count
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
GROUP BY tr.country
ORDER BY total_vol DESC;

-- 19. Максимальная сделка по каждому активу с именем трейдера
SELECT a.ticker, tr.name AS top_trader,
       t.volume AS max_volume, t.dt
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
JOIN analytics_asset a ON t.asset_id = a.id
WHERE t.volume = (
    SELECT MAX(t2.volume) FROM analytics_transaction t2
    WHERE t2.asset_id = t.asset_id
);

-- 20. Процент успешных сделок по стране
SELECT tr.country,
       COUNT(*) AS total,
       SUM(CASE WHEN t.status = 'Success' THEN 1 ELSE 0 END) AS success_cnt,
       ROUND(100.0 * SUM(CASE WHEN t.status='Success' THEN 1 ELSE 0 END) / COUNT(*), 1) AS success_pct
FROM analytics_transaction t
JOIN analytics_trader tr ON t.trader_id = tr.id
GROUP BY tr.country
ORDER BY success_pct DESC;

-- ═══════════════════════════════════════════════
-- БЛОК 4: Оконные функции OVER(PARTITION BY) (5 запросов)
-- ═══════════════════════════════════════════════

-- 21. Ранжирование цен от максимума к минимуму внутри каждого актива
SELECT a.ticker, t.dt, t.close_price,
       RANK() OVER(PARTITION BY t.asset_id ORDER BY t.close_price DESC) AS price_rank
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id;

-- 22. Накопительный объём торгов для BTC (Running Total)
SELECT t.dt, t.volume,
       SUM(t.volume) OVER(ORDER BY t.dt ROWS UNBOUNDED PRECEDING) AS cumulative_vol
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
WHERE a.ticker = 'BTC'
ORDER BY t.dt;

-- 23. Разница цены с предыдущей записью (LAG) по активу
SELECT a.ticker, t.dt, t.close_price,
       t.close_price - LAG(t.close_price) OVER(
           PARTITION BY t.asset_id ORDER BY t.dt
       ) AS price_diff
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id;

-- 24. Скользящее среднее цены за 5 записей (SMA-5) по каждому активу
SELECT a.ticker, t.dt, t.close_price,
       ROUND(AVG(t.close_price) OVER(
           PARTITION BY t.asset_id
           ORDER BY t.dt
           ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
       ), 2) AS sma_5
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id;

-- 25. Доля объёма каждой сделки в общем объёме по активу (%)
SELECT a.ticker, t.dt, t.volume,
       ROUND(100.0 * t.volume / SUM(t.volume) OVER(PARTITION BY t.asset_id), 4) AS vol_share_pct
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
ORDER BY vol_share_pct DESC
LIMIT 20;

-- ═══════════════════════════════════════════════
-- БЛОК 5: Подзапросы и CTE (5 запросов)
-- ═══════════════════════════════════════════════

-- 26. Транзакции с ценой выше средней по всей базе
SELECT a.ticker, t.dt, t.close_price
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
WHERE t.close_price > (SELECT AVG(close_price) FROM analytics_transaction)
ORDER BY t.close_price DESC;

-- 27. CTE: дни с ростом более 4% (Green Days)
WITH green_days AS (
    SELECT t.*, a.ticker
    FROM analytics_transaction t
    JOIN analytics_asset a ON t.asset_id = a.id
    WHERE t.daily_change > 4
)
SELECT ticker, COUNT(*) AS green_count,
       ROUND(AVG(volume), 0) AS avg_vol_on_green
FROM green_days
GROUP BY ticker;

-- 28. CTE: обнаружение аномальных сделок (цена > avg + 2*stddev)
WITH stats AS (
    SELECT AVG(close_price)    AS avg_p,
           AVG(close_price * close_price) - AVG(close_price) * AVG(close_price) AS variance
    FROM analytics_transaction
)
SELECT t.dt, a.ticker, t.close_price,
       ROUND(s.avg_p, 2) AS avg_price
FROM analytics_transaction t
JOIN analytics_asset a ON t.asset_id = a.id
CROSS JOIN stats s
WHERE t.close_price > s.avg_p + 2 * SQRT(s.variance);

-- 29. Подзапрос: трейдер с наибольшим числом сделок
SELECT name, country, balance_usd
FROM analytics_trader
WHERE id = (
    SELECT trader_id FROM analytics_transaction
    GROUP BY trader_id
    ORDER BY COUNT(*) DESC
    LIMIT 1
);

-- 30. CTE: когортный анализ — объём по кварталам и активам
WITH quarterly AS (
    SELECT a.ticker,
           CAST(STRFTIME('%Y', t.dt) AS TEXT) || '-Q' ||
           CAST(((CAST(STRFTIME('%m', t.dt) AS INTEGER) - 1) / 3 + 1) AS TEXT) AS quarter,
           SUM(t.volume) AS quarterly_vol
    FROM analytics_transaction t
    JOIN analytics_asset a ON t.asset_id = a.id
    GROUP BY a.ticker, quarter
)
SELECT ticker, quarter,
       ROUND(quarterly_vol, 0) AS volume,
       ROUND(100.0 * quarterly_vol / SUM(quarterly_vol) OVER(PARTITION BY ticker), 2) AS pct_of_total
FROM quarterly
ORDER BY ticker, quarter;
