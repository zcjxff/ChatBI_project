USE commerce_lens;

CREATE TABLE IF NOT EXISTS fact_user_behavior (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '行为记录主键',
    user_id BIGINT UNSIGNED NOT NULL COMMENT '脱敏用户编号',
    item_id BIGINT UNSIGNED NOT NULL COMMENT '脱敏商品编号',
    category_id BIGINT UNSIGNED NOT NULL COMMENT '脱敏商品类目编号',
    behavior_type ENUM('pv', 'fav', 'cart', 'buy') NOT NULL COMMENT '用户行为类型',
    event_time DATETIME NOT NULL COMMENT '北京时间行为时间',
    event_date DATE NOT NULL COMMENT '行为日期',
    event_hour TINYINT UNSIGNED NOT NULL COMMENT '行为发生小时',
    PRIMARY KEY (id),
    INDEX idx_behavior_date (behavior_type, event_date),
    INDEX idx_user_time (user_id, event_time),
    INDEX idx_item_time (item_id, event_time),
    INDEX idx_category_date (category_id, event_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='淘宝用户行为事实表';

CREATE TABLE IF NOT EXISTS agg_daily_behavior (
    event_date DATE NOT NULL COMMENT '统计日期',
    total_events BIGINT UNSIGNED NOT NULL COMMENT '全部行为次数',
    pv_count BIGINT UNSIGNED NOT NULL COMMENT '浏览次数',
    fav_count BIGINT UNSIGNED NOT NULL COMMENT '收藏次数',
    cart_count BIGINT UNSIGNED NOT NULL COMMENT '加购次数',
    buy_count BIGINT UNSIGNED NOT NULL COMMENT '购买次数',
    active_users BIGINT UNSIGNED NOT NULL COMMENT '产生任意行为的去重用户数',
    view_users BIGINT UNSIGNED NOT NULL COMMENT '产生浏览行为的去重用户数',
    favorite_users BIGINT UNSIGNED NOT NULL COMMENT '产生收藏行为的去重用户数',
    cart_users BIGINT UNSIGNED NOT NULL COMMENT '产生加购行为的去重用户数',
    purchase_users BIGINT UNSIGNED NOT NULL COMMENT '产生购买行为的去重用户数',
    purchase_user_rate DECIMAL(8, 4) NOT NULL COMMENT '购买用户数占活跃用户数百分比',
    PRIMARY KEY (event_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日用户行为指标';

CREATE TABLE IF NOT EXISTS agg_hourly_behavior (
    event_date DATE NOT NULL COMMENT '统计日期',
    event_hour TINYINT UNSIGNED NOT NULL COMMENT '行为发生小时',
    pv_count BIGINT UNSIGNED NOT NULL COMMENT '浏览次数',
    fav_count BIGINT UNSIGNED NOT NULL COMMENT '收藏次数',
    cart_count BIGINT UNSIGNED NOT NULL COMMENT '加购次数',
    buy_count BIGINT UNSIGNED NOT NULL COMMENT '购买次数',
    active_users BIGINT UNSIGNED NOT NULL COMMENT '产生任意行为的去重用户数',
    PRIMARY KEY (event_date, event_hour)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每小时用户行为指标';

CREATE TABLE IF NOT EXISTS agg_category_behavior (
    event_date DATE NOT NULL COMMENT '统计日期',
    category_id BIGINT UNSIGNED NOT NULL COMMENT '脱敏商品类目编号',
    pv_count BIGINT UNSIGNED NOT NULL COMMENT '浏览次数',
    fav_count BIGINT UNSIGNED NOT NULL COMMENT '收藏次数',
    cart_count BIGINT UNSIGNED NOT NULL COMMENT '加购次数',
    buy_count BIGINT UNSIGNED NOT NULL COMMENT '购买次数',
    view_users BIGINT UNSIGNED NOT NULL COMMENT '浏览类目的去重用户数',
    purchase_users BIGINT UNSIGNED NOT NULL COMMENT '购买类目的去重用户数',
    purchase_user_rate DECIMAL(8, 4) NULL COMMENT '类目购买用户数占浏览用户数百分比，浏览用户为0时为空',
    PRIMARY KEY (event_date, category_id),
    INDEX idx_category_purchase (event_date, purchase_users)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日类目行为指标';

CREATE TABLE IF NOT EXISTS agg_user_profile (
    user_id BIGINT UNSIGNED NOT NULL COMMENT '脱敏用户编号',
    first_event_time DATETIME NOT NULL COMMENT '首次行为时间',
    last_event_time DATETIME NOT NULL COMMENT '最后行为时间',
    active_days SMALLINT UNSIGNED NOT NULL COMMENT '活跃天数',
    pv_count BIGINT UNSIGNED NOT NULL COMMENT '浏览次数',
    fav_count BIGINT UNSIGNED NOT NULL COMMENT '收藏次数',
    cart_count BIGINT UNSIGNED NOT NULL COMMENT '加购次数',
    buy_count BIGINT UNSIGNED NOT NULL COMMENT '购买次数',
    has_purchase TINYINT(1) NOT NULL COMMENT '是否产生购买行为',
    PRIMARY KEY (user_id),
    INDEX idx_user_purchase (has_purchase, buy_count),
    INDEX idx_user_last_event (last_event_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户行为画像汇总';
