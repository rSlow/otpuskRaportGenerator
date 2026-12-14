"""Публичные эндпоинты: справочник шапок, расчёт дней, генерация и предпросмотр."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Response
from jinja2 import TemplateError
from sqlalchemy.orm import Session

from ..database import get_db
from ..documents.generator import (
    DOCX_MIME,
    ZIP_MIME,
    TemplateNotAvailableError,
    build_bundle,
    extract_paragraphs,
    render_document,
)
from ..documents.registry import DOCUMENTS, DOCUMENTS_BY_TYPE, validate_payload
from ..models import Approver, Header, Holiday
from ..schemas import (
    ApproverOut,
    DocumentBundleRequest,
    DocumentGenerateRequest,
    DocumentInfo,
    DocumentPreviewResponse,
    HeaderOut,
    VacationCalcRequest,
    VacationCalcResponse,
)
from ..vacation_logic import calculate_vacation

router = APIRouter(tags=["documents"])


def _content_disposition(filename: str) -> str:
    """RFC 5987: ASCII-имя + UTF-8 имя для корректных кириллических названий."""
    ascii_name = filename.encode("ascii", "ignore").decode() or "document.docx"
    return f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename)}"


def _get_header(payload: DocumentGenerateRequest, db: Session) -> Header:
    header = db.get(Header, payload.header_id) if payload.header_id else None
    if header is None:
        raise HTTPException(400, "Выберите шапку «Кому» — список задаётся в админке")
    return header


def _calc_for(
    payload: DocumentGenerateRequest, holidays: set[date]
) -> VacationCalcResponse | None:
    """Приклеивание дней считается только для основного отпуска сотрудников."""
    spec = DOCUMENTS_BY_TYPE[payload.document_type]
    if not spec.glue or payload.start_date is None or not payload.days:
        return None
    return calculate_vacation(
        start_date=payload.start_date,
        days=payload.days,
        holidays=holidays,
        already_used_glue_days=payload.already_used_glue_days,
    )


def _render(
    payload: DocumentGenerateRequest,
    db: Session,
    *,
    strict: bool = True,
    tab_lines: bool = False,
) -> tuple[bytes, str]:
    if strict:
        try:
            validate_payload(payload)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        header: object = _get_header(payload, db)
    else:
        # Живой предпросмотр: шапка может быть ещё не выбрана, поля — пустыми
        header = (
            db.get(Header, payload.header_id) if payload.header_id else None
        ) or SimpleNamespace(position="", rank="", full_name="")

    holidays = {h.date for h in db.query(Holiday).all()}
    calc = _calc_for(payload, holidays)
    try:
        return render_document(
            payload,
            header,
            calc,
            holidays,
            validate=strict,
            tab_lines=tab_lines,
        )
    except TemplateNotAvailableError as exc:
        raise HTTPException(409, str(exc)) from exc
    except TemplateError as exc:
        raise HTTPException(422, f"Ошибка в шаблоне: {exc}") from exc


@router.get("/headers", response_model=list[HeaderOut])
def list_active_headers(db: Session = Depends(get_db)):
    """Активные шапки «Кому» для формы (публично, без авторизации)."""
    return db.query(Header).filter(Header.is_active.is_(True)).order_by(Header.id).all()


@router.get("/approvers", response_model=list[ApproverOut])
def list_active_approvers(db: Session = Depends(get_db)):
    """Активные согласующие для формы (публично, без авторизации)."""
    return (
        db.query(Approver)
        .filter(Approver.is_active.is_(True))
        .order_by(Approver.id)
        .all()
    )


@router.get("/documents", response_model=list[DocumentInfo])
def list_documents():
    """Матрица документов и статус загрузки шаблонов (для фронтенда)."""
    return [
        DocumentInfo(
            document_type=spec.document_type,
            user_type=spec.user_type,
            title=spec.title,
            subject=spec.subject,
            template_name=spec.template_name,
            template_available=spec.template_available,
            glue=spec.glue,
            road_days=spec.road_days,
            requires_days=spec.requires_days,
            extras=spec.extra_infos(),
        )
        for spec in DOCUMENTS
    ]


@router.post("/calculate", response_model=VacationCalcResponse)
def calculate(payload: VacationCalcRequest, db: Session = Depends(get_db)):
    """Рассчитать период отпуска с приклеенными выходными/праздниками."""
    holidays = {h.date for h in db.query(Holiday).all()}
    try:
        return calculate_vacation(
            start_date=payload.start_date,
            days=payload.days,
            holidays=holidays,
            already_used_glue_days=payload.already_used_glue_days,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/generate")
def generate_document(payload: DocumentGenerateRequest, db: Session = Depends(get_db)):
    """Сгенерировать один .docx по шаблону."""
    content, filename = _render(payload, db)
    return Response(
        content,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": _content_disposition(filename)},
    )


@router.post("/preview", response_model=DocumentPreviewResponse)
def preview_document(payload: DocumentGenerateRequest, db: Session = Depends(get_db)):
    """Точный предпросмотр: текст из сгенерированного .docx.

    Если шаблона нет — available=false, фронт показывает свой макет.
    """
    spec = DOCUMENTS_BY_TYPE[payload.document_type]
    if not spec.template_available:
        return DocumentPreviewResponse(
            available=False,
            message=f"Шаблон {spec.template_name} ещё не загружен",
        )
    try:
        content, filename = _render(payload, db, strict=False)
    except HTTPException as exc:
        return DocumentPreviewResponse(available=False, message=str(exc.detail))
    return DocumentPreviewResponse(
        available=True,
        filename=filename,
        paragraphs=extract_paragraphs(content),
    )


@router.post("/preview-file")
def preview_document_file(payload: DocumentGenerateRequest, db: Session = Depends(get_db)):
    """Готовый .docx для визуального предпросмотра (без строгой валидации).

    Фронт рендерит этот файл через docx-preview, поэтому сохраняются
    выравнивание, шрифты и отступы бланка.
    """
    content, filename = _render(payload, db, strict=False, tab_lines=True)
    return Response(
        content,
        media_type=DOCX_MIME,
        headers={"Content-Disposition": f"inline; filename=\"{filename}\""},
    )


@router.post("/generate-bundle")
def generate_bundle(payload: DocumentBundleRequest, db: Session = Depends(get_db)):
    """Все выбранные бланки одним zip-архивом."""
    files: list[tuple[bytes, str]] = []
    missing: list[str] = []

    for item in payload.documents:
        try:
            files.append(_render(item, db))
        except HTTPException as exc:
            if exc.status_code != 409:
                raise
            missing.append(f"{item.document_type.value}: {exc.detail}")

    if not files:
        raise HTTPException(409, "Ни один шаблон не загружен. " + " ".join(missing))

    return Response(
        build_bundle(files, missing),
        media_type=ZIP_MIME,
        headers={"Content-Disposition": _content_disposition("otpusk_documents.zip")},
    )

