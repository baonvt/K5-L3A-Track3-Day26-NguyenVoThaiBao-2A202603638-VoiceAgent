# Git Bạn Đồng Hành — Git cơ bản cho sinh viên

Phạm vi: Git trong kho mã nguồn cá nhân và phối hợp nhóm. Không cung cấp thông tin thời tiết, giá cả, học phí hay chính sách trường. Biên soạn tiếng Việt từ tài liệu Git chính thức, truy cập 12/12/2026. Mỗi mục ghi nguồn để kiểm tra.

## Git là gì và quản lý phiên bản để làm gì?
Git là hệ thống quản lý phiên bản phân tán, lưu lịch sử thay đổi để xem lại và phối hợp phát triển mã nguồn. Mỗi bản sao kho mã có lịch sử riêng trên máy.
Nguồn: https://git-scm.com/docs/git

## Khởi tạo kho mã mới bằng git init thế nào?
Trong thư mục dự án, chạy git init để tạo kho Git. Lệnh tạo thư mục .git chứa dữ liệu quản lý phiên bản; nó chưa tự tạo commit cho các tệp dự án.
Nguồn: https://git-scm.com/docs/git-init

## Sao chép tải repo về máy bằng git clone thế nào?
Chạy git clone theo sau bởi URL để sao chép repo về máy. Git tạo thư mục làm việc và cấu hình remote origin trỏ về nguồn đã sao chép.
Nguồn: https://git-scm.com/docs/git-clone

## Kiểm tra trạng thái tệp bằng git status thế nào?
Chạy git status để xem tệp đã stage, tệp thay đổi chưa stage và tệp chưa được theo dõi. Lệnh chỉ hiển thị trạng thái, không tạo commit hay gửi dữ liệu lên remote.
Nguồn: https://git-scm.com/docs/git-status

## Đưa tệp vào staging bằng git add thế nào?
Chạy git add theo sau bởi đường dẫn tệp để đưa nội dung hiện tại vào staging. Nếu sửa tệp thêm sau đó, cần add lại để đưa thay đổi mới vào commit tiếp theo.
Nguồn: https://git-scm.com/docs/git-add

## Lưu thay đổi thành commit bằng git commit thế nào?
Sau khi stage tệp, chạy git commit -m với thông điệp mô tả thay đổi. Commit lưu nội dung đã stage trong lịch sử cục bộ; muốn gửi lên remote cần dùng push riêng.
Nguồn: https://git-scm.com/docs/git-commit

## Xem khác biệt nội dung bằng git diff thế nào?
Chạy git diff để xem thay đổi chưa stage so với staging. Chạy git diff --staged để xem phần đã stage so với commit hiện tại. Hai lệnh giúp kiểm tra trước khi commit.
Nguồn: https://git-scm.com/docs/git-diff

## Xem lịch sử commit bằng git log thế nào?
Chạy git log để xem lịch sử commit. Có thể thêm --oneline để mỗi commit hiện trên một dòng, hoặc --graph để xem dạng đồ thị nhánh.
Nguồn: https://git-scm.com/docs/git-log

## Tạo nhánh mới bằng git switch -c thế nào?
Chạy git switch -c theo sau bởi tên nhánh mới để tạo nhánh và chuyển sang nhánh đó. Nhánh cho phép phát triển một thay đổi riêng trước khi tích hợp vào nhánh chính.
Nguồn: https://git-scm.com/docs/git-switch

## Chuyển nhánh có sẵn bằng git switch thế nào?
Chạy git switch theo sau bởi tên nhánh có sẵn. Nếu thay đổi chưa commit sẽ bị ghi đè khi chuyển nhánh, Git thường từ chối; hãy commit hoặc stash trước.
Nguồn: https://git-scm.com/docs/git-switch

## Gộp nhánh bằng git merge thế nào?
Chuyển sang nhánh nhận thay đổi rồi chạy git merge theo sau bởi tên nhánh nguồn. Git tích hợp lịch sử nhánh nguồn vào nhánh hiện tại; có thể fast-forward hoặc tạo merge commit tùy lịch sử.
Nguồn: https://git-scm.com/docs/git-merge

## Xử lý xung đột conflict khi merge thế nào?
Khi merge bị xung đột, xem git status và mở tệp bị conflict. Chọn nội dung đúng, xóa dấu xung đột, chạy git add các tệp đã sửa rồi git commit. Muốn hủy merge đang dở, dùng git merge --abort; nên lưu thay đổi đang làm trước khi bắt đầu merge.
Nguồn: https://git-scm.com/docs/git-merge

## Remote origin và xem địa chỉ máy chủ bằng git remote thế nào?
Remote là tên tham chiếu tới kho khác, còn origin là tên thường được tạo khi clone. Chạy git remote -v để xem địa chỉ remote. Thêm remote bằng git remote add theo sau bởi tên và URL.
Nguồn: https://git-scm.com/docs/git-remote

## Tải cập nhật bằng git fetch có tự gộp không?
git fetch tải đối tượng và cập nhật tham chiếu theo dõi remote. Fetch không tự gộp thay đổi vào nhánh đang làm việc, nên bạn có thể xem cập nhật trước khi tích hợp.
Nguồn: https://git-scm.com/docs/git-fetch

## Đồng bộ nhận thay đổi bằng git pull thế nào?
git pull thực hiện fetch rồi tích hợp thay đổi vào nhánh hiện tại. Cách tích hợp phụ thuộc cấu hình và tùy chọn, ví dụ merge hoặc rebase; có thể bị xung đột cần xử lý.
Nguồn: https://git-scm.com/docs/git-pull

## Gửi commit lên máy chủ bằng git push thế nào?
Chạy git push theo sau bởi tên remote và tên nhánh để gửi commit và cập nhật nhánh remote. Nếu remote có lịch sử mới chưa có ở máy, push có thể bị từ chối; cần kiểm tra và tích hợp trước, tránh ép ghi đè lịch sử nhóm.
Nguồn: https://git-scm.com/docs/git-push

## Tạm cất thay đổi dở dang bằng git stash thế nào?
git stash push cất thay đổi đang làm để đổi việc. Dùng git stash list để xem, git stash apply để áp dụng mà giữ mục stash. git stash pop áp dụng rồi bỏ mục đó khi thành công. Tệp chưa được theo dõi cần thêm -u nếu muốn cất cùng.
Nguồn: https://git-scm.com/docs/git-stash

## Bỏ stage nhưng giữ nội dung tệp bằng git restore --staged thế nào?
Chạy git restore --staged theo sau bởi đường dẫn tệp để bỏ khỏi staging mà giữ nội dung đang sửa. Đừng nhầm với git restore không có --staged, vì có thể bỏ thay đổi chưa commit của tệp.
Nguồn: https://git-scm.com/docs/git-restore

## Hoàn tác commit đã chia sẻ bằng git revert thế nào?
git revert theo sau bởi mã commit tạo commit mới đảo ngược thay đổi của commit được chọn. Cách này giữ lại lịch sử đã chia sẻ. Revert có thể gặp xung đột cần xử lý; nó không xóa commit cũ khỏi lịch sử.
Nguồn: https://git-scm.com/docs/git-revert

## Bỏ qua tệp .env và bí mật bằng .gitignore thế nào?
Thêm .env vào .gitignore để Git bỏ qua tệp chưa được theo dõi đó. .gitignore không tự bỏ theo dõi tệp đã commit. git rm --cached .env bỏ khỏi index nhưng giữ bản cục bộ; thao tác này không xóa bí mật khỏi lịch sử cũ.
Nguồn: https://git-scm.com/docs/gitignore
