# Architecture Record — Git Bạn Đồng Hành

Nguyễn Võ Thái Bảo · 2A202603638 · L3A · 12/12/2026.

## 1. System overview

Domain là Git cơ bản cho sinh viên mới: khởi tạo, staging, commit, nhánh, merge,
remote, đồng bộ và hoàn tác. Nguồn sự thật là 20 FAQ tự biên soạn từ tài liệu Git
chính thức, mỗi mục có URL nguồn. Không cung cấp thông tin thời tiết, giá vàng,
học phí hoặc chính sách của một tổ chức.

```mermaid
flowchart LR
  U[Micro hoặc audio fixture 16 kHz] --> W[PCM qua WebSocket]
  W --> S[Whisper small CPU]
  W --> V[Silero VAD]
  V --> A[User aggregator]
  S --> A
  A --> L[gpt-4o-mini qua gateway]
  L <-->|search_knowledge| K[20 FAQ Git]
  L --> G[GroundingGuard]
  K --> G
  G --> T[Edge neural tiếng Việt + cache TTS]
  T --> O[WebSocket PCM 24 kHz → loa]
  A --> J[Transcript JSONL]
  G --> J
  O --> M[LatencyObserver]
  M --> J
```

`voice-agent web` và `src/voice_agent/client.html` cung cấp giao diện `/client`.
Transport WebSocket tránh yêu cầu UDP/NAT của WebRTC khi dùng Docker Desktop.
`voice-agent run` vẫn giữ runner WebRTC của starter. Pipeline thực tế tiếp tục
sử dụng Pipecat; giao diện không trực tiếp gọi nhà cung cấp hay giữ API key.

Audio mẫu được tổng hợp bằng Edge TTS rồi gửi theo từng gói 20 ms, cùng đường
transport/VAD/STT với micro. Đây là **kiểm thử giọng tổng hợp**, chưa thay thế
đánh giá nhiều người nói, nhiều micro và nhiều điều kiện nhiễu.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số | Quyết định |
| --- | --- | --- | --- |
| Transport | FastAPIWebsocketTransport | PCM mono 16 kHz vào, 24 kHz ra | Hoạt động qua cổng TCP localhost trong Docker |
| STT | faster-whisper / small | CPU int8, language vi, STT_PROMPT chứa từ vựng Git | Không phụ thuộc quota audio của gateway |
| LLM | OpenAI-compatible gateway / gpt-4o-mini | temperature 0.1, max_tokens 180, timeout 6 s, không tự retry SDK | Giữ model/key người dùng cung cấp; giới hạn chờ khi gateway lỗi |
| Grounding | search_knowledge + GroundingGuard | top_k 2, min_score 0.2 | Model chọn truy vấn; phần phát ra trích trực tiếp nguồn |
| TTS | Edge neural / vi-VN-HoaiMyNeural | speed 0.97, cache cả đoạn | Giọng neural thay eSpeak trong demo v2; lần đầu cần mạng |
| VAD / turn | Silero + SpeechTimeoutUserTurnStopStrategy | confidence 0.7, stop_secs 0.6, thêm policy timeout 0 | Khoảng im lặng quyết định qua VAD; bật ngắt lời |
| Evidence | JSONL + LatencyObserver | first_push, đồng hồ pipeline nanosecond | Không đếm trùng frame qua nhiều processor |

`.env.example` không chứa key thật. Key riêng theo dịch vụ được ưu tiên hơn key
chung của provider. Có thể chọn Edge neural TTS hoặc OpenAI/Deepgram/Cartesia
bằng cấu hình; các đường OpenAI STT/TTS có base URL độc lập.

Gateway đã trả 429 với `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts` và một số yêu cầu
STT có tiếng. Phép thử STT im lặng nhận HTTP 200 nhưng sinh câu không có trong
âm thanh, nên không được coi là bằng chứng STT tốt. Edge TTS tổng hợp được audio
nhưng có lúc đóng kết nối, cần retry. Bản đánh giá v1 dùng eSpeak offline.
Demo v2 chuyển sang Edge neural, tổng hợp cả đoạn và cache thành công theo
text/voice/speed. Chuẩn bị trước câu chào, câu từ chối và FAQ 9/12 bằng
`scripts/warm_voice.py`; không cache kết quả STT hay bỏ qua tra cứu.
Client đệm phát đầu 120 ms, mức trộn 0.45; MP4 chừa headroom trước AAC.

## 3. Grounding và bảo vệ dữ liệu

