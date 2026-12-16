# ADR 0061: Cài một lệnh như aaPanel, bỏ Web Wizard bắt buộc

- **Trạng thái:** Accepted (2026-12-15, người dùng yêu cầu: "chỉ cần chạy script là xong, cái nào cần cài thì cài trong panel")
- **Ngày:** 2026-12-15
- **Quyết định liên quan:** D-116 (thay một phần D-53 và `docs/planning/10-INSTALLER.md` §5), D-87 (DR vẫn dùng wizard)

## Bối cảnh

Sau `install.sh`, người dùng phải đi 10 bước Web Wizard (mã thiết lập, ngôn ngữ, Super Admin + MFA, truy cập panel,
stack, bảo mật, quota, backup, SMTP, tổng kết) mới vào được panel. Khi thử trên VM, việc này chậm và lặp lại mỗi lần
cài. aaPanel chỉ cần chạy script: cuối script in URL + tài khoản + mật khẩu, mọi phần mềm cài sau trong panel.

## Quyết định

1. `itso install` (all-in-one, control-plane) thêm bước `admin` sau `systemd`: gọi
   `artisan itso:admin-bootstrap --email=… --name=… --password-stdin` (argv cố định; mật khẩu chỉ qua stdin).
   - Email: `--admin-email` hoặc biến `ITSO_ADMIN_EMAIL`, mặc định `admin@itso.local`. Tên: `--admin-name`.
   - Mật khẩu: biến `ITSO_ADMIN_PASSWORD` (12–200 ký tự, không nhận qua cờ để khỏi lộ trong `ps`/lịch sử shell);
     trống thì sinh ngẫu nhiên 20 ký tự chữ + số dễ đọc, in **một lần** ở cuối, không lưu ở đâu.
   - Đã có SUPER_ADMIN (cài lại trên DB cũ) → không đổi gì, in "đã tạo trước đó".
   - Đánh dấu `settings.setup.installed_at` (wizard khóa), xếp job nền bảo mật như khi xong wizard (fail2ban + FIM;
     **không** áp tường lửa vì safe-apply cần người xác nhận trong trình duyệt).
2. Cuối cài in: URL (có đường vào bí mật), tài khoản, mật khẩu, vân tay chứng chỉ, bước tiếp theo.
3. **Sửa 2026-12-15 (người dùng: "2fa nếu bật thì tốt, ko bật thì vẫn chạy"):** MFA của Super Admin thành khuyến nghị.
   Setting `security.admin_mfa_required` (Cài đặt › Bảo mật) mặc định **tắt**; bật thì quay về hành vi cũ bên dưới.
   `/auth/me` có `mfa_enrollment_required`; Hồ sơ nhắc "Nên bật xác thực hai lớp" khi chưa bật. Thay một phần D-58/ADR 0028.
   Hành vi khi bật: MFA bắt buộc với Super Admin (ADR 0028): `RequireMfa` chặn mọi API trừ hồ sơ/đăng ký TOTP; giao diện chuyển SA
   chưa bật MFA tới Hồ sơ, có thông báo "Bật xác thực hai lớp để tiếp tục".
4. CLI: `itso default` in lại URL + tài khoản (như `bt default`); `itso admin reset-password|reset-mfa` bỏ trống email
   thì dùng Super Admin lưu trong `/etc/itso/panel.json` (`admin_email`).
5. Đường vào bí mật: Caddy phục vụ `/<entrance>` và `/<entrance>/` → đặt cookie `itso_entrance` (HttpOnly, Secure,
   SameSite=Lax, 30 ngày) rồi chuyển tới `/admin/`. Trang Admin (HTML/JS) thiếu cookie đúng → 404. API và Portal không
   đổi (API vẫn kiểm đăng nhập + MFA).
6. **Menu SSH như `bt`** (người dùng yêu cầu 2026-12-15: "tham khảo cách cài đặt và chạy ssh của aapanel… thay bt bằng itso"):
   `sudo itso` (không tham số, trên terminal) hiện menu số; `sudo itso <số>` chạy thẳng. Số giữ như aaPanel ở mục tương
   đương: 1 khởi động lại, 2 dừng, 3 bật, 4 tải lại web, 5 đổi mật khẩu (nhập ẩn, trống = ngẫu nhiên), 6 đổi tài khoản
   (email), 8 đổi cổng, 9 xóa cache, 10 gỡ khóa đăng nhập, 13 gỡ IP allowlist, 14 thông tin đăng nhập (= `itso default`),
   16 sửa panel, 22 log lỗi, 24 tắt MFA, 28 đổi đường vào bí mật, 0 thoát. Thêm `itso restart|stop|start|reload`.
   Dừng panel không ảnh hưởng website (nginx/php/db không thuộc `itso.target`). Lệnh artisan mới: `itso:admin-set-email`,
   `itso:login-unlock`, `itso:admin-reset-password --password-stdin`. Không có mục chạy lệnh tùy ý.
7. **Cài như aaPanel trên terminal:** hỏi "Cài ITSO Panel vào /opt/itso ngay bây giờ? (y/n)" và hỏi y/n khi preflight có
   cảnh báo (thay vì bắt chạy lại với `--yes`); không có terminal (script) thì giữ hành vi cũ. Cuối cài in khung "Chúc mừng!",
   URL Internet/nội bộ theo từng IPv4 của máy, tài khoản, mật khẩu, cảnh báo mở cổng ở security group, ghi chú chứng chỉ tự
   ký, thời gian cài. IP public sau NAT (VPS cloud) không tự biết được: dùng IP public của nhà cung cấp với cùng cổng + đường vào.
8. Web Wizard chỉ còn dùng cho `itso install --restore` (vẫn in mã thiết lập, D-87). `itso setup-code` giữ cho DR.

## Hệ quả

- Cài xong là đăng nhập được; Nginx/PHP/MariaDB (Server → Phần mềm), backup, SMTP, allowlist, tường lửa cấu hình trong
  panel; `/system/readiness` liệt kê việc còn thiếu.
- Mật khẩu sinh chỉ hiện trong terminal lúc cài; mất thì `sudo itso admin reset-password`.
- Truy cập thẳng `https://IP:PORT/admin/` khi chưa qua đường vào bí mật trả 404 (cố ý).
