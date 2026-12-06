# BÁO CÁO GIẢI TRÌNH: NHỮNG CẢI TIẾN ĐỘT PHÁ TỪ MỨC B LÊN MỨC A (VÀ A+)

Đây là luận điểm cốt lõi bạn sẽ dùng để "khoe" với hội đồng nhằm chứng minh đồ án của bạn mang tính kỹ thuật sâu sắc, giải quyết triệt để các lỗ hổng mà các đồ án sinh viên thông thường mắc phải, xứng đáng đạt điểm tuyệt đối.

### 1. Khắc phục điểm yếu chí mạng của cảnh báo dựa trên khoảng cách (Distance-based FCW)
* **Vấn đề cũ (Mức B):** Thuật toán ban đầu chỉ so sánh cự ly $Z \le 10m$ để kích hoạt cảnh báo đỏ. Điều này gây ra Cảnh báo giả (False Positive) rất lớn. Ví dụ: Nếu 2 xe đang chạy cùng tốc độ 60 km/h và cách nhau 8m, hệ thống vẫn nháy báo động ầm ĩ dù rất an toàn. Ngược lại, nếu chạy 100 km/h mà báo động ở 10m thì chắc chắn tai nạn (vì không đủ thời gian phanh).
* **Nâng cấp (Mức A+):** Đã thay thế hoàn toàn lõi cảnh báo bằng **TTC (Time-to-Collision)**. Hệ thống cố định ngưỡng $TTC \le 2.7$ giây (Theo chuẩn Euro NCAP). Tính năng này vô cùng thông minh vì nó biến khoảng cách Z thành "khoảng cách co giãn động" dựa vào tốc độ xe. Đi chậm thì cảnh báo gần, đi nhanh thì cảnh báo xa.

### 2. Xử lý triệt để Lỗ hổng Pinhole khi xe nằm ngang (Side-View Heuristic)
* **Vấn đề cũ (Mức B):** Thuật toán Pinhole luôn giả định xe ô tô quay lưng lại với camera (nên lấy tiên nghiệm chiều rộng $W \approx 1.6m$). Nhưng nếu có một chiếc xe đang chạy cắt ngang đường, YOLO sẽ khoanh vùng toàn bộ "Chiều dài hông xe" ($L \approx 4.0m$). Nếu đem số 4.0m này chia cho 1.6m, hệ thống sẽ tính sai khoảng cách, tưởng xe ở xa gấp 3 lần thực tế.
* **Nâng cấp (Mức A+):** Đưa vào một Heuristic kiểm tra Tỷ lệ khung hình (Aspect Ratio). Nếu hộp nhận diện có `chiều rộng / chiều cao > 1.5`, hệ thống tự động nhận diện đây là xe nằm ngang (Side-view) và chuyển sang dùng tiên nghiệm **Chiều dài (Length)** thay vì Chiều rộng (Width). Điều này cứu nguy cho các tình huống ngã tư ở Việt Nam.

### 3. Áp dụng Thuật toán Theo vết Đối tượng (IoU Tracker)
* **Vấn đề cũ:** Nhận diện lại từ đầu trên mỗi khung hình video (chỉ coi video là tập hợp các ảnh tĩnh rời rạc).
* **Nâng cấp:** Đã lập trình thêm module `src/tracker.py`, tính toán độ gối lên nhau (Intersection over Union - IoU) của các khung hình. Qua đó, cấp cho mỗi xe một **ID duy nhất** (VD: `[ID: 1] Car`). Đây là tiền đề bắt buộc để đo được vận tốc xe.

