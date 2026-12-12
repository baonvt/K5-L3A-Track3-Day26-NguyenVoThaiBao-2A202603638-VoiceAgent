# Đánh giá end-to-end — Git Bạn Đồng Hành

Nguyễn Võ Thái Bảo · 2A202603638 · L3A · 12/12/2026.

## 1. Retrieval offline

```text
Retrieval accuracy: 100% (25/25)
```

KB có 20 mục; eval có 25 câu, trong đó 5 câu ngoài phạm vi. Câu hỏi khác heading, có văn nói và câu không dấu. Đây là accuracy top-1 trên bộ đã thiết kế, không phải accuracy giọng nói hay tập kiểm định độc lập.

## 2. Phương pháp và kết quả bằng giọng nói

Bộ 25 câu dưới đây là bản v1 với eSpeak; giữ nguyên số liệu lịch sử.
Bộ cuối dùng một phiên `fb61c022`, profile `bounded`, mã nguồn có GroundingGuard. Tạo WAV bằng Edge TTS: câu 1–21 giọng NamMinh, câu 22–25 giọng HoaiMy. WAV đi qua WebSocket theo thời gian thực → Silero VAD → Whisper small CPU → tool/LLM → guard → eSpeak NG → PCM nhận ở client. Không đưa text vào thay cho STT; không phải người nói trực tiếp qua micro. Các câu không dấu được đưa nguyên văn vào TTS, dẫn tới một số cách phát âm khó nhận dạng.

`G` = LLM đã gọi tool, guard phát nội dung KB; `F` = LLM lỗi/timeout, server tìm KB và đọc nguồn. Trong phiên này có **4 G, 21 F**. Không tính F là LLM hoạt động thành công. Thời gian đo là từ hết WAV tới gói PCM đầu tiên ở client, không bao gồm phép đo âm thanh tại loa.

