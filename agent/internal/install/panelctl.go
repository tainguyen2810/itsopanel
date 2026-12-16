package install

import (
	"context"
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"

	"itso.local/agent/internal/platform"
)

// D-116: thao tác quản trị nhanh trên SSH như menu `bt` của aaPanel (itso / itso <số>). Mọi lệnh qua runner với argv
// cố định; giá trị người nhập (cổng, đường vào, email, mật khẩu) đều được kiểm trước, mật khẩu chỉ đi qua stdin.

// reservedPorts: cổng panel không được dùng (DB, Redis, relay, loopback enroll, cổng web hosting).
var reservedPorts = map[int]bool{80: true, 443: true, 3306: true, 5432: true, PGPort: true, 6379: true, 8080: true, RelayPort: true, 28480: true, 7811: true}

// reEntrance: đường vào bí mật, chữ thường + số (Caddyfile dùng làm path và trong biểu thức cookie).
var reEntrance = regexp.MustCompile(`^[a-z0-9]{4,32}$`)

// reservedEntrance trùng với route có sẵn của Caddyfile/SPA.
var reservedEntrance = map[string]bool{"admin": true, "portal": true, "api": true, "gateway": true, "sanctum": true, "design": true, "assets": true}

// ServiceAction: restart | stop | start | reload panel. Dữ liệu hosting (nginx, php, db) không phụ thuộc itso.target.
func (e *Env) ServiceAction(ctx context.Context, action string) error {
	switch action {
	case "restart", "stop", "start":
		if _, err := e.cmd(ctx, "systemctl", action, "itso.target"); err != nil {
			return err
		}
	case "reload":
		if _, err := e.cmd(ctx, "systemctl", "restart", "itso-web.service"); err != nil {
			return err
		}
	default:
		return fmt.Errorf("thao tác không hợp lệ %q", action)
	}
	msg := map[string]string{"restart": "Đã khởi động lại panel", "stop": "Đã dừng panel (website đang chạy không bị ảnh hưởng)",
		"start": "Đã khởi động panel", "reload": "Đã tải lại giao diện web của panel"}[action]
	e.printf("%s\n", msg)
	return nil
}

// SetAdminPassword đặt mật khẩu mới (12–200 ký tự) cho Super Admin; trống = sinh ngẫu nhiên và in ra.
func (e *Env) SetAdminPassword(ctx context.Context, email, pw string) error {
	if email == "" {
		email = e.AdminEmail()
	}
	if !reEmail.MatchString(email) {
		return fmt.Errorf("chưa biết email Super Admin hợp lệ (%q): dùng itso admin reset-password <email>", email)
	}
	generated := pw == ""
	if generated {
		var err error
		if pw, err = e.randomString(20, passAlphabet); err != nil {
			return err
		}
	} else if err := ValidateAdmin(Options{AdminPassword: pw}); err != nil {
		return errors.New("mật khẩu phải dài 12–200 ký tự, một dòng")
	}
	if _, err := e.artisanIn(ctx, []byte(pw+"\n"), "itso:admin-reset-password", "--email="+email, "--password-stdin", "--no-interaction"); err != nil {
		return err
	}
	e.printf("Đã đổi mật khẩu cho %s (mọi phiên đăng nhập cũ đã bị thu hồi)\n", email)
	if generated {
		e.printf("Mật khẩu mới: %s\n", pw)
	}
	return nil
}

// SetAdminEmail đổi email đăng nhập (tài khoản) của Super Admin.
func (e *Env) SetAdminEmail(ctx context.Context, oldEmail, newEmail string) error {
	if oldEmail == "" {
		oldEmail = e.AdminEmail()
	}
	newEmail = strings.ToLower(strings.TrimSpace(newEmail))
	if !reEmail.MatchString(oldEmail) || !reEmail.MatchString(newEmail) {
		return fmt.Errorf("email không hợp lệ: %q → %q", oldEmail, newEmail)
	}
	r, err := e.artisan(ctx, "itso:admin-set-email", "--email="+oldEmail, "--new-email="+newEmail, "--no-interaction")
	e.printf("%s", r.Stdout)
	if err != nil {
		return err
	}
	var p Panel
	if ok, err := e.readJSON(PanelFile, &p); err != nil || !ok {
		return err
	}
	if p.AdminEmail == "" || strings.EqualFold(p.AdminEmail, oldEmail) {
		p.AdminEmail = newEmail
		return e.writeJSON(PanelFile, p, 0o644, platform.Owner{})
	}
	return nil
}

