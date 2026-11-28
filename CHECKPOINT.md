# CHECKPOINT – Kendy Video Toolkit

Cập nhật: 26/11/2026 · Người cập nhật: Claude (Claude Code) · Chủ dự án: Kendy Huyền Học

## Bản sửa FFmpeg 7 · 29/11/2026

- Đã tái hiện lỗi `xfade` báo tốc độ `1/0` trên mã gốc với video tổng hợp có tốc độ khung hình thay đổi, chạy FFmpeg 7.1.5.
- Bản sửa chuẩn hoá các đoạn trước khi chuyển cảnh. Đã xuất lại cùng video với chuyển cảnh mờ và kiểm tra khung hình đầu ra. Ca giả lập lỗi bộ lọc đã xuất được bằng nối thẳng và ghi cảnh báo.
- Video có luồng âm thanh im lặng hoàn toàn vẫn đạt nếu các tiêu chí khác đều đạt. Báo cáo JSON ghi cảnh báo và giá trị đo là `null`.

- Bộ kiểm thử trên FFmpeg 7.1.5: 44/45 đạt, gồm ca hồi quy video VFR mới. Ca intro/outro bị chặn trong môi trường kiểm thử vì Remotion không đọc được danh sách giao diện mạng.

## Trạng thái hiện tại
| Mục | Giá trị |
|---|---|
| Bản ổn định (dự phòng) | **v1.0.0** – nhánh `main` + `release/v1.0.0`, Release đã công bố, nhãn trỏ `bc0b6a6`. KHÔNG sửa |
| Bản đang thử | **v1.0.1-beta** – nhánh `phat-trien/v1.0.1`. CHƯA phát hành, CHƯA nghiệm thu bằng video thật |
| Kho | `github.com/thanhthao3010kendy-dot/kendy-video-toolkit` (riêng tư) |
| Kiểm thử tự động | 44/44 đạt (video tổng hợp, máy đầy đủ); 22/22 đạt ở chế độ nhẹ không mạng, không OpenCV |
| Giai đoạn | Đóng băng tính năng. Việc duy nhất: nghiệm thu v1.0.1-beta bằng video thật `1000037183.mp4` |

## v1.0.1-beta có thêm gì (so với v1.0.0)
| Chức năng | Trạng thái |
|---|---|
| `kvt moi-truong`: tự nhận diện thư viện có sẵn, bảng chức năng dùng được | Đã kiểm thử (máy đầy đủ + python3 trần) |
| Chế độ không mạng `KVT_NGOAI_TUYEN=1` | Đã kiểm thử |
| Cài nhẹ `./cai-dat.sh --nhe` (dùng python3 sẵn có, không PyTorch/Whisper/Node) | Đã kiểm thử trên máy không mạng |
| YuNet đóng gói sẵn (MIT, 230 KB) → dự phòng Haar → bỏ qua | Đã kiểm thử YuNet và "bỏ qua"; Haar CHƯA thử trên OpenCV 4 |
| Phụ đề không Whisper: SRT có sẵn (`phu_de_sua`) | Đã kiểm thử |
| Phụ đề không Whisper: lời gốc → mốc ƯỚC LƯỢNG | Chỉ tạo bản nháp; mặc định KHÔNG ghép vào video (`phu_de_uoc_luong_cho_phep`) |
| `dung` chia công đoạn, điểm lưu `lam-viec/trang-thai.json`, `--gioi-han-giay` (mã 3 = chạy tiếp) | Đã kiểm thử |
| `xuat --chia-doan N` (xuất từng đoạn, ghép không mã hoá lại) | Đã kiểm thử: PSNR 46 dB so với xuất 1 lần, lệch tiếng 0 ms |
| Cắt lặng giữ lúc lật / xào / đặt bài (dò chuyển động) | Đã kiểm thử video tổng hợp; **CHƯA nghiệm thu video thật** |
| Màu `kendy-tu-dong` (tự cân bằng trắng, giảm ám vàng, ±12%) – mặc định phong cách `kendy` | Thử trên 1 khung hình thật của Kendy; **CHƯA nghiệm thu video thật, CHỜ KENDY DUYỆT** |
| Phong cách `kendy-mau-cu` (màu cũ v1.0.0) để so sánh | Có |
| Phụ đề tự đổi chỗ tránh mặt / vùng lá bài | Đã kiểm thử video tổng hợp; **CHƯA nghiệm thu video thật, CHỜ KENDY DUYỆT** |
| Sửa lỗi chuẩn âm lượng khi âm thanh im lặng hoàn toàn | Đã kiểm thử |