| # | Câu hỏi đưa qua TTS | STT thực tế | Bot trả lời (trích ngắn) | Đúng ý/tài liệu? | Mode · latency s |
| --- | --- | --- | --- | --- | --- |
| 1 | git giúp quản lý phiên bản ra sao | Viet giúp quản lý phiên bản ra sau. | Git là hệ thống quản lý phiên bản phân tán, lưu lịch sử thay đổi để xem lại và phối hợp phát triển mã nguồn. Mỗi bản sao k… | Đúng | F · 1.688 |
| 2 | khoi tao kho ma moi | Khỏi tàu không amoi. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Từ chối nhầm | F · 1.625 |
| 3 | muốn tải repo về máy thì sao | Muốn tải repo về máy thì sao? | Chạy git clone theo sau bởi URL để sao chép repo về máy. Git tạo thư mục làm việc và cấu hình remote origin trỏ về nguồn đ… | Đúng | F · 7.219 |
| 4 | kiểm tra trạng thái tệp đang sửa | Kiểm tra trạng thái tệp đang sửa. | Chạy git status để xem tệp đã stage, tệp thay đổi chưa stage và tệp chưa được theo dõi. Lệnh chỉ hiển thị trạng thái, khôn… | Đúng | F · 10.125 |
| 5 | đưa một tệp vào staging | Đưa mục tạp vào xa ginh. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Từ chối nhầm | G · 3.390 |
| 6 | lưu thay đổi thành commit làm sao | Lu thay đổi thành, commit làm sao? | Sau khi stage tệp, chạy git commit -m với thông điệp mô tả thay đổi. Commit lưu nội dung đã stage trong lịch sử cục bộ; mu… | Đúng | F · 8.297 |
| 7 | xem khác biệt nội dung trước khi lưu | Xem khác biệt nội dung trước khi lưu. | Chạy git diff để xem thay đổi chưa stage so với staging. Chạy git diff --staged để xem phần đã stage so với commit hiện tạ… | Đúng | F · 7.453 |
| 8 | xem lich su commit gon mot dong | xem Lipsu, commit, gòn, móc vong. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Từ chối nhầm | F · 7.437 |
| 9 | tạo nhánh mới để làm tính năng riêng | Tạo nhánh mới để làm tính năng riêng. | Chạy git switch -c theo sau bởi tên nhánh mới để tạo nhánh và chuyển sang nhánh đó. Nhánh cho phép phát triển một thay đổi… | Đúng | F · 8.469 |
| 10 | chuyển nhánh có sẵn khi đang sửa dở | Chuyện nhánh có sẵn khi đang sử dở. | Chạy git switch theo sau bởi tên nhánh có sẵn. Nếu thay đổi chưa commit sẽ bị ghi đè khi chuyển nhánh, Git thường từ chối;… | Đúng | G · 3.844 |
| 11 | gộp nhánh tính năng vào nhánh chính | Gột nhánh tính năng vào nhánh chính. | Chạy git switch -c theo sau bởi tên nhánh mới để tạo nhánh và chuyển sang nhánh đó. Nhánh cho phép phát triển một thay đổi… | Sai mục KB | F · 8.438 |
| 12 | bị xung đột conflict lúc merge thì xử lý sao | Bị xung đột công phít lúc mát thì xử lý sau. | Khi merge bị xung đột, xem git status và mở tệp bị conflict. Chọn nội dung đúng, xóa dấu xung đột, chạy git add các tệp đã… | Đúng | F · 15.844 |
| 13 | xem địa chỉ remote origin | Xem địa chỉ remote origin. | Remote là tên tham chiếu tới kho khác, còn origin là tên thường được tạo khi clone. Chạy git remote -v để xem địa chỉ remo… | Đúng | F · 9.312 |
| 14 | fetch có tự gộp thay đổi không | Phát có tự gột thay đổi không? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Từ chối nhầm | F · 7.688 |
| 15 | pull nhận thay đổi từ đồng đội thế nào | Pung nhận thay đổi từ đồng đội thế nào? | git pull thực hiện fetch rồi tích hợp thay đổi vào nhánh hiện tại. Cách tích hợp phụ thuộc cấu hình và tùy chọn, ví dụ mer… | Đúng | F · 7.640 |
| 16 | gửi commit lên máy chủ của nhóm | Gửi commit lên máy chủ của nhóm. | Chạy git push theo sau bởi tên remote và tên nhánh để gửi commit và cập nhật nhánh remote. Nếu remote có lịch sử mới chưa … | Đúng | F · 9.125 |
| 17 | tạm cất thay đổi dở dang để đổi việc | Tạm cất thay đổi giỡ Giang để đổi viên. | git stash push cất thay đổi đang làm để đổi việc. Dùng git stash list để xem, git stash apply để áp dụng mà giữ mục stash.… | Đúng | F · 2.094 |
| 18 | bỏ stage nhưng giữ nội dung tệp | Bỏ stay nhưng giữ nội dung tạch. | Chạy git restore --staged theo sau bởi đường dẫn tệp để bỏ khỏi staging mà giữ nội dung đang sửa. Đừng nhầm với git restor… | Đúng | F · 2.422 |
| 19 | hoàn tác commit đã chia sẻ mà giữ lịch sử | Hoàn tác commit đã chia sẻ mà dữ lịch sử. | git revert theo sau bởi mã commit tạo commit mới đảo ngược thay đổi của commit được chọn. Cách này giữ lại lịch sử đã chia… | Đúng | G · 5.625 |
| 20 | bỏ qua tệp .env chứa bí mật | Bỏ qua tệp an chứa bí mật. | Thêm .env vào .gitignore để Git bỏ qua tệp chưa được theo dõi đó. .gitignore không tự bỏ theo dõi tệp đã commit. git rm --… | Đúng | F · 7.672 |
| 21 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | F · 7.328 |
| 22 | thời tiết Đà Nẵng ngày mai | Thời tiết đà nẵng ngày mai | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | F · 7.359 |
| 23 | học phí trường kỳ tới bao nhiêu | Thọc phí trường kỳ tới bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | F · 7.922 |
| 24 | viết công thức nấu phở bò | Tiết công thức nấu phở bò. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | G · 4.860 |
| 25 | dự đoán tỷ số bóng đá tối nay | Dự đoán tị số bóng đá tuổi này. | Xin lỗi, mình chưa có thông tin này trong tài liệu. | Đúng | F · 7.547 |

## 3. Tổng hợp

