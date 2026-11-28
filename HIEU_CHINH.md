# Nhật ký hiệu chỉnh bằng video thật

Ghi theo mẫu ở `QUY_TRINH_HIEU_CHINH.md` mục D.

## Đặc tả vận hành

### Chọn chế độ và bấm Dựng video

Giao diện đề xuất dùng một bộ chọn chế độ. Chỉ hiện ô cần nhập cho chế độ đang chọn. Các giá trị FPS, âm lượng, bộ lọc và chuyển cảnh dùng mặc định của dự án.

| Chế độ | Kendy đưa vào | Công cụ thực hiện | Trạng thái |
|---|---|---|---|
| **1 — Giữ tiếng gốc + bám kịch bản** | Video và lời có sẵn | Giữ giọng trong video, đối chiếu lời nói với kịch bản và căn phụ đề theo mốc tin cậy. Khi thiếu mốc, hiển thị **Chờ mốc phụ đề** và giữ bản nháp để xem. | Luồng CLI có trong Gói 1. |
| **2 — Đọc kịch bản mới** | Video và lời viết sẵn | Tạo giọng, đo độ dài từng câu, căn cảnh theo lời đã tạo rồi mới khóa mốc phụ đề, chữ nổi và nhạc. | Thiết kế cho đợt sau. |
| **3 — Tự viết & tự dựng** | Video thô | Phân tích nguồn, viết lời, tạo giọng, ghép hình, nhạc và phụ đề, rồi xuất MP4. | Thiết kế cho đợt sau. |

Trong lúc chạy, hiện bước đang làm bằng chữ dễ hiểu như **Đang cắt video**, **Đang căn phụ đề** hoặc **Đang kiểm tra tệp xuất**. “Xuất” trong đặc tả này là tạo MP4 trên máy.

### Màn hình kết quả

| Mục | Nội dung hiển thị |
|---|---|
| **Trạng thái** | Xanh **Đã xong** khi tất cả tiêu chí bắt buộc đạt. Vàng **Cần xem lại** khi có MP4 nhưng còn cảnh báo như phụ đề chưa ghép. Đỏ **Chưa xuất được** khi lỗi chặn bàn giao. Nếu đã có MP4, hiện tên, nơi lưu và thời lượng. Luôn có nhãn chữ đi kèm màu. |
| **Cần xem lại** | Chỉ hiện sự kiện đáng chú ý. Gắn mốc MM:SS nếu đo được, ví dụ **00:45 — Đã tự chuyển sang nối thẳng và căn lại phụ đề cho khớp**. Gộp các điểm nối khi dự phòng toàn lượt và cho phép xem từng mốc. Cảnh báo LUFS toàn clip hoặc thiếu phụ đề dùng nhãn **Toàn video**. Cảnh tĩnh và fade có chủ đích chỉ được loại trong khoảng thời gian đã đánh dấu. |
| **Nút thao tác nhanh** | **Mở video để xem** mở tệp và cho phép tua tới mốc cảnh báo. **Chạy lại mục bị cảnh báo** chạy lại công đoạn liên quan và các công đoạn phụ thuộc. **Giữ nguyên và dùng luôn** áp dụng với MP4 đã qua tiêu chí bắt buộc và chỉ còn cảnh báo cho phép chấp nhận. Khi thiếu phụ đề chính thức ở chế độ 1, nút này chỉ xác nhận dùng bản chưa có phụ đề sau khi người dùng nhìn thấy trạng thái đó. |

Nếu chạy lại, giữ bản MP4 gần nhất đã qua kiểm tra cho tới khi bản mới sẵn sàng. Với đỏ **Chưa xuất được**, chỉ mở bản thành công trước đó nếu có, kèm nhãn rõ. Ba nút là đặc tả giao diện. CLI hiện tại vẫn dùng lệnh và báo cáo JSON.

### Quy tắc kỹ thuật bắt buộc