Tìm kiếm chuẩn hóa chữ thường và bỏ dấu tiếng Việt; unigram/bigram được cân theo
IDF. Heading có trọng số cao hơn phần trả lời. Eval offline đo đúng heading top-1,
không đo STT hay độ tự nhiên của giọng nói.

Ở đầu mỗi lượt kiến thức, `tool_choice=required` buộc lần inference đầu gọi tool.
Handler giữ kết quả của lượt đó và chuyển `tool_choice=none` cho lượt tạo câu trả
lời tiếp theo. Evidence được xóa khi sang câu hỏi mới. Chào hỏi ngắn dùng nhánh
small talk riêng.

`GroundingGuard` đứng giữa LLM và TTS: giữ văn bản model tới cuối lượt, sau đó phát
nội dung của FAQ tìm được, bỏ dòng URL nguồn. Khi `found=false`, phát đúng câu từ
chối. Nếu model bỏ tool, guard gọi logic `search_knowledge` ở server. Vì vậy lời
model tự thêm như `git stash drop` không lọt vào âm thanh. Đổi lại, câu trả lời ít
linh hoạt và có thể dài hơn hai câu trong system prompt. Chọn sai FAQ do STT hoặc
retrieval vẫn có thể xảy ra; source-only không đồng nghĩa hiểu đúng câu hỏi.

Khi LLM lỗi/timeout, observer nhận ErrorFrame từ đúng LLM service, gọi lại
`search_knowledge` bằng transcript hiện tại và đọc nguyên nguồn; log ghi
`kb_fallback`. Không giải thích lượt này là LLM trả lời thành công. Văn bản model
dang dở bị loại bỏ khi có lỗi hoặc ngắt lời. Không dùng audio/key trong transcript.
Log cục bộ có thể chứa câu hỏi và kết quả tool; repo chỉ lưu trích đoạn trong đánh
giá và số đo tổng hợp. `.env`, audio, video, cache model, transcript đều bị ignore.

## 4. Thí nghiệm tuning

Bảng này là số đo v1 với eSpeak, trước thay đổi giọng neural; không đại diện
latency của v2. Bốn cấu hình dùng cùng năm câu, cùng thứ tự: **1, 9, 10, 18, 21**. Giữ STT small,
LLM gpt-4o-mini, temperature 0.1 và KB cố định. Các lượt đo nối tiếp, không chủ động
nói chen ngang trong bộ tuning.

| Cấu hình | Tham số | N | TB client (s) | p90 (s) | Đúng | Fallback | Cắt lời ngoài ý muốn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | VAD 0.2; 300 tokens; speed 1.0; timeout 15 s | 5 | 5.9776 | 8.406 | 5/5 | 1/5 | 0 |
| balanced | VAD 0.6; 180 tokens; speed 1.0; timeout 15 s | 5 | 16.4188 | 16.594 | 5/5 | 5/5 | 0 |
| patient | VAD 1.0; 120 tokens; speed 1.15; timeout 15 s | 5 | 10.2780 | 18.078 | 5/5 | 3/5 | 0 |
| bounded | VAD 0.6; 180 tokens; speed 1.0; timeout 6 s | 5 | 6.2814 | 8.688 | 5/5 | 3/5 | 0 |

Ở v1 chọn **bounded** cho `.env`: giữ VAD 0.6 và tốc độ đọc 1.0, giảm thời gian chờ gateway khi lỗi. Cặp balanced → bounded chỉ thay timeout, trung bình quan sát giảm từ 16.4188 xuống 6.2814 s, nhưng tỷ lệ lỗi/mạng thay đổi theo thời gian nên không coi đó là thí nghiệm nhân quả. Baseline có TB nhỏ hơn một chút (5.9776 s); chưa có bằng chứng năm mẫu rằng VAD 0.6 ít cắt lời hơn, vì cả bốn nhóm đều bằng 0. Patient đổi nhiều tham số và đọc nhanh hơn; không dùng nhóm này để kết luận tác động riêng của VAD.

Hai thước đo được phân biệt:

- `speech_end_to_audio_s`: từ hết WAV đầu vào tới gói PCM đầu tiên nhận ở client.
  Bao gồm phần chờ VAD/STT/LLM/TTS; không phải phép bấm giờ tại màng loa. WAV có
  thể có khoảng im lặng cuối, và client có thêm đệm phát khoảng 15 ms.
- `pipeline_latency_s`: từ UserStoppedSpeakingFrame tới BotStartedSpeakingFrame.
  UserStoppedSpeakingFrame xuất hiện sau khi aggregator nhận STT, nên không cộng
  chỉ số này với TTFB để giả làm độ trễ toàn trình.