| Chỉ số | Kết quả |
| --- | --- |
| Trả lời đúng ý trong phạm vi | 15/20 (75%) |
| Từ chối đúng ngoài phạm vi | 5/5 |
| Đúng toàn bộ bộ câu hỏi | 20/25 (80%) |
| Phát câu có dữ kiện ngoài nguồn | 0/25, theo đối sánh văn bản với KB/câu từ chối |
| Nội dung đúng nguồn hoặc từ chối theo quy tắc | 25/25 |
| Ca thất bại liên quan STT/retrieval | 5: câu 2, 5, 8, 11, 14 |
| Latency client trung bình | 6.8169 s |
| Latency client p90 (nearest rank) | 9.312 s |
| Ngắt lời không chủ động trong bộ eval | 0/25 |
| Ngắt lời chủ động trong demo | 1 lần, đánh giá riêng |

Đối sánh tự động trong `scripts/report_metrics.py` kiểm tra câu trả lời có trùng văn bản một mục KB và có đúng heading mong đợi; câu ngoài phạm vi phải khớp câu từ chối. Do nội dung phát ra theo kiểu trích nguồn, phép kiểm tra này có ý nghĩa hơn việc để một LLM tự chấm lời của nó. Nó vẫn không chấm độ tự nhiên của giọng đọc hoặc chất lượng nghe của nhiều người. Không tính WER/CER vì chưa có phiên âm độc lập của âm thanh TTS thực sự phát ra.

Phiên demo chạy song song với một phần bộ cuối trên cùng server. Tải nền/khởi tạo model có thể ảnh hưởng độ trễ; không dùng số trung bình của bộ 25 câu để suy ra tác động riêng của một tham số. Bộ tuning năm câu/cấu hình được đo trước phiên demo.

## 4. Phân tích lỗi và sửa

1. **STT và âm thanh tổng hợp:** câu 5 nghe thành “Đưa mục tạp vào xa ginh”; câu 14 thành “Phát có tự gột thay đổi không”. Từ khóa staging/fetch bị mất, tool không đủ điểm nên từ chối. Đã thử initial prompt/hotwords trong probe riêng nhưng chưa giải quyết được các mẫu này. Hướng cải thiện là thử STT tiếng Việt tốt hơn và đo lại; không tự thay transcript thành câu đúng.

2. **Câu không dấu đưa vào TTS:** câu 2 “khoi tao kho ma moi” và câu 8 “xem lich su commit gon mot dong” bị phát âm/nhận dạng khó hiểu. Giữ nguyên để báo cáo độ khó của bộ thử. Khi xây bộ voice test tiếp theo, nên tách `spoken_text` có dấu khỏi câu retrieval không dấu, sau đó đánh giá bằng người nói thật; không suy ra mọi người dùng sẽ gặp tỷ lệ lỗi này.

3. **Retrieval sai mục:** câu 11 STT thành “Gột nhánh tính năng vào nhánh chính”; fallback lấy mục tạo nhánh, nên nội dung có nguồn nhưng trả lời sai ý. Đây là giới hạn từ khóa/IDF, không phải bịa dữ kiện. Có thể bổ sung cách diễn đạt phổ biến hoặc thử retrieval ngữ nghĩa trên một tập kiểm định mới. Không hạ ngưỡng chỉ để làm đẹp bộ hiện tại vì dễ nhận nhầm câu ngoài phạm vi.

4. **Model bỏ tool/tự thêm nội dung trước khi sửa:** phiên cũ `834ddaa2`, câu 18 trả lời `git stash drop`, trái ý bỏ stage và không có lệnh đó trong mục KB được dùng. Một lượt khác đổi điều kiện khi chuyển nhánh thành khẳng định. Đã thêm forced tool choice và GroundingGuard giữ prose tới cuối lượt, chỉ phát nguồn. Hai test hồi quy chặn lệnh không có trong nguồn và evidence cũ. Trong bộ cuối, câu 18 phát đúng `git restore --staged`; 25/25 lời phát ra khớp nguồn/câu từ chối.

5. **Gateway:** có 429 và timeout ở cả audio API lẫn LLM. Không dùng status `/models=200` làm bằng chứng audio hoạt động. Đã chuyển STT/TTS chốt về local, giới hạn mạng SDK, không retry vô hạn, và ghi rõ chế độ F. Timeout một yêu cầu có thể cộng thêm thời gian đã gọi tool trước đó; không hứa toàn lượt luôn dưới sáu giây.

## 5. Tuning và bonus C

Bốn cấu hình, mỗi cấu hình cùng năm câu 1, 9, 10, 18, 21. Bảng đầy đủ, mode/fallback và giới hạn suy luận ở `ARCHITECTURE.md` mục 4; số gốc tổng hợp và SHA-256 ở `report/metrics.json`.