### 4. Lọc nhiễu bằng Bộ lọc Kalman (1D Kalman Filter)
* **Vấn đề cũ:** Số đo mét (Z) trên giao diện nhảy múa, giật liên tục (jitter) do hộp giới hạn (bounding box) của YOLO co giãn không bao giờ ổn định.
* **Nâng cấp:** Tích hợp thuật toán xử lý tín hiệu **Kalman Filter**. Bằng cách kết hợp dữ liệu dự đoán (predict) và dữ liệu đo đạc (update), đường cong khoảng cách $Z$ trở nên cực kỳ mượt mà.
* **Điểm ăn tiền:** Nhờ phương trình Kalman, hệ thống lấy ra được thông số **Tốc độ tiếp cận ($V_z$)** theo thời gian thực tính bằng km/h mà không cần trang bị phần cứng Radar đắt tiền!

### 5. Lọc nhiễu Cảnh báo bằng Hàm Mũ (EMA for TTC Flickering)
* **Vấn đề cũ:** Do tốc độ $V_z$ dao động nhỏ lẻ quanh mốc $0$, chỉ số TTC đôi lúc sẽ vọt lên vô cực rồi rớt xuống rất nhanh, làm màn hình cảnh báo chớp nháy (nháy đỏ rồi tắt) gây ức chế cho người lái.
* **Nâng cấp:** Cài đặt thêm bộ lọc **Exponential Moving Average (EMA)** vào chuỗi tính toán TTC. Bây giờ chỉ số TTC sẽ từ từ giảm và từ từ tăng, giúp cho màn hình cảnh báo trên bảng điều khiển rất ổn định và dịu mắt.

### 6. Xây dựng Hành Lang Va Chạm Ngang Động (ADAS Collision Corridor) & Phát Hiện Xe Đối Đầu / Lấn Làn Mất Lái
* **Vấn đề cũ:** 
  1. Cảnh báo nhị phân thô sơ hoặc phân dải tốc độ cố định dẫn đến việc các xe ở làn bên cạnh ($|X| > 2.5m$) hoặc xe đi bình thường ở cự ly xa ($Z > 20m$) bị nhiễu pixel $h_{pixel}$ của Pinhole làm nhảy số $V_z$ âm giả tạo, kích hoạt cảnh báo đỏ oan (False Alarm).
  2. Không có cơ chế nhận diện đặc thù cho các tình huống đường 2 chiều khi có phương tiện ngược chiều phóng nhanh hoặc mất lái lấn sang làn xe chủ đâm trực diện.
* **Nâng cấp (Mức A+ Đột phá Chuẩn ADAS):**
  - **Hành lang va chạm ngang động (Dynamic Collision Corridor):**
    Thiết lập phễu an toàn chuẩn theo làn đường: $X_{limit}(Z) = 1.4m + 0.035 \cdot Z$.
    Mọi phương tiện nằm ngoài hành lang này ($|X| > X_{limit}$, ví dụ xe ở làn ngược chiều qua dải phân cách cứng hoặc xe trên vỉa hè) được định danh là xe thuộc làn liền kề / lề đường, bounding box hiển thị màu xanh lá an toàn, hệ thống tuyệt đối không kích hoạt báo động sai.
  - **Lọc nhiễu dải xa (Far-range Noise Suppression):**
    Giới hạn vùng can thiệp cảnh báo tiếp cận ở $Z \le 18m$. Triệt tiêu hoàn toàn các cảnh báo ảo do rung lắc điểm ảnh ở khoảng cách xa.
  - **Ma trận nhận diện Mối đe dọa đa phân nhánh chuẩn ADAS 4 cấp độ (Multi-threat ADAS Matrix):**
    - 🚨 **[ĐỐI ĐẦU / LẤN LÀN NGUY CẤP]:** Kích hoạt khi có xe ngược chiều hoặc lấn làn mất lái lao thẳng vào hành lang xe chủ với tốc độ áp sát cao ($V_{closing} > 45\text{ km/h}$, $V_z < -1.0\text{ m/s}$, $Z \le 28m$, $TTC \le 2.0s$). Tự động mở rộng tầm quét lên $28m$ để tài xế có đủ thời gian đánh lái tránh va chạm trực diện.
    - 🚨 **[NGUY CƠ VA CHẠM CAO]:** Kích hoạt khi cự ly tiếp cận ở mức khẩn cấp cận kề ($TTC \le 1.0s$ và $V_z < -1.5\text{ m/s}$, hoặc cự ly cực gần sát đầu xe $Z \le 3.5m$).
    - ⚠️ **[CẢNH BÁO ÁP SÁT]:** Cảnh báo khi đang thu hẹp khoảng cách với xe phía trước ở cự ly vừa ($Z \le 18m$, $1.0s < TTC \le 2.5s$, $V_z < -0.6\text{ m/s}$).
    - 🟡 **[CỰ LY GẦN - ĐI SÁT XE TRƯỚC]:** Nhắc nhở giữ khoảng cách khi xe di chuyển sát phía trước nhưng không có nguy cơ đâm đụng đột ngột ($3.5m < Z \le 6.5m$, $|X| \le 1.5m$).