- Giữ `bin/kvt dung` và JSON cũ. Điền mặc định cho trường mới còn thiếu, giữ cách hiểu của cấu hình cũ.
- Sau lỗi chuyển cảnh mờ đủ điều kiện, dựng lại bằng nối thẳng và đặt độ chồng bằng 0. Chỉ thông báo đã căn phụ đề khi bước ánh xạ lại và ghép phụ đề thực sự hoàn tất. Nếu phụ đề đang là bản nháp, báo trạng thái riêng.
- Phụ đề, lời đọc, chữ nổi và âm thanh bám timeline đã xác nhận. Tính hình theo khung nguyên, quy đổi mili giây và mẫu âm thanh trực tiếp từ cùng mốc tuyệt đối. Tạo giọng mới phải đo WAV trước khi khóa mốc.
- Đo lại LUFS và true peak trên MP4 đã mã hóa. Chỉ bàn giao MP4 mới sau khi giải mã và qua kiểm tra bắt buộc. Tín hiệu im lặng hoàn toàn giữ cách báo cảnh báo hiện hành của `kiem-tra`.
- Bộ hồi quy Đợt 1 phải tiếp tục bao phủ VFR có đoạn ngắn và FPS phân số, dấu mốc hình–tiếng ở điểm nối cuối, fallback và mốc phụ đề, lỗi ngoài xfade và lỗi lượt dự phòng, ba kiểu neo, các mức âm lượng và cache dự án cũ/mới.

## Video 1 – 1000037183.mp4 (ChatGPT chạy thử v1.0.0, 26/11/2026)
- Nguồn: 720×1280, MP4, 50,27 s. Cảnh trải bài trên khăn tối, không có mặt người; ám vàng; video có sẵn hiệu ứng
  tia sáng / lấp lánh và chữ "Kendy huyền học" ở dưới (theo khung hình 1000037186.png Kendy gửi).
- ChatGPT (v1.0.0): dò khoảng lặng được, ngưỡng tự động −37 dB, giữ 7 đoạn → dự kiến 39,70 s.
  Không chạy được: nhận diện mặt (thiếu YuNet), phụ đề (thiếu Whisper), màu / nét chưa xong, xuất MP4 hết thời gian.
- Claude: chưa nhận được video; thử cân bằng trắng trên khung hình 1000037186.png: R×0,98 B×1,05 (giảm ám vàng).
- v1.0.1-beta xử lý các điểm trên (YuNet đóng gói, phụ đề không Whisper, xuất chia đoạn). CHƯA nghiệm thu.

## Kiểm tra cắt lặng trên FFmpeg 7

Dùng video có tốc độ khung hình thay đổi và một khoảng lặng ở giữa. Chạy `cat-lang --chuyen-mo 0.2` và xem điểm nối. Báo cáo `.cat-lang.json` ghi `chuyen_mo_giay` khi chuyển cảnh thành công hoặc `canh_bao` khi dùng nối thẳng. Với video im lặng hoàn toàn, `kiem-tra` ghi cảnh báo âm thanh và vẫn đánh giá các tiêu chí hình ảnh.

## Gói 1 – dựng video với kịch bản có sẵn

Chạy `bin/kvt dung du-an.json`. Đường dẫn trong JSON tính từ thư mục chứa dự án.

```json
{
  "video": "video-tho.mp4",
  "kich_ban": {"che_do": "co_san", "tep": "loi-kendy.txt"},
  "loi_doc": {"che_do": "giu_tieng_goc"},
  "cat_lang_tham_so": {"che_do": "am-luong", "chuyen_mo": 0.12},
  "ket_qua": "ket-qua.mp4"
}
```

Có thể thêm `kich_ban.transcript_json` chứa danh sách đoạn, mỗi đoạn có `words` theo định dạng KVT
(`w`, `s`, `e`, `p`, đơn vị giây trên nguồn). Khi cắt, KVT ghi `03-cat-lang.timeline.json` và chuyển
mốc từ sang timeline đã xác nhận. Khi thiếu mốc tin cậy, phụ đề ước lượng là bản nháp theo mặc định.
Sau khi giải mã kiểm tra và đo âm lượng tệp đã mã hóa, KVT bàn giao MP4 cùng `ket-qua.kiem-tra.json`.
JSON dự án cũ vẫn đọc như trước. `tu_tao` và `tao_giong` nằm ngoài gói này.