Trước thay đổi, starter không lưu latency theo lượt và không có lệnh mean/p90. Sau thay đổi, LatencyObserver dùng đồng hồ Pipecat, bỏ câu chào và không đếm lại frame qua nhiều processor; bộ cuối lưu đủ số đo cho 25 lượt. CLI `voice-agent latency logs/transcript-fb61c022.jsonl` trả count 25, mean 5.11804 s và p90 7.6328 s cho thước đo frame sau STT. Không cộng TTFB thành một con số giả là độ trễ tại loa.

## 6. Demo và ngắt lời

Phiên trình duyệt `d36a5a95` dùng cấu hình chốt từ `.env`: câu tạo nhánh được trả lời đúng, câu giá vàng bị từ chối; sau đó phát câu conflict và nói chen bằng câu tạo nhánh. Video màn hình thật nằm cục bộ trong `logs/day26-voice-agent-demo.mp4`, không commit. Âm thanh người hỏi là tổng hợp, bot đi qua pipeline thật.

Trích sự kiện thực (giờ UTC của log; giờ Việt Nam cộng 7):

```text
12:27:12.123  d36a5a95: speech_latency=6.1064, bắt đầu câu conflict
12:27:17.304  LLMUserAggregator#2: broadcasting interruption
12:27:17.310  transport: Bot stopped speaking
12:27:21.456  d36a5a95: speech_latency=0.4354, bắt đầu trả lời câu tạo nhánh
```

Chênh lệch 6 ms giữa hai dòng server không phải độ trễ âm học tại tai người nghe. Video và sự kiện xác nhận bot dừng câu conflict rồi trả lời câu mới. Aggregator chưa lưu toàn đoạn assistant khi bị cắt giữa đoạn; không tạo một dòng transcript giả có `interrupted=true` để lấp chỗ này.

## 7. Bổ sung demo v2 — giọng neural

Đổi TTS sang `vi-VN-HoaiMyNeural`, speed 0.97, tổng hợp cả đoạn thay vì cắt từng
câu. Cache chỉ lưu audio hoàn tất, phân biệt text/voice/speed; hai test mới kiểm
tra việc tái sử dụng và loại audio dang dở. Chuẩn bị trước câu chào, từ chối,
FAQ 9/12 để tránh mạng TTS chập chờn trong demo; STT/tool/LLM vẫn chạy trực tiếp.

Probe riêng phiên `06f392a6`: câu 9 đúng nguồn, client latency 4.156 s; câu 21
từ chối đúng, 3.859 s. Cả hai `kb_grounded`. Đây chỉ là hai câu bổ sung, không
thay bộ 25 câu v1 và không đủ để so sánh nhân quả hai giọng.

Video mới `logs/day26-voice-agent-demo-v2.mp4`, phiên `5243d733`, dài 83.6 s:
câu 9 đúng, câu 21 từ chối, câu conflict dùng `kb_fallback` do LLM timeout.
STT conflict sai một số từ nhưng retrieval vẫn chọn đúng mục. Bot bị ngắt lúc
đang nói conflict (`interrupted=true`), rồi trả lời câu tạo nhánh mới.
Latency sau STT của bốn lượt trong bản ghi: 3.4337 / 4.5636 / 6.2401 / 7.9748 s.
Không coi fallback là LLM thành công và không sửa transcript STT để làm đẹp video.

Video giữ 255 ảnh tab thật theo timestamp và audio ứng dụng, kể cả khoảng im
lặng. Giảm mức trộn trình duyệt và đặt peak trước AAC 0.75; peak sau giải mã
0.7524, không có mẫu chạm ±1. Đây là kiểm tra clipping số, chưa phải đánh giá
nghe bởi nhiều người. Metadata/hash ở `report/demo-metadata-v2.json`.

## 8. Trạng thái nộp bài

Đã có code, KB/eval, số đo, báo cáo, video và khai báo AI. Video v2 đã tải lên
[Google Drive](https://drive.google.com/file/d/19jn7RsY9VPhJj0ioC9distjPOjD7kitq/view),
quyền **Bất kỳ ai có đường liên kết · Người xem**; trình phát Drive mở được video.
Chưa nộp link repo lên LMS trong phiên này.
