# installer

`install.sh` (bootstrap tối thiểu, mẫu ở `packaging/install.sh.in`) tải bản phát hành đã ký rồi chạy `itso install`.

Từ D-116 (ADR 0061) cài một lệnh như aaPanel:

```bash
sudo bash install.sh                                            # in URL + admin@itso.local + mật khẩu sinh ngẫu nhiên
sudo ITSO_ADMIN_PASSWORD='mật-khẩu-đủ-12-ký-tự' bash install.sh --admin-email ops@example.vn
sudo itso default                                               # in lại URL + tài khoản
sudo itso admin reset-password                                  # đặt mật khẩu mới cho Super Admin
```

Lần đăng nhập đầu, Super Admin phải bật MFA (TOTP). Nginx/PHP/MariaDB, backup, SMTP… cài trong panel.
Web Wizard chỉ còn cho `install --restore` (khôi phục thảm họa).