### Đợt 1 – hợp đồng timeline phiên bản 2

- `cat-lang` với đầu ra MP4/MOV xác nhận timeline theo số khung. Dự án JSON cũ giữ cách dựng cũ.
- `fps` là cặp [tử, mẫu]. Khoảng mốc dùng đầu bao gồm, cuối loại trừ.
  Số khung giải mã phải bằng `khung_du_kien`. Thời lượng hình và tiếng phải khớp nhau và khớp
  thời lượng dự kiến trong giới hạn lớn hơn giữa 50 ms và một khung. Nếu sai, thông báo hiển thị
  số khung, thời lượng đo và ngưỡng, rồi dừng trước khi thay tệp đầu ra.
- Sự kiện có `loai` (`phu_de`, `sfx`, `diem_nhan`) và `kieu_neo`. Có thể giữ thêm ID và nội dung:

| `kieu_neo` | Trường mốc | Khi nối thẳng dự phòng |
|---|---|---|
| `theo_nguon` | `nguon_us`: khoảng micro giây trên nguồn | Ánh xạ lại từng phần còn giữ, bỏ phần đã cắt. |
| `theo_diem_noi` | `diem_noi`: chỉ số từ 0, `offset_khung`: khoảng khung tương đối có dấu | Tính lại từ điểm nối thực tế. `chi_khi: "fade"` loại sự kiện dành riêng cho chuyển cảnh mờ. |
| `theo_video_xuat` | `ra_khung`: khoảng khung tuyệt đối | Giữ mốc và giới hạn theo thời lượng sau dựng. |

Bộ ánh xạ trả `moc_ra_khung`, `moc_ra_ms`, `moc_ra_mau` từ cùng mốc tuyệt đối, với
mẫu âm thanh ở 48 kHz. Trong vùng chồng, phụ đề chuyển quyền hiển thị ở khung giữa.
Phụ đề của `cat-lang` đã dùng bộ ánh xạ. Các mô-đun dựng Remotion và trộn SFX sẽ lấy dữ liệu này
khi được tích hợp ở đợt sau.

## Đợt 2 – ghép nguồn, kiểm tra hình và phối âm

`join_clips` ghép nhiều nguồn về khung dọc, SAR 1:1 và cùng FPS. Nguồn thiếu
tiếng được đệm im lặng. Thời lượng ghép bám số khung và số mẫu âm thanh.
Khi FFmpeg báo lỗi xfade đủ điều kiện, ghép lại toàn lượt bằng nối thẳng.

Các mục JSON tùy chọn của `dung`:

```json
{
  "kiem_tra_hinh": {
    "den_giay": 0.4,
    "dung_giay": 1.5,
    "chu_dich": [{"loai": "khung_den", "bat_dau": 0, "ket_thuc": 0.6}]
  },
  "phoi_am": {
    "nhac": "nhac.wav",
    "nhac_db": -20,
    "ducking": true,
    "lam_sach_giong": true,
    "sfx": [{"tep": "dat-bai.wav", "bat_dau": 3.2, "db": -12}],
    "lufs": -14,
    "true_peak_dbtp": -1.5
  }
}
```

Mốc SFX tính theo phần thân đã cắt, trước khi ghép intro/outro. SFX hiện dùng
luồng xuất một lượt. Mốc loại trừ kiểm tra hình tính theo MP4 cuối. Công cụ
chỉ trừ đúng phần giao cùng loại, phần vượt cửa sổ vẫn được dò theo ngưỡng.
Giọng điều khiển ducking nhạc. SFX được trộn trước loudness, rồi đo lại
LUFS và true peak trên MP4 đã mã hóa.
