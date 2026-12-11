# LONG-REV v1.0 — nghiên cứu phục hồi dấu tiếng Việt
Long Ngo · Chữ không dấu · 2026
## Hai hợp đồng
- Inference: y*=argmax P(y|x), với LONG(y)=LONG(x); không khẳng định y là bản gốc. Dùng engine Underthesea bigram/Viterbi hiện hữu, hoặc Nôm HF API tùy chọn. Giữ nguyên UI và model upstream.
- Exact: encode(s)=(folded,patches); decode(encode(s))=NFC(s) cho chuỗi Unicode scalar hợp lệ. Không áp dụng ASCII clean hiện hữu, không NFKD, không loại emoji hoặc dấu câu. Không bảo đảm byte gốc NFD. NFC theo UAX #15: https://unicode.org/reports/tr15/.
## Giao thức
JSON format LONG-REV-1; folded là Unicode; patches là [offset, original scalar] sắp tăng, không trùng; offset tính theo Unicode scalar (không UTF-16). Mỗi original scalar phải nằm trong 134 mục ánh xạ và fold trực tiếp về ký tự tại offset. Decoder kiểm tra NFC và fold lại. pack/unpack bổ sung SHA-256 UTF-8 của văn bản NFC để phát hiện thiếu/sai patch hoặc sai bản folded. SHA không phải chữ ký, không bảo mật nội dung, không chống người sửa gói rồi tính lại hash.
Không yêu cầu folded tự nó là NFC: một số chuỗi dấu kết hợp bất thường có thể không còn NFC sau ánh xạ. Không normalize folded khi giải mã.
## Tối ưu nghiên cứu
Cần phân biệt số biến thể ký tự (a/o:18; e/u:12; i/y:6; d:2) và biến thể âm tiết hợp lệ. H(Y|X)>0 nếu có va chạm thực sự. Với k ứng viên đồng khả năng cần ceil(log2 k) bit cho mã độ dài cố định; có thể mã hóa entropy theo phân bố có điều kiện. JSON sparse hiện tại không phải codec nén; có thể lớn hơn gốc. Hướng sau: delta-varint, mixed radix, 3 trit cho tối đa 27 ứng viên, range coder, chỉ lưu ngoại lệ so với predictor được đóng băng version/model/hash. Không được bỏ sidecar vì confidence cao nếu yêu cầu exact.
## Nghiên cứu mô hình
Tài liệu tham khảo người dùng: AIVIVN Challenge 3, 2.406.450 câu, LSTM+BiLSTM 1.619.655 tham số, validation 98,54%, kết quả cuộc thi 93,693% do tác giả báo cáo, chưa tái lập. Không so sánh trực tiếp các metric. Sửa eval thành json.loads; chia theo tài liệu trước sinh 5-gram; padding mask; không cắt 30 ký tự cứng; bảo toàn khoảng trắng, case, số, URL.
Baseline hiện hữu: 13.563 unigram, 224.993 bigram (xem site/SOURCES.md). Tiếp theo trigram/5-gram với smoothing; mô hình tiny BiLSTM/Transformer phân loại ký tự theo nhóm ứng viên thay vì sinh tự do. Đánh giá CER, syllable error rate, exact sentence match, OOV, coverage-risk, p50/p95, RSS, bytes. Dùng Vcorplus/Wikipedia sau kiểm tra license, nguồn và split độc lập; no test leakage. Chưa huấn luyện mô hình mới.
## SDK
Browser/Node 22: site/reversible/core.mjs (encode/decode, pack/unpack).
Run: node site/reversible/test.mjs. Demo: site/reversible/index.html (HTTP localhost hoặc HTTPS). 
Upstream LONG-VN-FOLD 1.0.0: https://github.com/xulytiengviet/thuattoanlong/tree/424c9b55dabf0c52bd3eec92490867f864e2a689 (MIT notice retained). Existing repo Apache-2.0 preserved.

Python SDK: examples/long_rev.py; test `python examples/test_long_rev.py`. Shared JSON GOLD and SHA-256 protocol. Generate supervised pairs with `python training/diacritic/prepare_long_pairs.py corpus.jsonl output` (new output files only). 80/10/10 deterministic split by stable document ID, before generating line pairs; near-duplicate documents with different IDs still require deduplication before this step. Training and real-world evaluation are not included in this commit.