### 7. Tự động hóa luồng Video chuẩn Sản phẩm (Production-ready)
* **Vấn đề cũ:** Ép người dùng phải chọn kéo "Giới hạn số frame (60-300)" một cách thủ công, video đang chạy giữa chừng thì tắt phụt, rất thiếu chuyên nghiệp.
* **Nâng cấp:** Gỡ bỏ các thanh kéo thông số thừa thãi. Hệ thống tự động bóc tách số lượng khung hình tổng (Total frames) bằng thư viện OpenCV (`CAP_PROP_FRAME_COUNT`), duyệt qua toàn bộ video trơn tru và thể hiện thanh tiến trình (Progress Bar) chạy đủ 100%. Mang lại trải nghiệm phần mềm chuẩn chỉnh (UX mượt mà).

### 8. Đột phá Ứng dụng Thực tiễn: Hệ thống Chấm Điểm Lái Xe An Toàn Hành Trình (Trip Safety Score - Thang điểm 100)
* **Vấn đề cũ (Lỗ hổng lớn nhất về tính thực tế):** Hệ thống chỉ là một trang web xem video thụ động. Người dùng tải video lên, xem các ô vuông nhấp nháy cảnh báo rồi... hết! Không đọng lại bất kỳ giá trị nào cho tài xế hay doanh nghiệp sau khi tắt video.
* **Nâng cấp (Mức A+ Đột phá):** Chuyển đổi từ mô hình thử nghiệm thụ động sang **Hệ thống Quản lý Hành vi Lái xe & Hậu kiểm An toàn (Post-trip Fleet Safety & Driver Behavior Analytics)**:
  - Tự động chấm điểm chuyến đi trên thang 100 dựa trên mô hình trừ điểm theo mức độ nguy hiểm:
    - Sự kiện Khẩn cấp ($TTC < 1.5s$ hoặc $Z < 5m$): Trừ **8 điểm/lần**.
    - Sự kiện Nghiêm trọng ($1.5s \le TTC < 2.0s$): Trừ **4 điểm/lần**.
    - Sự kiện Nhẹ (vi phạm ngưỡng theo tốc độ): Trừ **1 điểm/lần**.
  - Xếp hạng chuẩn hóa với Huy hiệu trực quan:
    - 🏆 **XUẤT SẮC** ($\ge 90$ điểm): Kỹ năng lái xe chuẩn mực, giữ khoảng cách đệm tuyệt vời.
    - ✅ **AN TOÀN** ($75 - 89$ điểm): Lái xe cẩn trọng, kiểm soát tốt.
    - ⚠️ **CẦN CẢI THIỆN** ($55 - 74$ điểm): Còn nhiều tình huống bám đuôi gần, cần chú ý quan sát sớm.
    - 🚨 **NGUY CƠ CAO** ($< 55$ điểm): Thói quen phanh muộn, nguy cơ va chạm rất lớn.
  - Thống kê định lượng: Tỉ lệ thời gian an toàn (%), Cự ly trung bình ($Z_{avg}$), Cự ly tiếp cận gần nhất ($Z_{min}$).

