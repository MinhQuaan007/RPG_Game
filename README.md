# Turn-Based RPG

Trò chơi nhập vai chiến đấu theo lượt phong cách leo tháp (*roguelike*), sinh màn chơi theo `seed` cố định và đề cao tính chiến thuật trong việc phối hợp kỹ năng, chọn kiểu đánh và quản lý tài nguyên qua từng tầng.

## Thông tin nhóm

| MSSV | Họ và tên | Phần phụ trách |
| :--- | :--- | :--- |
| `25122086` | `Nguyễn Hoàng Minh Quân` | Hệ thống nhân vật (`Entity`, `Hero`), kỹ năng & hiệu ứng (`skill.py`), vật phẩm & túi đồ (`item.py`), Class Diagram |
| `25122076` | `Trần Trung Kiên` | Hệ thống quái vật & Boss (`Monster`, `Boss`), hành vi AI (`ai.py`), lõi chiến đấu (`battle.py`), kiểm thử AI & Battle |

---
## Cài đặt và Chạy

### Yêu cầu môi trường
* **Python 3.12** trở lên.

### Cài đặt
Mở terminal tại thư mục gốc của dự án (`RPG_Game`):

```powershell
# Tạo và kích hoạt môi trường ảo (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# (Nếu dùng Command Prompt - cmd)
# .venv\Scripts\activate.bat

# Cài đặt package ở chế độ editable và các công cụ kiểm tra
pip install -e .
pip install ruff mypy pytest pytest-cov
```

### Chạy kiểm tra mã nguồn và kiểm thử đơn vị
```powershell
# Kiểm tra phong cách và lỗi tĩnh với Ruff
ruff check .

# Kiểm tra kiểu dữ liệu nghiêm ngặt với mypy
mypy --strict src

# Chạy toàn bộ unit test với pytest
pytest

# (Mốc 2) Chạy kiểm thử kèm báo cáo độ phủ (coverage)
pytest --cov=src --cov-report=term-missing
```

### Khởi chạy ứng dụng
```powershell
python -m rpg_game
```

---
# Đặc tả Gameplay
## 1. Hệ thống Nhân vật

### Chỉ số cơ bản
* **Máu (`HP`):** Lượng sinh lực của nhân vật (được bảo lưu xuyên suốt các tầng, luôn nằm trong khoảng `[0, max_hp]`).
* **Tấn công (`ATK`):** Sát thương cơ bản dùng để tính toán đòn đánh và kỹ năng.
* **Tốc độ đánh (`ATK Speed`):** Quyết định thứ tự hành động trong mỗi lượt.
* **Phòng thủ (`DEF`):** Giảm lượng sát thương trực tiếp nhận vào (sát thương thực tế tối thiểu là `1` nếu đòn đánh có sát thương `> 0`; hiệu ứng mất máu theo lượt như **Độc** trừ thẳng vào `HP`).
* **Kháng hiệu ứng (`Status Resist`):** Tỉ lệ kháng lại các hiệu ứng bất lợi (từ `0%` đến `100%`).

### Các lớp nhân vật (Hero)
* Gồm **4 lớp anh hùng** kế thừa từ lớp trừu tượng `Hero`: **`Warrior`**, **`Mage`**, **`Archer`**, **`Tanker`**.
* Không dùng hệ thống Level/EXP; thay vào đó mỗi lớp nhân vật có hệ số tăng trưởng riêng (`growth_rate`) dùng để tăng các chỉ số cơ bản (`MAX HP`, `ATK`, `DEF`, `ATK Speed`) sau mỗi lần vượt qua Boss.

### Cơ chế Kỹ năng & Thanh nộ
* **Kỹ năng chủ động (2 Skill):** Mỗi nhân vật sở hữu 2 kỹ năng riêng biệt; mỗi kỹ năng có thời gian hồi chiêu (`Cooldown`) tính theo số lượt.
* **Kỹ năng tối thượng (1 Ultimate):** Tích lũy thông qua thanh nộ; chỉ có thể kích hoạt khi thanh nộ đạt **100%**.

### Đánh thường (3 kiểu — mỗi lượt chọn 1)

| Kiểu đánh | Sát thương | Tốc độ (`ATK Speed`) | Nộ hồi thêm | Hiệu ứng đặc biệt |
| :--- | :---: | :---: | :---: | :--- |
| **Công phá (`power`)** | `150% ATK` | `1.0x` | `+0%` | Chuyên dồn sát thương đơn mục tiêu |
| **Kỹ thuật (`technique`)** | `100% ATK` | `1.0x` | `+20%` | Ưu tiên tích thanh nộ nhanh |
| **Tốc độ (`speed`)** | `80% ATK` | `2.0x` | `+5%` | `20%` tỉ lệ chí mạng (`x2 DMG`) |

---

## 2. Hệ thống Quái vật

### Phân loại hành vi (AI)

| Phân loại | Đặc điểm hành vi trong trận |
| :--- | :--- |
| **Tấn công (Aggressive)** | Chỉ tập trung gây sát thương (đơn mục tiêu hoặc diện rộng `AOE`). |
| **Phòng thủ (Defensive)** | Hồi máu, tạo giáp ảo cho bản thân/đồng minh, hoặc kích hoạt **Hút sát thương (Taunt)** ép người chơi phải nhắm vào nó. |
| **Gây hiệu ứng (Debuff)** | Gây các trạng thái bất lợi kéo dài nhiều lượt: **Độc**, **Choáng**, **Giảm hồi máu**, **Câm lặng**, **Giảm chỉ số**. |
| **Ngẫu nhiên (Random)** | Chọn ngẫu nhiên hành vi từ 3 nhóm trên mỗi lượt. |

