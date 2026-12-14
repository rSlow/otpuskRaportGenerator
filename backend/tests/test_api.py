"""Интеграционные тесты API через TestClient (изолированная БД и шаблоны)."""


def _base(header_id: int, **overrides) -> dict:
    payload = {
        "document_type": "raport_main",
        "user_type": "employee",
        "header_id": header_id,
        "approver": "Заместитель начальника",
        "position": "командир отделения",
        "rank": "сержант внутренней службы",
        "full_name": "Иванов Иван Иванович",
        "start_date": "2027-03-01",
        "days": 15,
        "place": "г. Сочи",
        "road_days": True,
        "already_used_glue_days": 0,
    }
    payload.update(overrides)
    return payload


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_documents_matrix(client):
    response = client.get("/api/documents")
    assert response.status_code == 200
    documents = response.json()
    assert len(documents) == 8

    main = next(item for item in documents if item["document_type"] == "raport_main")
    assert main["template_available"] is True
    assert [extra["key"] for extra in main["extras"]] == ["abroad", "reschedule"]

    unpaid = next(item for item in documents if item["document_type"] == "zayavlenie_unpaid")
    assert [extra["key"] for extra in unpaid["extras"]] == ["reschedule"]


def test_public_headers_only_active(client, header_id):
    response = client.get("/api/headers")
    assert response.status_code == 200
    ids = [item["id"] for item in response.json()]
    assert header_id in ids


def test_duplicate_holiday_rejected(client, holiday):
    response = client.post(
        "/api/admin/holidays", json={"date": "2027-03-08", "name": "дубль"}
    )
    assert response.status_code == 400


def test_approvers_crud_and_public_list(client):
    created = client.post(
        "/api/admin/approvers",
        json={
            "position": "Врио заместителя начальника университета –",
            "full_name": "С.А. Савченко",
            "is_active": True,
        },
    )
    assert created.status_code == 201, created.text
    approver = created.json()

    public = client.get("/api/approvers").json()
    assert any(item["id"] == approver["id"] for item in public)

    updated = client.put(
        f"/api/admin/approvers/{approver['id']}",
        json={
            "position": approver["position"],
            "full_name": "С.А. Савченко",
            "is_active": False,
        },
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["is_active"] is False

    public_after = client.get("/api/approvers").json()
    assert all(item["id"] != approver["id"] for item in public_after)

    assert client.delete(f"/api/admin/approvers/{approver['id']}").status_code == 204


def test_calculate_glue(client, holiday):
    response = client.post(
        "/api/calculate",
        json={"start_date": "2027-03-01", "days": 15, "already_used_glue_days": 0},
    )
    assert response.status_code == 200, response.text
    calc = response.json()
    assert calc["weekend_days"] == 4
    assert calc["holiday_days"] == 1
    assert calc["glue_days"] == 5
    assert calc["final_end_date"] == "2027-03-20"


def test_generate_docx(client, header_id):
    response = client.post("/api/generate", json=_base(header_id))
    assert response.status_code == 200, response.text
    assert response.content[:2] == b"PK"
    disposition = response.headers["content-disposition"]
    assert "raport_main_ivanov" in disposition


def test_generate_missing_template_returns_409(client, header_id):
    payload = _base(
        header_id, document_type="zayavlenie_paid", user_type="worker", rank=""
    )
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 409, response.text
    assert "zayavlenie_paid.docx" in response.json()["detail"]


def test_generate_wrong_user_type_returns_400(client, header_id):
    response = client.post("/api/generate", json=_base(header_id, user_type="worker"))
    assert response.status_code == 400, response.text


def test_abroad_requires_place(client, header_id):
    payload = _base(header_id, document_type="raport_abroad", place="")
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 400, response.text


def test_preview_returns_rendered_text(client, header_id):
    response = client.post("/api/preview", json=_base(header_id))
    assert response.status_code == 200, response.text
    preview = response.json()
    assert preview["available"] is True
    text = "\n".join(preview["paragraphs"])
    assert "Иванов Иван Иванович" in text
    assert "«20» марта 2027 г." in text


def test_raport_requires_vacation_category(client, header_id):
    payload = _base(header_id, has_main=False, has_seniority=False)
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 400, response.text
    assert "вид отпуска" in response.json()["detail"]


def test_raport_seniority_only_allowed(client, header_id):
    payload = _base(
        header_id, has_main=False, has_seniority=True, seniority_days=10
    )
    response = client.post("/api/generate", json=payload)
    assert response.status_code == 200, response.text


def test_preview_tolerates_empty_form(client):
    """Живой предпросмотр рендерит шаблон, даже если поля ещё не заполнены."""
    response = client.post(
        "/api/preview",
        json={
            "document_type": "raport_main",
            "user_type": "employee",
            "full_name": "",
            "header_id": None,
        },
    )
    assert response.status_code == 200, response.text
    preview = response.json()
    assert preview["available"] is True
    assert preview["paragraphs"]


def test_preview_file_returns_docx(client):
    response = client.post(
        "/api/preview-file",
        json={"document_type": "raport_main", "user_type": "employee"},
    )
    assert response.status_code == 200, response.text
    assert response.content[:2] == b"PK"


def test_generate_still_requires_full_name(client, header_id):
    response = client.post("/api/generate", json=_base(header_id, full_name=""))
    assert response.status_code == 400, response.text


def test_bundle_returns_zip(client, header_id):
    documents = [
        _base(header_id),
        _base(header_id, document_type="raport_abroad"),
    ]
    response = client.post("/api/generate-bundle", json={"documents": documents})
    assert response.status_code == 200, response.text
    assert response.content[:2] == b"PK"
