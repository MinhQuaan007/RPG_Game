# Turn-Based RPG — Đặc Tả Gameplay

Trò chơi nhập vai chiến đấu theo lượt phong cách leo tháp (*roguelike*), sinh màn chơi theo `seed` cố định và đề cao tính chiến thuật trong việc phối hợp kỹ năng, chọn kiểu đánh và quản lý tài nguyên qua từng tầng.

---

## 1. Hệ thống Nhân vật

### Chỉ số cơ bản
* **Máu (`HP`):** Lượng sinh lực của nhân vật (được bảo lưu xuyên suốt các tầng).
* **Tấn công (`ATK`):** Sát thương cơ bản dùng để tính toán đòn đánh và kỹ năng.
* **Tốc độ đánh (`ATK Speed`):** Quyết định thứ tự hành động trong mỗi lượt.
* **Phòng thủ (`DEF`):** Giảm lượng sát thương nhận vào.
* **Miễn hiệu ứng (`Status Resist`):** Tỉ lệ kháng lại các hiệu ứng bất lợi (từ `0%` đến `100%`).

### Cơ chế Kỹ năng & Thanh nộ
* **Kỹ năng chủ động (2 Skill):** Mỗi nhân vật sở hữu 2 kỹ năng riêng biệt; mỗi kỹ năng có thời gian hồi chiêu (`Cooldown`) tính theo số lượt.
* **Kỹ năng tối thượng (1 Ultimate):** Tích lũy thông qua thanh nộ; chỉ có thể kích hoạt khi thanh nộ đạt **100%**.

### Đánh thường (3 kiểu — mỗi lượt chọn 1)

| Kiểu đánh | Sát thương | Tốc độ (`ATK Speed`) | Nộ hồi thêm | Hiệu ứng đặc biệt |
| :--- | :---: | :---: | :---: | :--- |
| **Công phá (Buster)** | `~150% ATK` | `1.0x` | `+0%` | Chuyên dồn sát thương đơn mục tiêu |
| **Kỹ thuật (Art)** | `~100% ATK` | `1.0x` | `+20%` | Ưu tiên tích thanh nộ nhanh |
| **Tốc độ (Quick)** | `~80% ATK` | `2.0x` | `+5%` | `20%` tỉ lệ chí mạng (`x2 DMG`), ưu tiên đánh trước |

---

## 2. Hệ thống Quái vật

### Phân loại hành vi (AI)

| Phân loại | Đặc điểm hành vi trong trận |
| :--- | :--- |
| **Tấn công (Aggressive)** | Chỉ tập trung gây sát thương (đơn mục tiêu hoặc diện rộng `AOE`). |
| **Phòng thủ (Defensive)** | Hồi máu, tạo giáp ảo cho bản thân/đồng minh, hoặc kích hoạt **Hút sát thương (Taunt)** ép người chơi phải nhắm vào nó. |
| **Gây hiệu ứng (Debuff)** | Gây các trạng thái bất lợi kéo dài nhiều lượt: **Độc**, **Choáng**, **Giảm hồi máu**, **Câm lặng**. |
| **Ngẫu nhiên (Random)** | Chọn ngẫu nhiên hành vi từ 3 nhóm trên mỗi lượt. |

### Thông tin hiển thị & Boss
* Hiển thị công khai lượng máu (`HP`) và chỉ số tốc độ (`ATK Speed`) của từng quái trên sân.
* **Boss tầng:** Sở hữu kỹ năng tối thượng (**Ultimate**) kích hoạt theo chu kỳ hồi chiêu và miễn nhiễm hoặc có kháng hiệu ứng khống chế cao.

---

## 3. Túi đồ & Trang bị

* **Vật phẩm tiêu hao (Tối đa `5 slot`):** Gồm các loại thuốc hồi máu hoặc tăng chỉ số (hiệu lực tạm thời trong 1 tầng hoặc vĩnh viễn cho đến khi *Game Over*).
* **Trang bị:** Vũ khí, giáp và phụ kiện lắp trực tiếp cho nhân vật để cộng thêm các chỉ số chiến đấu (`HP`, `ATK`, `DEF`, `ATK Speed`, `Status Resist`).

---

## 4. Logic Gameplay & Vòng lặp Leo tháp

### Cấu trúc một tầng (Level)
1. **Giai đoạn chuẩn bị:** Trước khi vào tầng mới, người chơi được tùy chỉnh đội hình và thay đổi trang bị cho nhân vật.
2. **Bố cục sân đấu:** **3 nhân vật** phe người chơi đối đầu với **1–5 quái vật**.
3. **Diễn biến 1 lượt đánh (Turn):**
   * **Bước 1 — Người chơi chọn lệnh:** Từng nhân vật chọn mục tiêu và hành động gồm: **1 hành động tấn công chính** (*Đánh thường* hoặc *Ultimate*), kèm theo sử dụng *Skill* và *Vật phẩm*.
   * **Bước 2 — Hệ thống quyết định cho Quái:** AI của từng quái vật tự động chọn mục tiêu và chiêu thức.
   * **Bước 3 — Thực thi theo thứ tự tốc độ:** Toàn bộ hành động được sắp xếp giảm dần theo chỉ số `ATK Speed`. Nếu đối tượng bị **Choáng** hoặc bị **hạ gục** trước khi đến lượt thì hành động của đối tượng đó bị bỏ qua.
4. **Phần thưởng sau trận:**
   * **Quái thường:** Có tỉ lệ rớt ngẫu nhiên 1 vật phẩm hoặc 1 trang bị.
   * **Boss:** `100%` rớt nhiều trang bị và thuốc.

### Cơ chế Leo tháp & Game Over
* **Quy mô tháp:** Tổng cộng **40 tầng** (cứ sau **7 tầng thường** sẽ gặp **1 tầng Boss** tại các mốc tầng `8, 16, 24, 32, 40` — tổng cộng **5 Boss**).
* **Tính tái lập:** Mỗi lần bắt đầu tháp mới được sinh ngẫu nhiên dựa trên `seed` (`setseed`).
* **Quy tắc sinh tồn:**
  * Máu hiện tại của nhân vật được giữ nguyên xuyên suốt các tầng thường; nhân vật bị hạ gục sẽ tạm khóa cho đến khi tiêu diệt xong Boss tiếp theo.
  * Sau khi hạ gục mỗi **Boss**, toàn bộ đội hình được **hồi đầy 100% máu** và **hồi sinh** các thành viên đã ngã xuống.
  * **Điều kiện thắng / thua:** Chiến thắng khi vượt qua **tầng 40**; nếu toàn bộ đội hình bị tiêu diệt ở bất kỳ tầng nào sẽ **Game Over** và bắt đầu lại từ **tầng 1**.
