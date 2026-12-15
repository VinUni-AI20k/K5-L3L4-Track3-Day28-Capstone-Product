# Thành viên và phân công · Day 28 Track 3

- Tên nhóm: Nhom456
- Mã nhóm (ghi giống hệt trong `TEAM.txt`): NHOM456

| Họ và tên | MSHV | Vai | Phần việc |
| --- | --- | --- | --- |
| Dỗ Duy Tùng | 03844 | P1 (Trưởng hợp đồng) | Dẫn CP1: viết `starter/contracts.py` (5 ranh giới × ca đúng/thiếu/độc), chạy `run.py contracts` bản v0, điền mục 2 `REPORT.md`, review diff CP4, viết `INDIVIDUAL/<MSHV>.md` |
| Nguyễn Phan Tuấn Đức | 03818 | P2 (Trưởng đo) | Dẫn CP2 & CP4 so cặp: viết `starter/full_chain.py` (pass@1, pass^k, Wilson CI, chi phí, p95) và `starter/compare.py` (bảng 2×2, McNemar, manifest), theo dõi số trước/sau, viết `INDIVIDUAL/<MSHV>.md` |
| Huỳnh Văn Cường | 03866 | P3 (Trưởng quy lỗi) | Dẫn CP3: viết `starter/attribution.py` (`tag_failure`, `failure_table`, `first_fix`, `failures_by_kind`), lập bảng quy lỗi bản v0 & thứ tự sửa, điền mục 4 `REPORT.md`, viết `INDIVIDUAL/<MSHV>.md` |
| Nguyễn Lâm Tùng | 03854 | P4 (Trưởng sửa sản phẩm) | Dẫn CP4: phân tích & sửa 5 lỗi B1–B5 và 5 nhóm ca biên trong `product/*.py` (mỗi lỗi 1 commit theo `first_fix`, chạy lại `run.py all` sau từng lỗi), viết `INDIVIDUAL/<MSHV>.md` |
| Nguyễn Tùng Dương | 03850 | P5 (Trưởng hồ sơ, demo & điều phối) | Dẫn CP0, CP5, CP6: khởi tạo slice (`gen-data`, `init-report`), giữ giờ & gắn tag `quyloi-d28`/`nop-d28`, viết `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`, điều phối demo & nộp bài, viết `INDIVIDUAL/<MSHV>.md` |

| Mã | Vai | Dẫn chặng | Việc chính |
| --- | --- | --- | --- |
| P1 | Trưởng hợp đồng | CP1 (15–55′) | `starter/contracts.py`; mỗi ranh giới có ca đúng, thiếu, độc |
| P2 | Trưởng đo | CP2, CP4 so cặp | `starter/full_chain.py`, `starter/compare.py`; mọi số có k, n, CI |
| P3 | Trưởng quy lỗi | CP3 (90–125′) | `starter/attribution.py`; bảng nhãn trước/sau, lý do chọn chỗ sửa |
| P4 | Trưởng sửa sản phẩm | CP4 (125–170′) | `product/*.py`; mỗi lỗi một commit, chạy lại `all` sau mỗi lỗi |
| P5 | Trưởng hồ sơ và demo, điều phối | CP0, CP5, CP6 | `starter/readiness.py`, `READINESS.md`, `DEMO_SCRIPT.md`; giữ giờ và tag |

Nhóm 4 người: P2 kiêm P5. Nhóm 3 người: P1 kiêm P3, P2 kiêm P5. Ở CP4, cả nhóm cùng đọc bảng quy lỗi; P4 sửa, một người khác đọc lại diff trước khi commit.

Điền tệp này trước phút 15. Cột MSHV chỉ ghi chữ số: `submit-check` dùng nó để tìm `submission/INDIVIDUAL/<MSHV>.md` của từng người, và chữ số cuối chọn lát cắt phân tích cá nhân.