Gateway lúc nhanh, lúc 429/timeout. Số lượt fallback được ghi cạnh latency để tránh
quy toàn bộ chênh lệch cho VAD. Mỗi nhóm chỉ có năm câu và không lặp nhiều lần;
không đủ để suy ra tác động nhân quả hay đại diện người nói ngập ngừng.

Baseline nguyên gốc dùng audio API của gateway không hoàn tất E2E do 429; không
điền một con số latency giả cho cấu hình đó. Một phép thử Edge TTS trước khi chọn
local TTS đo câu 9 là 39.187 s và câu 21 là 3.937 s; chỉ là hai probe, không dùng
thay cho bộ tuning năm câu.

## 5. Failure policy

| Tình huống | Hành vi / bằng chứng |
| --- | --- |
| Ngoài tài liệu | Tool false → câu từ chối; đánh giá đủ năm câu ngoài phạm vi |
| STT sai / mơ hồ | Có thể từ chối hoặc chọn sai mục; các lỗi thuật ngữ staging/fetch được giữ trong đánh giá. Chưa có bộ phân loại riêng đảm bảo hỏi lại mọi câu mơ hồ |
| Ngắt lời | VAD tạo interruption, transport gửi lệnh dừng audio client, bỏ văn bản model đang giữ; phiên demo ghi nhận riêng |
| LLM 401/429/timeout | ErrorFrame → đọc nguồn theo tool, log kb_fallback; kiểm tra timeout bằng server giả lập, key giả, không gọi gateway |
| STT/TTS lỗi | Ghi event lỗi và thông báo trên UI; không ghi một câu trả lời rỗng như đã thành công |
| Im lặng | Không tự sinh câu trả lời từ gói PCM im lặng; chưa triển khai lời nhắc idle chủ động |
| Mất kết nối | Hủy worker; UI dừng track micro và âm thanh đã xếp hàng |

Fault injection `scripts/timeout_fixture_server.py` cố tình treo LLM cục bộ.
Phiên `699dfe85`, câu 9, đã trả đúng nguồn bằng giọng nói ở mode kb_fallback:
2.313 s từ hết WAV đến audio; đây là kiểm tra lỗi riêng với timeout 1 s, không
trộn vào kết quả cấu hình chạy thật.

## 6. Reproducibility

Môi trường: Windows, Intel Core i7-12700H, RAM máy 15.7 GiB; Docker Linux được cấp
20 CPU logic, khoảng 8.15 GB RAM. Chạy CPU, không dùng GPU; kết nối mạng hiện có
của máy. Không đo băng thông, không kiểm soát hoàn toàn tải nền hệ điều hành.

| Gói | Phiên bản đã chạy |
| --- | --- |
| Python trong Docker | 3.12.16 |
| Pipecat | 1.18.0 |
| faster-whisper | 1.2.1 |
| Edge TTS | 7.4.2 |
| OpenAI SDK | 3.68.0 |
| PyAV | 19.1.0 |
| eSpeak NG | 1.52.0 |

Whisper small từ Systran/faster-whisper-small; cache đã tải ở revision
`536b0662742c02347bc0e980a01041f333bce120`. Lần đầu cần mạng để tải model, sau đó
STT chạy local; TTS v2 cần mạng khi chưa có cache. Trên máy này, Windows Application Control chặn DLL âm
thanh native; dùng Docker/Linux, không thay đổi bảo vệ Windows.

Lệnh chạy và tái lập đầy đủ ở README. Dùng `scripts/prepare_audio.py` tạo fixture,
`scripts/tune.py` chạy các cấu hình và `scripts/voice_benchmark.py` chạy đủ 25 câu.
`scripts/report_metrics.py` tổng hợp từ file thực, từ chối bộ eval thiếu câu hoặc
ít hơn ba cấu hình/năm câu. `report/metrics.json` lưu số đo và SHA-256 các file
benchmark gốc; dữ liệu gốc ở logs cục bộ, không commit.

Bonus C nằm ở `latency.py`, tích hợp vào `bot.py` và CLI `voice-agent latency`.
Trước thay đổi, starter không lưu latency theo lượt và không có lệnh tổng hợp;
sau thay đổi có số đo trung bình/p90 tự động. Test kiểm tra bỏ câu chào, frame
lặp, lượt bị ngắt, phân vị p90 và xử lý lỗi. Hai test grounding hồi quy chặn lệnh
không có trong nguồn và evidence của lượt trước. Không nộp lại KB/báo cáo mẫu.
