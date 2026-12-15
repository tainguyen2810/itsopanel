# installer

`install.sh` (bootstrap tối thiểu, mẫu ở `packaging/install.sh.in`) tải bản phát hành đã ký rồi chạy `itso install`.

Từ D-116 (ADR 0061) cài một lệnh như aaPanel:

```bash
URL=https://<máy chủ phát hành>/install.sh && curl -fsSLo install.sh "$URL" && sudo bash install.sh
sudo bash install.sh                                            # in URL + admin@itso.local + mật khẩu sinh ngẫu nhiên
sudo ITSO_ADMIN_PASSWORD='mật-khẩu-đủ-12-ký-tự' bash install.sh --admin-email ops@example.vn
sudo itso default                                               # in lại URL + tài khoản
sudo itso admin reset-password                                  # đặt mật khẩu mới cho Super Admin
sudo itso                                                       # menu số như "bt" của aaPanel
sudo itso 14                                                    # chạy thẳng mục 14 (= itso default)
```

Menu `sudo itso`:

| Số | Việc | Số | Việc |
|---|---|---|---|
| 1 | Khởi động lại panel | 10 | Gỡ khóa đăng nhập |
| 2 | Dừng panel | 13 | Gỡ IP allowlist Admin |
| 3 | Khởi động panel | 14 | Xem thông tin đăng nhập |
| 4 | Tải lại giao diện web | 16 | Sửa panel |
| 5 | Đổi mật khẩu Super Admin | 22 | Xem log lỗi panel |
| 6 | Đổi tài khoản (email) | 24 | Tắt MFA của Super Admin |
| 8 | Đổi cổng panel | 28 | Đổi đường vào bí mật |
| 9 | Xóa cache panel | 0 | Thoát |

Chạy `install.sh` trên terminal sẽ hỏi y/n trước khi cài (như aaPanel); thêm `--yes` để không hỏi.

MFA (TOTP) cho Super Admin là khuyến nghị: bật ở Hồ sơ; muốn bắt buộc thì bật "Bắt buộc MFA cho Super Admin" trong Cài đặt › Bảo mật. Nginx/PHP/MariaDB, backup, SMTP… cài trong panel.
Web Wizard chỉ còn cho `install --restore` (khôi phục thảm họa).
