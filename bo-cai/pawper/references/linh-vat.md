# Linh vật

Linh vật nằm trên bìa mỗi số báo, và được **vẽ lại theo nét của từng phong cách**: Sổ tay thì nét bút run, Mực tàu thì nét cọ, Pixel thì ô vuông. Vì vậy linh vật không phải một tấm hình, mà là một bản mô tả các bộ phận.

## Có sẵn

Ghi `cun`, `meo` hoặc `tho` ở trường `linh_vat`. Không cần file nào khác.

## Vẽ từ ảnh thú cưng

1. Xem ảnh người dùng gửi. Chưa thấy ảnh thì xin, và nói họ chọn ảnh rõ mặt, đủ sáng, một bé. Trong ảnh có người thì chỉ vẽ con vật.
2. Ghi ra 3 đến 5 nét riêng: dáng tai, chỗ có đốm hoặc vằn, mặt tròn hay dài. Nét người dùng dặn giữ phải có. Trái, phải tính theo phía nhìn vào ảnh; lời dặn không khớp với ảnh thì hỏi lại.
3. Viết bản vẽ JSON rồi chạy lệnh dưới. Hình ra là linh vật trên bốn bìa khác nhau.

   ```
   python3 scripts/linh_vat.py linh-vat.json xem-thu.png
   ```

4. **Mở hình ra xem** và so với ảnh. Sửa tới khi nhìn ra đúng bé đó, rồi mới đưa người dùng xem.
5. Hỏi: "Giống chưa? Muốn sửa chỗ nào?". Sửa theo lời họ, tối đa vài lượt, tới khi họ ưng.
6. Giữ bản vẽ JSON cuối cùng, viết liền một dòng, trong khối CÀI ĐẶT. Mỗi lần lịch chạy là một cuộc trò chuyện mới, nên không có bản vẽ này thì linh vật sẽ mất.

### Cách viết bản vẽ

Dáng ngồi, mắt, mũi, miệng và nét vẽ đã có sẵn. Chỉ cần ghi phần làm nên bé đó. Bắt buộc có `goc`, còn lại tuỳ bé.

| Trường | Giá trị | Ý nghĩa |
|---|---|---|
| `goc` | `cho`, `meo`, `tho` | Loài. Con khác thì chọn loài gần nhất và nói trước với người dùng |
| `tai` | `cup`, `dung`, `dai` | Tai cụp, tai dựng, tai dài |
| `tai_dam` | `true`, `false` | Tai sẫm màu hơn mặt |
| `van` | `true`, `false` | Vằn trên trán, chỉ có ở mèo |
| `dom` | danh sách đốm | Đốm trên mặt, mỗi đốm là một danh sách điểm |
| `dom_than` | danh sách đốm | Đốm trên thân |
| `dau` | danh sách điểm | Dáng đầu riêng, khi bé có mặt dài hoặc rất tròn |
| `tai_trai`, `tai_phai` | danh sách điểm | Tai riêng, khi hai tai khác nhau hoặc ba kiểu có sẵn không giống |
| `mat` | số | Vị trí ngang của mắt trái, mặc định khoảng 73. Lớn hơn là hai mắt gần nhau hơn |

Mỗi điểm là `[x, y]`, ít nhất 3 điểm, tự nối thành đường cong khép kín.

- `dom`, `dau`, `tai_trai`, `tai_phai`: khung rộng 200, cao 160, giữa mặt ở x = 100. Đầu nằm khoảng x 40 đến 160, y 36 đến 154. Mắt ở khoảng (74, 98) và (126, 98), mũi ở khoảng (100, 112). Tai có thể vượt lên trên, y âm cũng được.
- `dom_than`: khung 400 x 420. Thân trước nằm khoảng x 160 đến 260, y 210 đến 380. Phần x dưới 215, y trên 280 bị đùi che.

Đốm tràn ra ngoài đầu hoặc thân sẽ tự được cắt gọn. Không thêm chữ.

Ví dụ một chú chó tai cụp sẫm màu, có đốm quanh mắt bên phải và một đốm trước ngực:

```json
{"goc":"cho","tai":"cup","tai_dam":true,"dom":[[[112,60],[142,62],[152,92],[136,118],[114,112],[106,86]]],"dom_than":[[[190,220],[240,215],[258,260],[225,290],[190,265]]]}
```
