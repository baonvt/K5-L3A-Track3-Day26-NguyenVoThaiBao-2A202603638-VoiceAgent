# Báo cáo nộp bài — Day 26 Voice Agent

## Người nộp

- Họ tên: **Nguyễn Võ Thái Bảo**.
- MSSV: **2A202603638**.
- Lớp: **L3A**; làm cá nhân.
- Domain: **Git cơ bản cho sinh viên — Git Bạn Đồng Hành**.
- Repo: [baonvt / VoiceAgent](https://github.com/baonvt/K5-L3A-Track3-Day26-NguyenVoThaiBao-2A202603638-VoiceAgent).

## Kết quả và bằng chứng

| Hạng mục | Kết quả |
| --- | --- |
| KB | 20 mục, mỗi mục dẫn nguồn Git chính thức |
| Retrieval offline | 25/25, trong đó 5 câu ngoài phạm vi |
| Voice test v1 (eSpeak) | 20/25 đúng ý: 15/20 trong phạm vi, 5/5 từ chối |
| Source grounding | 25/25 lời phát ra khớp nguồn hoặc câu từ chối |
| LLM availability trong bộ cuối | 4 lượt dùng tool/LLM, 21 lượt dự phòng KB khi provider lỗi |
| Tuning | 4 cấu hình × 5 câu thật, cùng thứ tự |
| Test / lint cục bộ | 68 passed trong Docker/Linux; Ruff đạt |
| Bonus C | Observer latency + mean/p90 CLI + test chống đếm trùng |

Tài liệu chi tiết: [kiến trúc](../ARCHITECTURE.md), [đánh giá](../docs/EVALUATION.md),
[số liệu tổng hợp](metrics.json). CI chạy bằng workflow
[quality](https://github.com/baonvt/K5-L3A-Track3-Day26-NguyenVoThaiBao-2A202603638-VoiceAgent/actions/workflows/quality.yml).
Các lượt fallback được công khai, không trình bày như LLM đã trả lời thành công.

## Video demo v2 (bản mới để nộp)

[Xem video trên Google Drive](https://drive.google.com/file/d/19jn7RsY9VPhJj0ioC9distjPOjD7kitq/view)
— đã tải lên và đặt **Bất kỳ ai có đường liên kết · Người xem**.

File **logs/day26-voice-agent-demo-v2.mp4**, dài **1 phút 23.6 giây**, giọng
`vi-VN-HoaiMyNeural` tốc độ 0.97, thay giọng eSpeak của v1. Tổng hợp nguyên đoạn
và cache TTS theo text/voice/speed; STT, tool, grounding và ngắt lời vẫn chạy thật.
255 ảnh tab thật được giữ theo timestamp, encode H.264 10 fps / AAC stereo.
Giảm mức trộn, chừa headroom; peak giải mã 0.7524, **0 mẫu clipping**.
Ba tình huống vẫn gồm câu tạo nhánh, từ chối giá vàng và ngắt câu conflict bằng
câu tạo nhánh. Conflict dùng dự phòng KB do LLM timeout, được hiển thị rõ.
Metadata/hash: [demo-metadata-v2.json](demo-metadata-v2.json).

![Ảnh giao diện demo v2 thật](demo-ui-v2.jpg)

## Video demo v1 (bằng chứng lịch sử)

Đã tạo video cục bộ **logs/day26-voice-agent-demo.mp4**, khoảng **1 phút 50.6 giây**,
có hình tab thật và âm thanh của ứng dụng. Có ba tình huống:

1. Hỏi tạo nhánh → trả lời `git switch -c` theo tài liệu.
2. Hỏi giá vàng → từ chối vì ngoài KB.
3. Hỏi conflict, rồi phát câu tạo nhánh khi bot đang nói → bot dừng câu cũ và trả lời câu mới.

Video ghép 106 ảnh chụp tab theo timestamp với âm thanh thu trực tiếp từ ứng dụng;
frame được giữ giữa các lần chụp (mục tiêu khoảng 2 ảnh/giây, encode 10 fps). Giữ các
khoảng im lặng theo timestamp audio để không làm lệch hội thoại. Không tạo lời bot,
transcript hoặc latency giả trong video. Câu người hỏi là giọng tổng hợp Edge,
không phải một người đang nói vào micro. Metadata, thời lượng và SHA-256 nằm trong
[demo-metadata.json](demo-metadata.json). Không commit video/audio theo quy định lab.

Video v1 giữ ở máy để đối chiếu; dùng liên kết Drive của **v2** ở trên để nộp.

![Ảnh giao diện demo thật](demo-ui.jpg)

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| OpenAI Codex | Đọc đề, biên soạn KB tiếng Việt từ nguồn chính thức, sửa code, viết test, chạy CLI/Docker, thao tác trình duyệt, phân tích log và tổng hợp báo cáo |
| gpt-4o-mini qua gateway OpenAI-compatible | Model LLM của agent: lựa chọn truy vấn/gọi tool; GroundingGuard chỉ cho nội dung nguồn đi tới TTS |
| Whisper small / faster-whisper | STT thực tế trên audio đầu vào |
| Edge TTS | Giọng hỏi tổng hợp; giọng bot neural HoaiMy trong demo v2, có cache audio hoàn tất |
| eSpeak NG | TTS offline của bộ đánh giá/tuning và video v1 |

Các số đo được lấy từ chương trình đang chạy, không yêu cầu AI tự viết ra một bảng
latency. Script thống kê đọc file benchmark thực, kiểm tra đủ 25 câu và ít nhất
ba cấu hình/năm câu, lưu hash dữ liệu gốc. Bộ cuối có năm ca sai ý và nhiều lượt
provider lỗi; các ca này vẫn được ghi đầy đủ trong EVALUATION.

## Trạng thái submission

- Đã chuẩn bị code, test, KB, eval, tuning, báo cáo, ảnh và video cục bộ.
- `.env`, API key, model cache, audio, video và transcript thô bị loại khỏi Git.
- Video v2 đã tải lên Drive và bật quyền xem bằng liên kết.
- `voice-agent submission-check`: tất cả mục đạt, báo “Sẵn sàng nộp bài”.
- **Chưa nộp link repo lên LMS trong phiên này.**

Đây là trạng thái thực tế; không đồng nghĩa đã hoàn thành nộp bài trên LMS.
