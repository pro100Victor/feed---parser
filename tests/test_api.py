import json

import pytest
from fastapi.testclient import TestClient

from src import main


CSV_DATA = (
    "offer_id;hotel_code;hotel_name;stars;country;region;checkin;"
    "nights;board;adults;children;price;currency\n"
    "AN-1;H1;Hotel One;5;Турция;Белек;2026-09-01;7;AI;2;0;100.50;RUB\n"
    "AN-1;H2;Hotel Two;4;Турция;Анталья;2026-09-02;8;BB;2;1;200;RUB\n"
    "AN-2;H3;Hotel Three;4;Турция;Белек;2026-09-03;7;AI;2;0;abc;RUB\n"
)


@pytest.fixture
def client(tmp_path, monkeypatch):
    upload_dir = tmp_path / "uploads"
    output_dir = tmp_path / "output"
    upload_dir.mkdir()
    output_dir.mkdir()
    monkeypatch.setattr(main, "UPLOAD_DIR", upload_dir)
    monkeypatch.setattr(main, "OUTPUT_DIR", output_dir)

    with TestClient(main.app) as test_client:
        yield test_client, upload_dir, output_dir


def test_full_csv_api_flow(client):
    test_client, upload_dir, output_dir = client

    upload = test_client.post(
        "/upload",
        files={"file": ("offers.csv", CSV_DATA.encode("utf-8"), "text/csv")},
    )
    assert upload.status_code == 200
    file_id = upload.json()["file_id"]
    assert upload.json()["filename"] == "offers.csv"

    process = test_client.post(f"/process/{file_id}")
    assert process.status_code == 200
    result = process.json()
    assert result["total_read"] == 3
    assert result["valid_count"] == 1
    assert result["rejected_count"] == 2
    assert result["duplicate_count"] == 1
    assert result["summary_file"].startswith(f"summary_{file_id}_")

    valid_data = json.loads(
        (output_dir / result["valid_file"]).read_text(encoding="utf-8")
    )
    assert valid_data[0]["price"] == 100.50

    summary = test_client.get(f"/result/{file_id}")
    assert summary.status_code == 200
    assert summary.json()["file_id"] == file_id

    download = test_client.get(f"/download/summary/{file_id}")
    assert download.status_code == 200

    delete = test_client.delete(f"/file/{file_id}")
    assert delete.status_code == 200
    assert not list(upload_dir.iterdir())
    assert not list(output_dir.iterdir())


def test_upload_rejects_unknown_extension(client):
    test_client, _, _ = client

    response = test_client.post(
        "/upload",
        files={"file": ("offers.txt", b"text", "text/plain")},
    )

    assert response.status_code == 400


def test_invalid_file_id_is_rejected(client):
    test_client, _, _ = client

    assert test_client.post("/process/not-a-uuid").status_code == 400
    assert test_client.get("/download/unknown/not-a-uuid").status_code == 400


def test_missing_valid_uuid_returns_not_found(client):
    test_client, _, _ = client
    file_id = "00000000-0000-0000-0000-000000000001"

    assert test_client.post(f"/process/{file_id}").status_code == 404
    assert test_client.get(f"/result/{file_id}").status_code == 404
    assert test_client.get(f"/download/summary/{file_id}").status_code == 404
