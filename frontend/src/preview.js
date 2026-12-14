// Макет-превью документа до подключения реальных шаблонов .docx.
// Как только шаблон загружен, панель показывает точный текст из /api/preview.
import { addDays, formatDateRu, formatRange, pluralDays, todayIso } from './utils';
import { formatCompanion, formatPosition, formatTransport } from './constants';

const TITLES = {
  raport_main: 'РАПОРТ',
  raport_irregular: 'РАПОРТ',
  raport_abroad: 'РАПОРТ',
  raport_reschedule: 'РАПОРТ',
  zayavlenie_paid: 'ЗАЯВЛЕНИЕ',
  zayavlenie_unpaid: 'ЗАЯВЛЕНИЕ',
  zayavlenie_mathelp: 'ЗАЯВЛЕНИЕ',
  zayavlenie_reschedule: 'ЗАЯВЛЕНИЕ',
};

const SUBJECTS = {
  raport_main: 'часть основного отпуска',
  raport_irregular: 'дополнительный отпуск за ненормированный служебный день',
  zayavlenie_paid: 'отпуск с сохранением заработной платы',
  zayavlenie_unpaid: 'отпуск без сохранения заработной платы',
};

const MAIN_TYPES = ['raport_main', 'raport_irregular', 'zayavlenie_paid', 'zayavlenie_unpaid'];

export function buildPreview(form, docType, calc, header) {
  const blocks = [];

  if (header) {
    if (header.position) blocks.push({ type: 'right', text: header.position });
    if (header.rank) blocks.push({ type: 'right', text: header.rank });
    if (header.full_name) blocks.push({ type: 'right', text: header.full_name });
  } else {
    blocks.push({ type: 'right', text: 'Шапка «Кому» не выбрана' });
  }

  blocks.push({ type: 'spacer' });
  blocks.push({ type: 'title', text: TITLES[docType] || 'ДОКУМЕНТ' });
  blocks.push({ type: 'spacer' });

  const who =
    [formatPosition(form.position), form.rank, form.fullName]
      .filter(Boolean)
      .join(', ') || 'Ф.И.О., должность, звание';
  const year = form.startDate ? form.startDate.slice(0, 4) : '20__';
  const days = form.days || '___';
  const unit = form.userType === 'employee' ? 'суток' : 'календарных дней';
  const plainEnd =
    form.startDate && form.days ? addDays(form.startDate, Number(form.days) - 1) : '';
  const finalEnd = calc?.final_end_date || plainEnd;
  const period = formatRange(form.startDate, finalEnd) || 'с «___» ________ 20__ г.';
  const planned =
    formatRange(form.plannedStartDate, form.plannedEndDate) || 'с «___» ________ 20__ г.';

  if (MAIN_TYPES.includes(docType)) {
    const glueNote = calc?.glue_days
      ? `, с приклеиванием ${calc.glue_days} ${pluralDays(calc.glue_days)} выходных и праздничных дней`
      : '';
    const seniority = Number(form.seniorityDays) > 0
      ? `, а также дополнительный отпуск за стаж службы в количестве ${form.seniorityDays} календарных дней`
      : '';
    const subject =
      docType === 'raport_main'
        ? form.isPart !== false
          ? 'часть основного отпуска'
          : 'основной отпуск'
        : SUBJECTS[docType];
    blocks.push({
      type: 'p',
      text: `Прошу предоставить мне, ${who}, ${subject} за ${year} год на ${days} ${unit} ${period}${glueNote}${seniority}.`,
    });
    if (form.userType === 'employee' && form.roadDays) {
      blocks.push({
        type: 'p',
        text:
          'С предоставлением дней на дорогу к месту проведения отпуска и обратно ' +
          '(количество суток вписать от руки).',
      });
    }
    if (form.place) {
      blocks.push({ type: 'p', text: `Место проведения отпуска: ${form.place}.` });
    }
    const companion = formatCompanion(
      form.companionType,
      form.companionName,
      form.companionBirthYear,
    );
    if (companion) {
      blocks.push({ type: 'p', text: `Совместно со мной следует: ${companion}.` });
    }
    const transport = formatTransport(form.transports);
    if (transport) {
      blocks.push({
        type: 'p',
        text: `К месту проведения отпуска и обратно следую ${transport}.`,
      });
    }
  } else if (docType === 'raport_abroad') {
    blocks.push({
      type: 'p',
      text: `Прошу разрешить мне выезд за границу в период отпуска ${period}.`,
    });
    blocks.push({
      type: 'p',
      text: `Место пребывания: ${form.place || '____________________'}.`,
    });
  } else if (docType === 'raport_reschedule') {
    blocks.push({
      type: 'p',
      text:
        `Прошу перенести часть основного отпуска за ${year} год, запланированную ` +
        `в графике отпусков ${planned}, на ${period}.`,
    });
    if (form.reason) blocks.push({ type: 'p', text: `Причина переноса: ${form.reason}.` });
  } else if (docType === 'zayavlenie_mathelp') {
    blocks.push({ type: 'p', text: 'Прошу оказать мне материальную помощь к отпуску.' });
  } else if (docType === 'zayavlenie_reschedule') {
    blocks.push({
      type: 'p',
      text: `Прошу перенести ежегодный оплачиваемый отпуск, запланированный ${planned}, на ${period}.`,
    });
    if (form.reason) blocks.push({ type: 'p', text: `Причина переноса: ${form.reason}.` });
  }

  blocks.push({ type: 'spacer' });
  const approverText = [form.approverPosition, form.approverName]
    .filter(Boolean)
    .join(' ');
  blocks.push({
    type: 'sign',
    text: `Согласовано: ${approverText || '____________________'}`,
  });
  blocks.push({ type: 'sign', text: `Дата: ${formatDateRu(todayIso())}` });
  blocks.push({
    type: 'sign',
    text: `${form.position || 'Должность'} ______________ / ${form.fullName || 'Ф.И.О.'} /`,
  });

  return blocks;
}
