// Матрица документов. Синхронизирована с backend/app/documents/registry.py.

export const USER_TYPES = [
  {
    value: 'employee',
    label: 'Сотрудник',
    hint: 'Аттестованный, в звании — рапорты',
  },
  {
    value: 'worker',
    label: 'Работник',
    hint: 'Гражданский персонал — заявления',
  },
];

const ABROAD = { key: 'abroad', docType: 'raport_abroad', label: 'Выезд за границу' };
const RAPORT_RESCHEDULE = {
  key: 'reschedule',
  docType: 'raport_reschedule',
  label: 'Перенос в графике',
};
const MATHELP = { key: 'mathelp', docType: 'zayavlenie_mathelp', label: 'Материальная помощь' };
const ZAYAVLENIE_RESCHEDULE = {
  key: 'reschedule',
  docType: 'zayavlenie_reschedule',
  label: 'Перенос в графике',
};

export const DOCUMENTS = {
  employee: [
    {
      type: 'raport_main',
      title: 'Часть основного отпуска',
      subtitle: '45 суток + дополнительные за выслугу',
      glue: true,
      roadDays: true,
      requiresDays: true,
      defaultDays: '45',
      extras: [ABROAD, RAPORT_RESCHEDULE],
    },
    {
      type: 'raport_irregular',
      title: 'Доп. отпуск за ненормированный день',
      subtitle: 'Дополнительные сутки к отдыху',
      glue: false,
      roadDays: true,
      requiresDays: true,
      defaultDays: '',
      extras: [ABROAD, RAPORT_RESCHEDULE],
    },
  ],
  worker: [
    {
      type: 'zayavlenie_paid',
      title: 'Отпуск с сохранением з/п',
      subtitle: 'Ежегодный оплачиваемый отпуск',
      glue: false,
      roadDays: false,
      requiresDays: true,
      defaultDays: '',
      extras: [MATHELP, ZAYAVLENIE_RESCHEDULE],
    },
    {
      type: 'zayavlenie_unpaid',
      title: 'Отпуск без сохранения з/п',
      subtitle: 'Отпуск за свой счёт',
      glue: false,
      roadDays: false,
      requiresDays: true,
      defaultDays: '',
      extras: [ZAYAVLENIE_RESCHEDULE],
    },
  ],
};

export const MAIN_DOC_LABEL = 'Основной документ';

// Ключ localStorage: форма переживает перезагрузку страницы
export const FORM_STORAGE_KEY = 'mchs-docs:form:v1';

export const TRANSPORT_OPTIONS = [
  { code: 'avia', label: 'Авиатранспорт', short: 'авиа' },
  { code: 'rail', label: 'Ж/д транспорт', short: 'ж/д' },
  { code: 'auto', label: 'Автотранспорт', short: 'авто' },
];

const TRANSPORT_SINGLE = {
  avia: 'авиатранспортом',
  rail: 'ж/д транспортом',
  auto: 'автотранспортом',
};

export function formatTransport(codes) {
  const selected = TRANSPORT_OPTIONS.filter((option) =>
    (codes || []).includes(option.code),
  );
  if (selected.length === 0) return '';
  if (selected.length === 1) return TRANSPORT_SINGLE[selected[0].code];

  const words = selected.map((option) => option.short);
  if (words[words.length - 1] === 'авто') {
    return `${words.join(', ')}транспортом`;
  }
  return `${words.join(', ')} транспортом`;
}

export function formatPosition(value) {
  const text = (value || '').trim();
  if (!text) return '';
  return /двпса/i.test(text) ? text : `${text} ДВПСА`;
}

export const COMPANION_OPTIONS = [
  { code: 'wife', label: 'Жена' },
  { code: 'husband', label: 'Муж' },
  { code: 'son', label: 'Сын' },
  { code: 'daughter', label: 'Дочь' },
];

export const CHILD_COMPANION_TYPES = ['son', 'daughter'];

const COMPANION_LABELS = {
  wife: 'жена',
  husband: 'муж',
  son: 'сын',
  daughter: 'дочь',
};

export function formatCompanion(type, name, birthYear) {
  const label = COMPANION_LABELS[type];
  const text = (name || '').trim();
  if (!label || !text) return '';
  const suffix =
    CHILD_COMPANION_TYPES.includes(type) && birthYear
      ? ` ${birthYear} г.р.`
      : '';
  return `${label} - ${text}${suffix}`;
}

export const EXTRA_DOC_LABELS = {
  raport_abroad: 'Рапорт о выезде за границу',
  raport_reschedule: 'Рапорт о переносе отпуска',
  zayavlenie_mathelp: 'Заявление на материальную помощь',
  zayavlenie_reschedule: 'Заявление о переносе отпуска',
};

export function createEmptyForm() {
  return {
    userType: 'employee',
    documentType: 'raport_main',
    headerId: '',
    approverId: '',
    approverPosition: '',
    approverName: '',
    position: '',
    rank: '',
    fullName: '',
    startDate: '',
    days: '45',
    isPart: true,
    hasMain: true,
    hasSeniority: false,
    place: '',
    seniorityDays: '',
    serviceStartDate: '',
    companionType: '',
    companionName: '',
    companionBirthYear: '',
    transports: [],
    alreadyUsedGlue: '0',
    roadDays: false,
    roadDaysCount: '',
    plannedStartDate: '',
    plannedEndDate: '',
    reason: '',
    extraChecks: {},
  };
}
