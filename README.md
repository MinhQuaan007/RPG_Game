# RPG_Game


# Quái:
1. Phân loại:
- Tấn công: chỉ tấn công (có thể AOE)
- Phòng thủ: có hồi máu, có tạo giáp (bản thân hoặc quái khác), có hút DMG (ép người chơi phải target vào nó)
- Debuff: độc, choáng, giảm hồi máu, câm lặng
- Random: ngẫu nhiên 3 cái trên
2. Thông tin:
- Có hiện máu, chỉ số atkspeed
- Boss quái có thể ulti ?


# Nhân vật:
- Các chỉ số: máu, atk, atkspeed, def, miễn hiệu ứng(?)
- Có 1 ultimate và thanh nộ. Đầy thanh nộ mới được dùng.
- Có 2 skill: mỗi skill đều có cooldown riêng (đơn vị: lượt)
- Có đánh thường 3 kiểu (mỗi lượt chỉ chọn 1):
+ Công phá: ~150% chỉ số atk
+ Kỹ thuật: ~100% atk, tăng 20% thanh nộ
+ Tốc độ: ~80% atk, x2 atkspeed, 20% tỉ lệ crit (x2 dmg), tăng 5% thanh nộ


# Túi đồ:
1. Vật phẩm: (tối đa 5 slot)
- Thuốc: tăng chỉ số, hồi máu (tạm thời trong 1 level hoặc vĩnh viễn đến khi game over)
2. Trang bị:
- Ảnh hưởng chỉ số nhân vật

  
# Logic gameplay: 

1. Mỗi level:
- Trước 1 level: được tùy chỉnh đội hình (thay trang bị)
- Số nhân vật trên sân: 3
- Số quái trên sân: 1-5
- Battle:
+ Mỗi lượt, phe người chơi được chọn trước. Mỗi nhân vật chọn 1 mục tiêu trước sau đó mới tới hành động. Chỉ chọn 1 loại tấn công (đánh thường hoặc ult), xài bao nhiêu skill, vật phẩm tùy ý
+ Sau khi chọn xong, hệ thống sẽ tự quyết định các lựa chọn của quái. Sau đó sắp xếp các lựa chọn theo thứ tự atk speed giảm dần. Nếu bị choáng hoặc chết khi chưa đến thứ tự thì bỏ qua.
+ Quái nhỏ có tỉ lệ rớt 1 vật phẩm hoặc 1 trang bị, boss 100% rớt nhiều trang bị và thuốc

2. Cơ chế game over:
- Trò chơi xây theo cơ thế leo tháp: tổng cộng 40 tầng (level). Bắt đầu từ tầng 1 và win sau khi thắng tầng 50. Chết thì lại từ tầng 1.
- Mỗi tháp được generate theo cơ chế setseed
- Mỗi 7 level thường là 1 level boss -> 5 boss
- Máu hiện tại của nhân vật được lưu giữ xuyên suốt các tầng (đánh 1 boss xong là đội hình được hồi full máu), nếu 1 nhân vật chết thì coi như chết đến khi đánh 1 boss xong thì hồi sinh.
