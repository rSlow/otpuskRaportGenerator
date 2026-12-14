export const MONTHS_GENITIVE = [
  'января',
  'февраля',
  'марта',
  'апреля',
  'мая',
  'июня',
  'июля',
  'августа',
  'сентября',
  'октября',
  'ноября',
  'декабря',
];

/** «15» марта 2027 г. — формат, принятый в бланках. */
export function formatDateRu(iso) {
  if (!iso) return '';
  const [year, month, day] = iso.split('-').map(Number);
  if (!year || !month || !day) return '';
  return `«${String(day).padStart(2, '0')}» ${MONTHS_GENITIVE[month - 1]} ${year} г.`;
}

function toIso(dateObj) {
  const year = dateObj.getFullYear();
  const month = String(dateObj.getMonth() + 1).padStart(2, '0');
  const day = String(dateObj.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

export function addDays(iso, days) {
  if (!iso) return '';
  const dateObj = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(dateObj.getTime())) return '';
  dateObj.setDate(dateObj.getDate() + Number(days));
  return toIso(dateObj);
}

export function todayIso() {
  return toIso(new Date());
}

/** «с «15» марта 2027 г. по «20» марта 2027 г.» */
export function formatRange(startIso, endIso) {
  if (!startIso) return '';
  if (!endIso || endIso === startIso) return `с ${formatDateRu(startIso)}`;
  return `с ${formatDateRu(startIso)} по ${formatDateRu(endIso)}`;
}

export function pluralDays(value) {
  const count = Math.abs(Number(value)) % 100;
  const tail = count % 10;
  if (count > 10 && count < 20) return 'дней';
  if (tail === 1) return 'день';
  if (tail >= 2 && tail <= 4) return 'дня';
  return 'дней';
}

/** Тело запроса к /api/generate, /api/preview, /api/generate-bundle. */
export function buildPayload(form, docType, calc) {
  const isMainDoc = docType === 'raport_main';
  const roadAllowed =
    isMainDoc && form.hasMain !== false && form.isPart !== false;
  const roadDays = Boolean(form.roadDays) && roadAllowed;
  return {
    document_type: docType,
    user_type: form.userType,
    header_id: form.headerId === '' ? null : Number(form.headerId),
    approver: '',
    approver_position: form.approverPosition.trim(),
    approver_name: form.approverName.trim(),
    position: form.position.trim(),
    rank: form.rank.trim(),
    full_name: form.fullName.trim(),
    start_date: form.startDate || null,
    days: form.days === '' ? null : Number(form.days),
    is_part: form.isPart !== false,
    has_main: form.hasMain !== false,
    has_seniority: Boolean(form.hasSeniority),
    place: form.place.trim(),
    seniority_days: form.seniorityDays === '' ? 0 : Number(form.seniorityDays),
    service_start_date: form.serviceStartDate || null,
    companions: '',
    companion_type: form.companionType,
    companion_name: form.companionName.trim(),
    companion_birth_year:
      form.companionBirthYear === '' ? null : Number(form.companionBirthYear),
    road_days: roadDays,
    road_days_count: roadDays ? Number(form.roadDaysCount) || null : null,
    transports: Array.isArray(form.transports) ? form.transports : [],
    transport: '',
    road_days: Boolean(form.roadDays),
    glue_days: calc ? calc.glue_days : 0,
    already_used_glue_days: Number(form.alreadyUsedGlue) || 0,
    planned_start_date: form.plannedStartDate || null,
    planned_end_date: form.plannedEndDate || null,
    reason: form.reason.trim(),
    extra: {},
  };
}
