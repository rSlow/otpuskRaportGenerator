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
    place: '',
    seniorityDays: '',
    serviceStartDate: '',
    companions: '',
    transport: '',
    alreadyUsedGlue: '0',
    roadDays: false,
    plannedStartDate: '',
    plannedEndDate: '',
    reason: '',
    extraChecks: {},
  };
}