### 9. Trích xuất Tự động Top 3 Khoảnh Khắc Suýt Va Chạm Nguy Hiểm Nhất (Blackbox Critical Snapshots)
* **Vấn đề cũ:** Nếu trong video 10 phút xảy ra sự cố suýt đâm nhau, người dùng không thể biết chính xác nó xảy ra ở giây thứ mấy, phải tua đi tua lại rất mất thời gian.
* **Nâng cấp:** Hệ thống tự động phân tích toàn bộ chuyến đi, tìm ra 3 thời điểm có **chỉ số TTC nhỏ nhất (nguy cơ va chạm cao nhất)** và chụp lại ảnh bằng chứng (Snapshot) trực tiếp từ camera:
  - Tích hợp **Bộ lọc dãn cách thời gian ($\ge 1.0$ giây)**: Đảm bảo 3 ảnh trích xuất đại diện cho 3 tình huống độc lập, loại trừ triệt để hiện tượng trùng lặp các khung hình liền kề của cùng một lần phanh.
  - Hiển thị trực quan: Thứ hạng (🥇🥈🥉), Mốc thời gian chính xác (Phút:Giây), Số thứ tự khung hình (Frame #), Cự ly thực tế (m), và Thời gian va chạm (TTC).

### 10. Trợ Lý Chẩn Đoán Lái Xe Cá Nhân Hóa (Driving Coach Assistant)
* **Vấn đề cũ:** Các phần mềm đồ án thường chỉ đưa ra các con số khô khan, người dùng bình thường không biết phải làm gì để lái xe tốt hơn.
* **Nâng cấp:** Tích hợp mô-đun tư vấn thông minh (Driving Coach), tự động phân tích dữ liệu chuyến đi và đưa ra lời khuyên cá nhân hóa:
  - Nếu có vi phạm khẩn cấp: Nhắc nhở quy tắc quan sát sớm hơn 3–4 giây.
  - Nếu cự ly trung bình quá gần ($< 8m$): Hướng dẫn thực hành "Quy tắc 2 giây".
  - Nếu phanh muộn liên tục: Cảnh báo về hao mòn má phanh, tốn nhiên liệu và gợi ý nới khoảng cách thêm 3–5m để xe trôi tự nhiên.
  - Nhận diện khi cự ly tiếp cận chạm ngưỡng báo động đỏ ($< 3m$) để cảnh báo nguy hiểm thực sự.

### 11. Tái Cấu Trúc Bảng Điều Khiển 4 Tab Chuyên Biệt & Khắc Phục Lỗi Viễn Trắc
* **Vấn đề cũ:** Toàn bộ video, biểu đồ và số liệu dồn cục vào 1 trang duy nhất; thẻ viễn trắc telemetry (FPS, Latency) bị lỗi in tràn dòng liên tục qua mỗi frame làm hỏng giao diện web.
* **Nâng cấp:**
  - Tái cấu trúc thành **4 Tab chuyên nghiệp**:
    1. `🎬 Xử Lý Video & Cảnh Báo Trực Tiếp`: Tập trung hoàn toàn vào video player, đèn báo va chạm và thanh viễn trắc cố định (In-place Telemetry Container với `st.empty()`), cập nhật mượt mà tại chỗ, không sinh dòng thừa.
    2. `🧑‍💼 Báo Cáo Chuyến Đi & Chẩn Đoán Lái Xe`: Không gian chuyên biệt dành riêng cho Bảng điểm an toàn, Top-3 khoảnh khắc suýt va chạm và Lời khuyên cá nhân hóa. Bổ sung nút **"🧪 Nạp Dữ Liệu Demo"** giúp hội đồng/người dùng trải nghiệm ngay mà không cần đợi chạy hết video dài.
    3. `🖼️ Trình Diễn Toán Học & Ngoại Lệ`: Không gian giải thích nguyên lý Pinhole, Side-view và Truncation cho hội đồng.
    4. `📊 Đánh Giá Định Lượng KITTI (MAE 3 Dải)`: Báo cáo benchmark khoa học độc quyền trên tập KITTI.
  - **Biểu đồ viễn trắc khoảng cách 3D (Z-Distance Trend Chart):** Vẽ đồ thị đường trực quan thể hiện sự biến thiên cự ly $Z$ qua từng frame của chuyến đi.
  - **Tối ưu hóa Trải nghiệm Người dùng (Không cần Tải CSV phiền toái):** Thay vì bắt người dùng tải các tệp CSV rời rạc về máy để mở Excel, toàn bộ số liệu đã được hiển thị **trực tiếp 100% trên giao diện Web**:
    - Tab 2: Bảng Thống Kê Định Lượng Chi Tiết Toàn Chuyến Đi + Bảng Nhật Ký Chi Tiết Toàn Bộ Sự Kiện Cảnh Báo (Incident Log).
    - Tab 4: Bảng Đối Chiếu Chi Tiết Từng Vật Thể (Ground Truth LiDAR vs Pinhole) + Bảng Hiệu Năng Từng Khung Hình (Latency/FPS).

---

### BẢNG TỔNG HỢP TIẾN HÓA CỦA ĐỀ TÀI TỪ BAN ĐẦU ĐẾN NAY

| Tiêu chí | Phiên bản Ban Đầu (Mức C) | Bản Cải Tiến Đợt 1 (Mức B $\rightarrow$ A) | Bản Hoàn Thiện Hiện Tại (Mức A+) |
| :--- | :--- | :--- | :--- |
| **Cơ chế Cảnh báo** | Cự ly tĩnh ($Z \le 10m$ báo đỏ) | $TTC \le 2.7s$ (Euro NCAP) | **Hành lang va chạm ADAS ($X_{limit}$) + 4 Phân Cấp (Đối đầu / Nguy cơ cao / Áp sát / Đi sát)** |
| **Góc nhìn xe (Orientation)** | Mặc định xe quay đuôi (Width 1.6m) | Heuristic Side-view ($AR > 1.5$ dùng Length 4m) | Tích hợp Fallback góc nhìn hông xe chuẩn xác |
| **Vật thể cắt mép (Truncation)** | Sai số lớn khi mất gầm/nóc | Truncation Fallback (chuyển sang Width) | Tự động thích ứng khi vật thể chạm đáy/đỉnh ảnh |
| **Theo vết (Tracking)** | Không có (Xử lý ảnh tĩnh rời rạc) | IoU Tracker gán Track ID duy nhất | Kalman Filter 1D ước lượng vận tốc $V_z$ (km/h) |
| **Ổn định cảnh báo** | Cảnh báo chớp nháy (Flickering) | Bộ lọc EMA làm mượt chuỗi TTC | Không còn hiện tượng nhấp nháy đèn sai lệch |
| **Đánh giá Khoa học** | Đo đạc cảm tính trên video | Tách biệt: MAE đo trên KITTI (3 dải) | MAE 3 dải (Gần/Vừa/Xa) + Boxplot + Scatter Plot |
| **Giá trị Thực tiễn** | Xem video cảnh báo rồi tắt | Không có hậu kiểm chuyến đi | **Bảng điểm an toàn 100đ + Top-3 khoảnh khắc + Driving Coach** |
| **Kiến trúc Giao diện** | 1 trang đơn sơ, lỗi tràn dòng | 3 Tab, báo cáo dồn vào Tab 1 | **4 Tab chuyên biệt, In-place Telemetry, Z-Trend Chart** |
| **Xem Dữ Liệu & Nhật Ký** | Không có báo cáo tổng kết | Phải tải tệp CSV về máy mở thủ công | **Trực quan 100% trên web: Bảng định lượng, Incident Log, Tra cứu LiDAR trực tiếp** |