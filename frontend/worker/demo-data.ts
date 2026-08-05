type CategoryMetric =
  | 'pv_count'
  | 'cart_count'
  | 'buy_count'
  | 'purchase_users'

type CategoryRow = [
  number,
  number,
  number,
  number,
  number,
  number,
  number,
  number | null,
]

export const dataset = {
  dataset_name: '淘宝用户购物行为数据集',
  sample_ratio: '1%',
  record_count: 1001832,
  user_count: 9895,
  item_count: 399480,
  category_count: 5761,
  start_time: '2017-11-25T00:00:00',
  end_time: '2017-12-03T23:59:59',
}

export const overview = {
  pv_count: 897440,
  fav_count: 28029,
  cart_count: 56377,
  buy_count: 19986,
  active_users: 9895,
  purchase_users: 6692,
  purchase_user_rate: 67.6301,
}

const dailyRows = [
  ['2017-11-25', 102634, 92090, 2925, 5678, 1941, 7062, 1271, 17.9977],
  ['2017-11-26', 107102, 96101, 3078, 5814, 2109, 7198, 1370, 19.0331],
  ['2017-11-27', 100957, 90134, 2861, 5659, 2303, 7151, 1453, 20.3188],
  ['2017-11-28', 98265, 88002, 2669, 5517, 2077, 7030, 1395, 19.8435],
  ['2017-11-29', 103559, 92903, 3007, 5454, 2195, 7174, 1411, 19.6682],
  ['2017-11-30', 103516, 92751, 2849, 5788, 2128, 7305, 1441, 19.7262],
  ['2017-12-01', 108852, 97489, 2978, 6331, 2054, 7420, 1347, 18.1536],
  ['2017-12-02', 138406, 123825, 3887, 8095, 2599, 9719, 1760, 18.1089],
  ['2017-12-03', 138541, 124145, 3775, 8041, 2580, 9688, 1756, 18.1255],
] as const

export const dailyTrends = {
  start_date: '2017-11-25',
  end_date: '2017-12-03',
  day_count: 9,
  data: dailyRows.map(
    ([
      event_date,
      total_events,
      pv_count,
      fav_count,
      cart_count,
      buy_count,
      active_users,
      purchase_users,
      purchase_user_rate,
    ]) => ({
      event_date,
      total_events,
      pv_count,
      fav_count,
      cart_count,
      buy_count,
      active_users,
      purchase_users,
      purchase_user_rate,
    }),
  ),
}

export const behaviorDistribution = {
  total_events: 1001832,
  data: [
    {
      behavior_type: 'pv',
      behavior_name: '浏览',
      count: 897440,
      percentage: 89.5799,
    },
    {
      behavior_type: 'fav',
      behavior_name: '收藏',
      count: 28029,
      percentage: 2.7978,
    },
    {
      behavior_type: 'cart',
      behavior_name: '加购',
      count: 56377,
      percentage: 5.6274,
    },
    {
      behavior_type: 'buy',
      behavior_name: '购买',
      count: 19986,
      percentage: 1.9949,
    },
  ],
}

const hourlyRows = [
  [0, 33778, 30287, 1067, 1837, 587, 3188],
  [1, 17286, 15602, 578, 882, 224, 1665],
  [2, 9308, 8360, 343, 483, 122, 979],
  [3, 6344, 5722, 201, 345, 76, 748],
  [4, 5293, 4688, 200, 349, 56, 644],
  [5, 6843, 6144, 248, 361, 90, 822],
  [6, 14162, 12776, 453, 775, 158, 1854],
  [7, 25604, 22989, 729, 1488, 398, 3320],
  [8, 34290, 30616, 1016, 2035, 623, 4389],
  [9, 40544, 36069, 1267, 2242, 966, 5145],
  [10, 48297, 43187, 1258, 2573, 1279, 5715],
  [11, 48295, 42838, 1422, 2793, 1242, 5923],
  [12, 47675, 42462, 1340, 2632, 1241, 5890],
  [13, 52263, 46664, 1457, 2891, 1251, 6066],
  [14, 51918, 46343, 1504, 2800, 1271, 5944],
  [15, 53599, 48016, 1410, 2936, 1237, 6014],
  [16, 50747, 45381, 1382, 2863, 1121, 5970],
  [17, 47849, 42953, 1279, 2618, 999, 5900],
  [18, 46716, 41963, 1333, 2497, 923, 5880],
  [19, 60016, 54106, 1609, 3153, 1148, 6274],
  [20, 72816, 65540, 1767, 4143, 1366, 6599],
  [21, 83182, 75184, 2029, 4645, 1324, 6761],
  [22, 83357, 74627, 2236, 5160, 1334, 6448],
  [23, 61650, 54923, 1901, 3876, 950, 5125],
] as const

export const hourlyTrends = {
  hour_count: 24,
  data: hourlyRows.map(
    ([
      event_hour,
      total_events,
      pv_count,
      fav_count,
      cart_count,
      buy_count,
      active_users,
    ]) => ({
      event_hour,
      total_events,
      pv_count,
      fav_count,
      cart_count,
      buy_count,
      active_users,
    }),
  ),
}