// ChangePort đổi cổng HTTPS của panel: panel.json + ITSO_PANEL_PORT, dựng lại cache cấu hình, khởi động lại panel.
func (e *Env) ChangePort(ctx context.Context, port int) error {
	if port < 1024 || port > 65535 || reservedPorts[port] {
		return fmt.Errorf("cổng %d không dùng được (1024–65535, trừ cổng DB/Redis/relay)", port)
	}
	var p Panel
	if ok, err := e.readJSON(PanelFile, &p); err != nil || !ok {
		return errors.New("ITSO Panel chưa cài")
	}
	if p.Port == port {
		e.printf("Panel đã dùng cổng %d\n", port)
		return nil
	}
	if c := e.portsCheck(ctx, port); c.Status == Fail && strings.Contains(c.Detail, strconv.Itoa(port)) {
		return fmt.Errorf("cổng %d đang bị chương trình khác dùng", port)
	}
	p.Port = port
	if err := e.setEnv("ITSO_PANEL_PORT", strconv.Itoa(port)); err != nil {
		return err
	}
	if err := e.writeJSON(PanelFile, p, 0o644, platform.Owner{}); err != nil {
		return err
	}
	if err := e.rebuildAndRestart(ctx); err != nil {
		return err
	}
	e.printf("Đã đổi cổng panel sang %d. URL mới: %s\n", port, e.URL())
	e.printf("Lưu ý: mở cổng %d/tcp trên tường lửa của nhà cung cấp (security group) và trong Bảo mật › Tường lửa nếu đã bật.\n", port)
	return nil
}

// ChangeEntrance đổi đường vào bí mật; trống = sinh ngẫu nhiên 8 ký tự.
func (e *Env) ChangeEntrance(ctx context.Context, ent string) error {
	ent = strings.Trim(strings.ToLower(strings.TrimSpace(ent)), "/")
	if ent == "" {
		var err error
		if ent, err = e.randomString(8, lower); err != nil {
			return err
		}
	}
	if !reEntrance.MatchString(ent) || reservedEntrance[ent] {
		return fmt.Errorf("đường vào %q không hợp lệ: 4–32 chữ thường/số, không trùng admin, portal, api…", ent)
	}
	var p Panel
	if ok, err := e.readJSON(PanelFile, &p); err != nil || !ok {
		return errors.New("ITSO Panel chưa cài")
	}
	p.Entrance = ent
	if err := e.setEnv("ITSO_ENTRANCE", ent); err != nil {
		return err
	}
	if err := e.writeJSON(PanelFile, p, 0o644, platform.Owner{}); err != nil {
		return err
	}
	if _, err := e.cmd(ctx, "systemctl", "restart", "itso-web.service"); err != nil {
		return err
	}
	e.printf("Đã đổi đường vào bí mật. URL mới: %s\n", e.URL())
	return nil
}

// ClearCache xóa rồi dựng lại cache Laravel (config/route/view) và khởi động lại panel.
func (e *Env) ClearCache(ctx context.Context) error {
	if err := e.rebuildAndRestart(ctx); err != nil {
		return err
	}
	e.printf("Đã xóa cache panel\n")
	return nil
}

// LoginUnlock gỡ khóa đăng nhập do nhập sai nhiều lần.
func (e *Env) LoginUnlock(ctx context.Context) error {
	r, err := e.artisan(ctx, "itso:login-unlock", "--no-interaction")
	e.printf("%s", r.Stdout)
	return err
}

func (e *Env) rebuildAndRestart(ctx context.Context) error {
	if _, err := e.artisan(ctx, "optimize:clear"); err != nil {
		return err
	}
	if _, err := e.artisan(ctx, "optimize"); err != nil {
		return err
	}
	_, err := e.cmd(ctx, "systemctl", "restart", "itso.target")
	return err
}

// setEnv thay (hoặc thêm) dòng KEY=value trong /etc/itso/itso.env, giữ quyền root:itso 0640.
func (e *Env) setEnv(key, value string) error {
	if strings.ContainsAny(value, "\n\r\x00") {
		return errors.New("giá trị không hợp lệ")
	}
	cur := e.readFile(EnvFile)
	if cur == "" {
		return fmt.Errorf("không đọc được %s", EnvFile)
	}
	lines := strings.Split(strings.TrimRight(cur, "\n"), "\n")
	found := false
	for i, l := range lines {
		if strings.HasPrefix(l, key+"=") {
			lines[i], found = key+"="+value, true
		}
	}
	if !found {
		lines = append(lines, key+"="+value)
	}
	_, err := e.FS.WriteAtomic(EnvFile, []byte(strings.Join(lines, "\n")+"\n"), 0o640, e.rootGroup("itso"))
	return err
}
