// 健康等級
export const HEALTH_LEVELS = {
  NORMAL: { value: 'Normal', label: '正常', color: '#52c41a' },
  CAUTION: { value: 'Caution', label: '注意', color: '#faad14' },
  WARNING: { value: 'Warning', label: '警告', color: '#f5222d' },
  CRITICAL: { value: 'Critical', label: '危急', color: '#8b0000' },
};

// 健康評分範圍
export const HEALTH_SCORE_RANGES = {
  NORMAL: { min: 70, max: 100, level: 'Normal' },
  CAUTION: { min: 50, max: 69, level: 'Caution' },
  WARNING: { min: 30, max: 49, level: 'Warning' },
  CRITICAL: { min: 0, max: 29, level: 'Critical' },
};

// 食物類型
export const FOOD_TYPES = [
  { value: 'dry', label: '幹糧' },
  { value: 'wet', label: '濕糧' },
  { value: 'mixed', label: '混合' },
  { value: 'fresh', label: '鮮食' },
];

// 貓咪品種
export const CAT_BREEDS = [
  'Mixed (混種)',
  'British Shorthair (英國短毛貓)',
  'Scottish Fold (蘇格蘭折耳貓)',
  'Persian (波斯貓)',
  'Siamese (暹羅貓)',
  'Bengal (孟加拉貓)',
  'Maine Coon (緬因貓)',
  'Ragdoll (布娃娃貓)',
  'Other (其他)',
];

// 性別
export const GENDERS = [
  { value: 'male', label: '公' },
  { value: 'female', label: '母' },
];

// 通知類型
export const NOTIFICATION_TYPES = {
  FEEDING_ALERT: 'FeedingAlert',
  HEALTH_WARNING: 'HealthWarning',
  COMMENTARY: 'Commentary',
  GENERAL: 'General',
};