const categoryRows: Record<CategoryMetric, CategoryRow[]> = {
  buy_count: [
    [2735466, 11708, 318, 961, 375, 2580, 310, 12.0155],
    [1464116, 6757, 288, 596, 351, 1678, 316, 18.8319],
    [2885642, 9263, 274, 562, 330, 1449, 283, 19.5307],
    [4145813, 31660, 1014, 1806, 322, 3696, 274, 7.4134],
    [4756105, 45704, 1371, 2125, 287, 4133, 228, 5.5166],
    [4801426, 19313, 645, 1278, 268, 3239, 240, 7.4097],
    [982926, 29210, 934, 1649, 238, 3915, 197, 5.0319],
    [1320293, 18243, 567, 995, 192, 3466, 166, 4.7894],
    [2640118, 7897, 171, 714, 192, 1326, 158, 11.9155],
    [4159072, 1684, 59, 138, 175, 500, 150, 30],
  ],
  purchase_users: [
    [1464116, 6757, 288, 596, 351, 1678, 316, 18.8319],
    [2735466, 11708, 318, 961, 375, 2580, 310, 12.0155],
    [2885642, 9263, 274, 562, 330, 1449, 283, 19.5307],
    [4145813, 31660, 1014, 1806, 322, 3696, 274, 7.4134],
    [4801426, 19313, 645, 1278, 268, 3239, 240, 7.4097],
    [4756105, 45704, 1371, 2125, 287, 4133, 228, 5.5166],
    [982926, 29210, 934, 1649, 238, 3915, 197, 5.0319],
    [1320293, 18243, 567, 995, 192, 3466, 166, 4.7894],
    [2640118, 7897, 171, 714, 192, 1326, 158, 11.9155],
    [4159072, 1684, 59, 138, 175, 500, 150, 30],
  ],
  cart_count: [
    [4756105, 45704, 1371, 2125, 287, 4133, 228, 5.5166],
    [4145813, 31660, 1014, 1806, 322, 3696, 274, 7.4134],
    [982926, 29210, 934, 1649, 238, 3915, 197, 5.0319],
    [2355072, 32383, 817, 1384, 98, 3630, 83, 2.2865],
    [4801426, 19313, 645, 1278, 268, 3239, 240, 7.4097],
    [3607361, 29848, 667, 1118, 148, 3354, 125, 3.7269],
    [1320293, 18243, 567, 995, 192, 3466, 166, 4.7894],
    [2735466, 11708, 318, 961, 375, 2580, 310, 12.0155],
    [3002561, 14527, 550, 865, 146, 2659, 128, 4.8138],
    [2520377, 19901, 661, 853, 92, 3088, 79, 2.5583],
  ],
  pv_count: [
    [4756105, 45704, 1371, 2125, 287, 4133, 228, 5.5166],
    [2355072, 32383, 817, 1384, 98, 3630, 83, 2.2865],
    [4145813, 31660, 1014, 1806, 322, 3696, 274, 7.4134],
    [3607361, 29848, 667, 1118, 148, 3354, 125, 3.7269],
    [982926, 29210, 934, 1649, 238, 3915, 197, 5.0319],
    [2520377, 19901, 661, 853, 92, 3088, 79, 2.5583],
    [4801426, 19313, 645, 1278, 268, 3239, 240, 7.4097],
    [1320293, 18243, 567, 995, 192, 3466, 166, 4.7894],
    [3002561, 14527, 550, 865, 146, 2659, 128, 4.8138],
    [2465336, 14501, 511, 819, 138, 2623, 109, 4.1555],
  ],
}

export function getCategoryRanking(metric: string, requestedLimit: number) {
  const safeMetric: CategoryMetric =
    metric in categoryRows ? (metric as CategoryMetric) : 'buy_count'
  const limit = Math.min(Math.max(requestedLimit || 10, 1), 10)
  const data = categoryRows[safeMetric].slice(0, limit).map(
    (
      [
        category_id,
        pv_count,
        fav_count,
        cart_count,
        buy_count,
        view_users,
        purchase_users,
        purchase_user_rate,
      ],
      index,
    ) => ({
      rank: index + 1,
      category_id,
      pv_count,
      fav_count,
      cart_count,
      buy_count,
      view_users,
      purchase_users,
      purchase_user_rate,
    }),
  )
  return {
    metric: safeMetric,
    limit,
    start_date: '2017-11-25',
    end_date: '2017-12-03',
    result_count: data.length,
    data,
  }
}

export const userSummary = {
  total_users: 9895,
  purchase_users: 6692,
  non_purchase_users: 3203,
  purchase_user_rate: 67.6301,
  avg_active_days: 7.0487,
  avg_pv_count: 90.6963,
  avg_fav_count: 2.8326,
  avg_cart_count: 5.6975,
  avg_buy_count: 2.0198,
  active_day_distribution: [
    { bucket_code: '1_day', bucket_name: '1天', user_count: 1, percentage: 0.0101 },
    { bucket_code: '2_3_days', bucket_name: '2-3天', user_count: 107, percentage: 1.0814 },
    { bucket_code: '4_6_days', bucket_name: '4-6天', user_count: 3377, percentage: 34.1283 },
    { bucket_code: '7_9_days', bucket_name: '7-9天', user_count: 6410, percentage: 64.7802 },
  ],
  purchase_frequency_distribution: [
    { bucket_code: '0_times', bucket_name: '0次', user_count: 3203, percentage: 32.3699 },
    { bucket_code: '1_time', bucket_name: '1次', user_count: 2250, percentage: 22.7388 },
    { bucket_code: '2_3_times', bucket_name: '2-3次', user_count: 2634, percentage: 26.6195 },
    { bucket_code: '4_9_times', bucket_name: '4-9次', user_count: 1609, percentage: 16.2607 },
    { bucket_code: '10_plus_times', bucket_name: '10次及以上', user_count: 199, percentage: 2.0111 },
  ],
}
