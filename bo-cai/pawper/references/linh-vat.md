# Linh vật

Linh vật nằm trên bìa mỗi số báo. Có hai loại.

## Có sẵn

`linh-vat/cun.png`, `linh-vat/meo.png`, `linh-vat/tho.png` trong thư mục của skill. Dùng nguyên, không vẽ lại.

## Vẽ từ ảnh thú cưng

1. Xem ảnh người dùng gửi. Chưa thấy ảnh thì xin, và nói họ chọn ảnh rõ mặt, đủ sáng, một bé. Trong ảnh có người thì chỉ vẽ con vật.
2. Ghi ra 3 đến 5 nét riêng: dáng tai, chỗ có đốm hoặc vằn, mõm dài hay ngắn, kiểu lông, đuôi. Nét người dùng dặn giữ phải có. Trái, phải tính theo phía nhìn vào ảnh; lời dặn không khớp với ảnh thì hỏi lại.
3. Viết bản vẽ JSON rồi chạy:

   ```
   python3 scripts/ve_linh_vat.py ban-ve.json linh-vat.png
   ```

4. **Mở hình ra xem** và so với ảnh. Sửa tới khi nhìn ra đúng bé đó, rồi mới đưa người dùng xem.
5. Hỏi: "Giống chưa? Muốn sửa chỗ nào?". Sửa theo lời họ, tối đa vài lượt, tới khi họ ưng.
6. Giữ bản vẽ JSON cuối cùng, viết liền một dòng, trong khối CÀI ĐẶT. Mỗi lần lịch chạy là một cuộc trò chuyện mới, nên không có bản vẽ này thì linh vật sẽ mất. Giữ dưới khoảng 40 hình và 4.000 ký tự.

### Cách viết bản vẽ

Khung 600 x 600, gốc ở góc trên bên trái. Là một danh sách hình, hình sau đè lên hình trước.

| `k` | `d` | Dùng cho |
|---|---|---|
| `kin` | danh sách điểm `[x,y]`, tự nối thành đường cong khép kín | đầu, thân, tai, đốm |
| `ho` | danh sách điểm, đường cong hở | miệng, râu, nếp chân |
| `gay` | danh sách điểm, nối thẳng | tờ báo, vòng cổ |
| `elip` | `[tâm x, tâm y, bán kính x, bán kính y]` | mắt, mũi |

- `to`: màu tô từ 0 (đen) tới 255 (trắng). Bỏ đi thì không tô.
- `net`: độ dày nét, mặc định 8. Đặt 0 để không có viền, hợp với đốm lông.

### Phong cách

Nét bút đen dày, đơn giản như vẽ tay trong sổ. Đầu to, mắt là chấm đen, dáng ngồi, nhìn thẳng hoặc hơi nghiêng. Chỉ dùng đen, trắng và một hai mức xám, vì máy đọc sách không có màu. Vẽ từ sau ra trước: đuôi, thân, chân, đầu, đốm, tai, mắt, mũi, miệng. Không thêm chữ.

Ví dụ một chú chó có đốm ở một bên mắt:

```json
[
{"k":"ho","d":[[405,500],[470,480],[490,420],[470,380]],"net":16},
{"k":"kin","d":[[235,330],[195,440],[200,540],[300,555],[400,540],[405,440],[365,330]],"to":255},
{"k":"ho","d":[[262,440],[258,500],[250,550]]},
{"k":"ho","d":[[338,440],[342,500],[350,550]]},
{"k":"kin","d":[[300,80],[205,110],[170,200],[200,300],[300,345],[400,300],[430,200],[395,110]],"to":255},
{"k":"kin","d":[[350,140],[325,195],[350,245],[400,235],[405,170]],"to":60,"net":0},
{"k":"kin","d":[[215,105],[150,120],[115,210],[135,300],[175,290],[195,200]],"to":60},
{"k":"kin","d":[[385,105],[450,120],[485,210],[465,300],[425,290],[405,200]],"to":60},
{"k":"elip","d":[250,200,13,15],"to":0,"net":0},
{"k":"elip","d":[358,200,13,15],"to":0,"net":0},
{"k":"elip","d":[363,195,4,4],"to":255,"net":0},
{"k":"elip","d":[302,252,24,17],"to":0,"net":0},
{"k":"ho","d":[[302,268],[295,292],[262,295]]},
{"k":"ho","d":[[302,268],[310,292],[342,295]]}
]
```
