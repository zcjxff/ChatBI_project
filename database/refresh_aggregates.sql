USE commerce_lens;

TRUNCATE TABLE agg_daily_behavior;

INSERT INTO agg_daily_behavior (
    event_date,
    total_events,
    pv_count,
    fav_count,
    cart_count,
    buy_count,
    active_users,
    view_users,
    favorite_users,
    cart_users,
    purchase_users,
    purchase_user_rate
)
SELECT
    event_date,
    COUNT(*) AS total_events,
    SUM(behavior_type = 'pv') AS pv_count,
    SUM(behavior_type = 'fav') AS fav_count,
    SUM(behavior_type = 'cart') AS cart_count,
    SUM(behavior_type = 'buy') AS buy_count,
    COUNT(DISTINCT user_id) AS active_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'pv' THEN user_id END) AS view_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'fav' THEN user_id END) AS favorite_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'cart' THEN user_id END) AS cart_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END) AS purchase_users,
    ROUND(
        COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END)
        * 100.0 / NULLIF(COUNT(DISTINCT user_id), 0),
        4
    ) AS purchase_user_rate
FROM fact_user_behavior
GROUP BY event_date;

TRUNCATE TABLE agg_hourly_behavior;

INSERT INTO agg_hourly_behavior (
    event_date,
    event_hour,
    pv_count,
    fav_count,
    cart_count,
    buy_count,
    active_users
)
SELECT
    event_date,
    event_hour,
    SUM(behavior_type = 'pv') AS pv_count,
    SUM(behavior_type = 'fav') AS fav_count,
    SUM(behavior_type = 'cart') AS cart_count,
    SUM(behavior_type = 'buy') AS buy_count,
    COUNT(DISTINCT user_id) AS active_users
FROM fact_user_behavior
GROUP BY event_date, event_hour;

TRUNCATE TABLE agg_category_behavior;

INSERT INTO agg_category_behavior (
    event_date,
    category_id,
    pv_count,
    fav_count,
    cart_count,
    buy_count,
    view_users,
    purchase_users,
    purchase_user_rate
)
SELECT
    event_date,
    category_id,
    SUM(behavior_type = 'pv') AS pv_count,
    SUM(behavior_type = 'fav') AS fav_count,
    SUM(behavior_type = 'cart') AS cart_count,
    SUM(behavior_type = 'buy') AS buy_count,
    COUNT(DISTINCT CASE WHEN behavior_type = 'pv' THEN user_id END) AS view_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END) AS purchase_users,
    ROUND(
        COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END)
        * 100.0
        / NULLIF(COUNT(DISTINCT CASE WHEN behavior_type = 'pv' THEN user_id END), 0),
        4
    ) AS purchase_user_rate
FROM fact_user_behavior
GROUP BY event_date, category_id;

TRUNCATE TABLE agg_user_profile;

INSERT INTO agg_user_profile (
    user_id,
    first_event_time,
    last_event_time,
    active_days,
    pv_count,
    fav_count,
    cart_count,
    buy_count,
    has_purchase
)
SELECT
    user_id,
    MIN(event_time) AS first_event_time,
    MAX(event_time) AS last_event_time,
    COUNT(DISTINCT event_date) AS active_days,
    SUM(behavior_type = 'pv') AS pv_count,
    SUM(behavior_type = 'fav') AS fav_count,
    SUM(behavior_type = 'cart') AS cart_count,
    SUM(behavior_type = 'buy') AS buy_count,
    MAX(behavior_type = 'buy') AS has_purchase
FROM fact_user_behavior
GROUP BY user_id;