### Thông tin hiển thị & Boss
* Hiển thị công khai lượng máu (`HP`) và chỉ số tốc độ (`ATK Speed`) của từng quái trên sân.
* **Boss tầng:** Sở hữu kỹ năng tối thượng (**Ultimate**) kích hoạt theo chu kỳ (người chơi có thể biết khi nào).

---

## 3. Hệ thống Hiệu ứng trạng thái (`StatusEffect`)

Các hiệu ứng kéo dài nhiều lượt (dùng chung cho cả Nhân vật và Quái vật) được quản lý qua lớp trừu tượng `StatusEffect`:
* **Cơ chế chung:** Mỗi hiệu ứng có số lượt tồn tại (`duration`), tự giảm `1` lượt sau mỗi vòng (`tick`), hết hạn khi `duration == 0`, và được phân loại **Buff** / **Debuff** (Debuff chịu ảnh hưởng của `Status Resist`). Nếu bị áp lại một hiệu ứng đang có, thời gian tồn tại được cập nhật theo giá trị lớn hơn (`max`).
* **Các hiệu ứng chính:**
  * **Độc (`PoisonEffect`):** Trừ thẳng lượng `HP` cố định mỗi lượt (mặc định `3` lượt).
  * **Choáng (`StunEffect`):** Khóa toàn bộ hành động trong lượt (`blocks_action`, mặc định `1` lượt).
  * **Câm lặng (`SilenceEffect`):** Khóa kỹ năng (`block_skills`, mặc định `1` lượt) — nếu đối tượng đã chọn dùng Skill trong lượt đó sẽ bị chuyển về đánh thường; nếu vốn chọn đánh thường thì giữ nguyên.
  * **Tăng / Giảm chỉ số (`StatModifyEffect`):** Thay đổi một hoặc nhiều chỉ số theo giá trị cố định (`flat`), theo phần trăm (`percent`), hoặc kết hợp cả hai (mặc định `2` lượt).
* **Hiệu ứng mở rộng:** **Hút sát thương (`Taunt`)**, **Giảm hồi máu (`HealReduction`)**, **Giáp ảo (`Shield`)**.

---

## 4. Túi đồ & Trang bị

* **Vật phẩm tiêu hao (Tối đa `5 slot`):** Gồm các loại thuốc hồi máu hoặc tăng chỉ số (hiệu lực tạm thời trong 1 tầng hoặc vĩnh viễn cho đến khi *Game Over*).
* **Trang bị:** Vũ khí (`weapon`) và giáp (`armor`) lắp trực tiếp cho nhân vật (có thể mở rộng thêm phụ kiện) để cộng thêm các chỉ số chiến đấu (`HP`, `ATK`, `DEF`, `ATK Speed`, `Status Resist`).

---

## 5. Logic Gameplay & Vòng lặp Leo tháp

### Cấu trúc một tầng (Level)
1. **Giai đoạn chuẩn bị:** Trước khi vào tầng mới, người chơi được tùy chỉnh đội hình và thay đổi trang bị cho nhân vật.
2. **Bố cục sân đấu:** **3 nhân vật** phe người chơi đối đầu với **1–5 quái vật**.
3. **Diễn biến 1 lượt đánh (Turn):**
   * **Bước 1 — Người chơi chọn lệnh:** Từng nhân vật chọn mục tiêu và hành động gồm: **1 hành động tấn công chính** (*Đánh thường* hoặc *Ultimate*), kèm theo sử dụng *Skill* và *Vật phẩm*.
   * **Bước 2 — Hệ thống quyết định cho Quái:** AI của từng quái vật tự động chọn mục tiêu và chiêu thức.
   * **Bước 3 — Thực thi theo thứ tự tốc độ:** Toàn bộ hành động được sắp xếp giảm dần theo chỉ số `ATK Speed`. Nếu đối tượng bị **Choáng** hoặc bị **hạ gục** trước khi đến lượt thì hành động của đối tượng đó bị bỏ qua; nếu bị **Câm lặng** mà đã chọn dùng *Skill* thì hành động được chuyển về **đánh thường** (nếu đã chọn đánh thường thì giữ nguyên). Cuối lượt, các hiệu ứng trạng thái kích hoạt và giảm thời gian tồn tại (`tick`).
4. **Phần thưởng sau trận:**
   * **Quái thường:** Có tỉ lệ rớt ngẫu nhiên 1 vật phẩm hoặc 1 trang bị.
   * **Boss:** `100%` rớt nhiều trang bị và vật phẩm.

### Cơ chế Leo tháp & Game Over
* **Quy mô tháp:** Tổng cộng **40 tầng** (cứ sau **7 tầng thường** sẽ gặp **1 tầng Boss** tại các mốc tầng `8, 16, 24, 32, 40` — tổng cộng **5 Boss**).
* **Tính tái lập:** Mỗi lần bắt đầu tháp mới được sinh ngẫu nhiên dựa trên `seed` (`setseed`).
* **Quy tắc sinh tồn:**
  * Máu hiện tại của nhân vật được giữ nguyên xuyên suốt các tầng thường; nhân vật bị hạ gục sẽ tạm khóa cho đến khi tiêu diệt xong Boss tiếp theo.
  * Sau khi hạ gục mỗi **Boss**, toàn bộ đội hình được **hồi đầy 100% máu**, **hồi sinh** các thành viên đã ngã xuống, đồng thời **tăng các chỉ số cơ bản** (`max_hp`, `ATK`, `DEF`, `ATK Speed`) theo `growth_rate` riêng của từng lớp nhân vật.
  * **Điều kiện thắng / thua:** Chiến thắng khi vượt qua **tầng 40**; nếu toàn bộ đội hình bị tiêu diệt ở bất kỳ tầng nào sẽ **Game Over** và bắt đầu lại từ **tầng 1**.




