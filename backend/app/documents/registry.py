"""Реестр документов: какие бланки есть, где лежат их шаблоны и что нужно из формы."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from ..schemas import DocumentGenerateRequest, DocumentType, ExtraDocumentInfo, UserType

# Подписи галочек. Каждая галочка = отдельный бланк = отдельная вкладка на фронте.
EXTRA_LABELS = {
    "abroad": "Выезд за границу",
    "reschedule": "Перенос в графике",
    "mathelp": "Материальная помощь",
}


def _templates_dir() -> Path:
    """Каталог с .docx-шаблонами (в Docker задаётся через TEMPLATES_DIR)."""
    env = os.getenv("TEMPLATES_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "templates"


TEMPLATES_DIR = _templates_dir()


@dataclass(frozen=True)
class DocumentSpec:
    """Описание одного бланка."""

    document_type: DocumentType
    user_type: UserType
    title: str  # для UI и сообщений об ошибках
    template_name: str  # имя файла в TEMPLATES_DIR
    subject: str = ""  # формулировка вида отпуска для текста («часть основного отпуска»)
    glue: bool = False  # приклеивание выходных/праздников (только основной отпуск)
    road_days: bool = False  # галочка «дни на дорогу» внутри этого же бланка
    requires_dates: bool = True
    requires_days: bool = True
    requires_place: bool = False
    extras: tuple[tuple[str, DocumentType], ...] = ()  # галочка -> отдельный бланк

    @property
    def template_path(self) -> Path:
        return TEMPLATES_DIR / self.template_name

    @property
    def template_available(self) -> bool:
        return self.template_path.is_file()

    def extra_infos(self) -> list[ExtraDocumentInfo]:
        return [
            ExtraDocumentInfo(
                key=key,
                label=EXTRA_LABELS.get(key, key),
                document_type=document_type,
            )
            for key, document_type in self.extras
        ]


RAPORT_EXTRAS: tuple[tuple[str, DocumentType], ...] = (
    ("abroad", DocumentType.RAPORT_ABROAD),
    ("reschedule", DocumentType.RAPORT_RESCHEDULE),
)

DOCUMENTS: tuple[DocumentSpec, ...] = (
    # ---------- Сотрудник (аттестованный) -> рапорты ----------
    DocumentSpec(
        document_type=DocumentType.RAPORT_MAIN,
        user_type=UserType.EMPLOYEE,
        title="Рапорт — часть основного отпуска (+ дополнительные за выслугу)",
        template_name="raport_main.docx",
        subject="часть основного отпуска",
        glue=True,
        road_days=True,
        extras=RAPORT_EXTRAS,
    ),
    DocumentSpec(
        document_type=DocumentType.RAPORT_IRREGULAR,
        user_type=UserType.EMPLOYEE,
        title="Рапорт — дополнительный отпуск за ненормированный служебный день",
        template_name="raport_irregular.docx",
        subject="дополнительный отпуск за ненормированный служебный день",
        road_days=True,
        extras=RAPORT_EXTRAS,
    ),
    DocumentSpec(
        document_type=DocumentType.RAPORT_ABROAD,
        user_type=UserType.EMPLOYEE,
        title="Рапорт — выезд за границу",
        template_name="raport_abroad.docx",
        subject="разрешение на выезд за границу",
        requires_days=False,
        requires_place=True,
    ),
    DocumentSpec(
        document_type=DocumentType.RAPORT_RESCHEDULE,
        user_type=UserType.EMPLOYEE,
        title="Рапорт — перенос отпуска в графике",
        template_name="raport_reschedule.docx",
        subject="перенос отпуска в графике",
        requires_days=False,
    ),
    # ---------- Работник (гражданский персонал) -> заявления ----------
    DocumentSpec(
        document_type=DocumentType.ZAYAVLENIE_PAID,
        user_type=UserType.WORKER,
        title="Заявление — отпуск с сохранением заработной платы",
        template_name="zayavlenie_paid.docx",
        subject="отпуск с сохранением заработной платы",
        extras=(
            ("mathelp", DocumentType.ZAYAVLENIE_MATHELP),
            ("reschedule", DocumentType.ZAYAVLENIE_RESCHEDULE),
        ),
    ),
    DocumentSpec(
        document_type=DocumentType.ZAYAVLENIE_UNPAID,
        user_type=UserType.WORKER,
        title="Заявление — отпуск без сохранения заработной платы",
        template_name="zayavlenie_unpaid.docx",
        subject="отпуск без сохранения заработной платы",
        extras=(("reschedule", DocumentType.ZAYAVLENIE_RESCHEDULE),),
    ),
    DocumentSpec(
        document_type=DocumentType.ZAYAVLENIE_MATHELP,
        user_type=UserType.WORKER,
        title="Заявление — материальная помощь",
        template_name="zayavlenie_mathelp.docx",
        subject="материальная помощь",
        requires_dates=False,
        requires_days=False,
    ),
    DocumentSpec(
        document_type=DocumentType.ZAYAVLENIE_RESCHEDULE,
        user_type=UserType.WORKER,
        title="Заявление — перенос отпуска в графике",
        template_name="zayavlenie_reschedule.docx",
        subject="перенос отпуска в графике",
        requires_days=False,
    ),
)

DOCUMENTS_BY_TYPE: dict[DocumentType, DocumentSpec] = {s.document_type: s for s in DOCUMENTS}


def get_spec(document_type: DocumentType) -> DocumentSpec:
    return DOCUMENTS_BY_TYPE[document_type]


def validate_payload(payload: DocumentGenerateRequest) -> DocumentSpec:
    """Проверить запрос на генерацию и вернуть описание бланка."""
    spec = get_spec(payload.document_type)

    if payload.user_type != spec.user_type:
        raise ValueError(
            f"Документ «{spec.title}» доступен только для типа пользователя "
            f"«{spec.user_type.value}»"
        )
    if payload.header_id is None:
        raise ValueError("Не выбрана шапка «Кому» — список шапок задаётся в админке")
    if not payload.full_name.strip():
        raise ValueError("Не указаны ФИО заявителя")
    if spec.requires_dates and payload.start_date is None:
        raise ValueError("Не указана дата начала отпуска")

    if spec.document_type is DocumentType.RAPORT_MAIN:
        if not payload.has_main and not payload.has_seniority:
            raise ValueError(
                "Выберите вид отпуска: основной и/или дополнительный за выслугу"
            )
        if payload.has_main and not payload.days:
            raise ValueError("Не указано количество дней основного отпуска")
        if payload.has_seniority and not payload.seniority_days:
            raise ValueError("Не указано количество дней отпуска за выслугу")
    elif spec.requires_days and not payload.days:
        raise ValueError("Не указано количество дней отпуска")

    if spec.requires_place and not payload.place.strip():
        raise ValueError("Не указано место проведения отпуска (страна при выезде за границу)")
    return spec