## Chưa nghiệm thu bằng video thật (bắt buộc trước khi phát hành v1.0.1)
1. Cắt lặng: không mất chữ, không cắt nhầm động tác lật bài.
2. Màu: giảm ám vàng tự nhiên, da tự nhiên – so `kendy` với `kendy-mau-cu`.
3. Lá bài sắc nét; phụ đề không che mặt / tay / lá bài; không đè chữ "Kendy huyền học" có sẵn trong video.
4. Đồng bộ hình – tiếng – phụ đề; nhạc nền không lấn giọng; xuất 1080×1920 xem được trên điện thoại.
5. Chạy trọn trong ChatGPT với `--gioi-han-giay` + `chia_doan`.
Ghi kết quả vào `HIEU_CHINH.md`. Chỉ khi Kendy duyệt mới: gộp vào `main`, phát hành v1.0.1.

## Quy tắc cố định (không AI nào được tự thay đổi)
1. Không phát sinh chi phí khi Kendy chưa đồng ý.
2. Không tự sửa lời thoại / nội dung chuyên môn; từ điển chỉ gợi ý, trạng thái 【Chờ Kendy xác nhận cách viết】.
3. Không ghép phụ đề có mốc ước lượng vào video khi Kendy chưa chấp nhận.
4. Không đụng ứng dụng Bát Tự (kho `Kendy-tarot`) và Creative Studio.
5. Không đưa video, mô hình Whisper, API key, dữ liệu cá nhân lên kho (YuNet 230 KB MIT là ngoại lệ đã duyệt).
6. Commit / push / phát hành chỉ khi Kendy cho phép lần đó. Không sửa `main`, `release/v1.0.0` khi chưa nghiệm thu.
7. Đổi mặc định hình / tiếng phải giải thích và chờ Kendy duyệt.

## Việc đang chờ
| # | Việc | Ai | Trạng thái |
|---|---|---|---|
| 1 | Nghiệm thu v1.0.1-beta bằng `1000037183.mp4` (ChatGPT đã có video; Claude chưa có) | ChatGPT / Claude | Chờ |
| 2 | Gửi `1000037183.mp4` cho Claude (Google Drive) để đối chiếu chéo | Kendy | Chờ |
| 3 | Duyệt màu `kendy-tu-dong` và phụ đề tự đổi chỗ | Kendy | Chờ |
| 4 | Lời thoại gốc + CTA của video thử | Kendy | Chờ |
| 5 | Xác nhận cách viết thuật ngữ trong `tu-dien/` · nhạc nền có bản quyền | Kendy | Chưa có |

## Gói 1 của lệnh dựng tự động · 29/11/2026

- JSON có `kich_ban.co_san` và `loi_doc.giu_tieng_goc` dùng dòng thời gian theo số khung cho bước cắt. Đã kiểm tra VFR ba đoạn, nối thẳng dự phòng, dịch mốc phụ đề và lưu trạng thái khi chạy lại.
- Video thật `1000037183.mp4`: 7 đoạn, 6 chuyển cảnh, 1210 khung sau cắt. Đã xuất MP4 1080×1920 và qua kiểm tra giải mã, đo −14,73 LUFS sau hiệu chỉnh. Dùng lời mẫu của kho, phụ đề ước lượng chỉ tạo bản nháp. Cần kịch bản đúng video và mốc lời để nghiệm thu phụ đề thật.
- Kiểm chứng trên FFmpeg 7.1.5. Chưa chạy gói này trên FFmpeg 6.1 hoặc nghiệm thu intro/outro trong môi trường hiện tại.

## Đợt 1 – xác nhận timeline của cat-lang

- Timeline schema 2 và thuật toán cắt 3. Đã khóa ánh xạ sự kiện theo nguồn, điểm nối và khung đầu ra. Phụ đề dùng timeline xác nhận sau dựng.
- FFmpeg 7.1.5: 10 ca Đợt 1 đạt. Toàn bộ hồi quy: 54 đạt, 1 bỏ qua. Ca motion chạy riêng bị chặn ở Node `uv_interface_addresses` dù Chromium Headless chạy được. Không có FFmpeg 6.1 trong môi trường.
- Chạy trực tiếp `cat-lang` trên `1000037183.mp4`: 7 đoạn, 6 chuyển cảnh mờ, 1210/1210 khung, chênh thời lượng hình–tiếng 0,33 ms.

## Trạng thái chốt Gói 1

- Đã bổ sung đặc tả vận hành ba chế độ trong HIEU_CHINH.md. Chế độ 1 là luồng CLI hiện hành. Giao diện ba nút và chế độ 2–3 là đặc tả cho đợt sau.
- Báo cáo `nghiem-thu-chot.kiem-tra.json` trong kho là bản tóm tắt đã bỏ đường dẫn làm việc. Phép thử MP4 đạt, `phu_de_ghep=false`. Nghiệm thu phụ đề chính thức chờ kịch bản đúng và mốc lời tin cậy của clip.
- FFmpeg hệ thống là 7.1.5. Bản đi kèm Remotion là n7.1 và không có bộ FFmpeg/FFprobe 6.1 khả dụng. Chưa kết luận tương thích 6.1.
