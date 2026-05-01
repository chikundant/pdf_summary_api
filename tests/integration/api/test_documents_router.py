# def test_upload_rejects_non_pdf(client):
#     response = client.post(
#         "/api/upload",
#         files={"file": ("note.txt", b"hello", "text/plain")},
#     )
#     assert response.status_code == 400
#     assert response.json()["detail"] == "Not supported file format"


# def test_upload_returns_summary_for_pdf(uploaded):
#     assert uploaded["filename"] == "dmytro_chikunda_CV.pdf"
#     assert uploaded["summary"].strip()
#     assert uploaded["id"]


# def test_history_includes_uploaded_document(client, uploaded):
#     response = client.get("/api/history")
#     assert response.status_code == 200
#     documents = response.json()
#     assert any(d["id"] == uploaded["id"] for d in documents)
