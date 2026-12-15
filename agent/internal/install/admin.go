package install

import (
	"context"
	"errors"
	"fmt"
	"strings"
	"unicode/utf8"

	"itso.local/agent/internal/platform"
)

// D-116: cài một lệnh như aaPanel. itso install tạo luôn Super Admin và in URL + tài khoản + mật khẩu; Nginx/PHP/
// MariaDB, backup, SMTP… cài sau trong panel. MFA của Super Admin là khuyến nghị (người dùng chọn 2026-12-15), bật bắt buộc được trong Cài đặt
// (security.admin_mfa_required). Wizard web chỉ còn cho luồng khôi phục thảm họa (install --restore).

// DefaultAdminEmail là email đăng nhập mặc định của Super Admin đầu tiên.
const DefaultAdminEmail = "admin@itso.local"

// MinAdminPassword: độ dài tối thiểu như wizard/đổi mật khẩu trong panel.
const MinAdminPassword = 12

// passAlphabet: chữ và số dễ đọc, dễ gõ lại từ màn hình terminal (bỏ 0/O, 1/l/I).
const passAlphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"

type adminResult struct {
	Email     string
	Password  string // rỗng: không tạo ở lần chạy này (đã có Super Admin)
	Generated bool
}

// ValidateAdmin kiểm tùy chọn Super Admin trước khi cài (lỗi sớm, chưa đụng gì máy).
func ValidateAdmin(o Options) error {
	if o.AdminEmail != "" && !reEmail.MatchString(o.AdminEmail) {
		return fmt.Errorf("--admin-email không hợp lệ: %q", o.AdminEmail)
	}
	if o.AdminName != "" && (utf8.RuneCountInString(o.AdminName) < 2 || utf8.RuneCountInString(o.AdminName) > 120 || strings.ContainsAny(o.AdminName, "\x00\n\r")) {
		return errors.New("--admin-name phải dài 2–120 ký tự, một dòng")
	}
	if o.AdminPassword != "" && (len(o.AdminPassword) < MinAdminPassword || len(o.AdminPassword) > 200 || strings.ContainsAny(o.AdminPassword, "\x00\n\r")) {
		return fmt.Errorf("ITSO_ADMIN_PASSWORD phải dài %d–200 ký tự, một dòng", MinAdminPassword)
	}
	return nil
}

func stepAdmin(ctx context.Context, e *Env, o Options, _ *Release) error {
	if o.Restore {
		e.printf("  --restore: bỏ qua; quản trị viên được khôi phục cùng dữ liệu panel\n")
		return nil
	}
	email := strings.ToLower(o.AdminEmail)
	if email == "" {
		email = DefaultAdminEmail
	}
	name := o.AdminName
	if name == "" {
		name = "Super Admin"
	}
	pw, generated := o.AdminPassword, o.AdminPassword == ""
	if generated {
		var err error
		if pw, err = e.randomString(20, passAlphabet); err != nil {
			return err
		}
	}
	// Mật khẩu qua stdin (không nằm trong argv/ps). Lệnh in "ITSO_ADMIN created|exists <email>".
	r, err := e.artisanIn(ctx, []byte(pw+"\n"), "itso:admin-bootstrap", "--email="+email, "--name="+name, "--password-stdin", "--no-interaction")
	if err != nil {
		return err
	}
	res := &adminResult{Email: email, Password: pw, Generated: generated}
	for _, l := range strings.Split(string(r.Stdout), "\n") {
		if rest, ok := strings.CutPrefix(strings.TrimSpace(l), "ITSO_ADMIN exists "); ok {
			res = &adminResult{Email: strings.TrimSpace(rest)}
		}
	}
	e.admin = res
	var p Panel
	if _, err := e.readJSON(PanelFile, &p); err != nil {
		return err
	}
	if p.AdminEmail != res.Email {
		p.AdminEmail = res.Email
		return e.writeJSON(PanelFile, p, 0o644, platform.Owner{})
	}
	return nil
}

// artisanIn như artisan nhưng có stdin.
func (e *Env) artisanIn(ctx context.Context, stdin []byte, args ...string) (platform.Result, error) {
	cred, err := e.as("itso")
	if err != nil {
		return platform.Result{}, err
	}
	return e.run(ctx, platform.Cmd{Bin: "frankenphp", Args: append([]string{"php-cli", CurrentLink + "/api/artisan"}, args...), Stdin: stdin, As: cred})
}

// AdminEmail trả email Super Admin ghi trong panel.json (rỗng nếu cài bằng wizard cũ).
func (e *Env) AdminEmail() string {
	var p Panel
	_, _ = e.readJSON(PanelFile, &p)
	return p.AdminEmail
}

func (e *Env) printAdmin() {
	a := e.admin
	switch {
	case a != nil && a.Password != "":
		e.printf("Tài khoản:    %s\n", a.Email)
		if a.Generated {
			e.printf("Mật khẩu:     %s\n", a.Password)
			e.printf("              (chỉ in một lần, hãy lưu lại; quên thì: sudo itso admin reset-password)\n")
		} else {
			e.printf("Mật khẩu:     (theo ITSO_ADMIN_PASSWORD đã đặt)\n")
		}
	default:
		email := e.AdminEmail()
		if a != nil {
			email = a.Email
		}
		if email == "" {
			email = "(Super Admin đã có từ trước)"
		}
		e.printf("Tài khoản:    %s (đã tạo trước đó; quên mật khẩu: sudo itso admin reset-password)\n", email)
	}
}

// Default in lại thông tin đăng nhập (như `bt default` của aaPanel). Mật khẩu không lưu ở đâu nên không in lại
// được: dùng itso admin reset-password để đặt mật khẩu mới.
func (e *Env) Default() error {
	if e.CurrentVersion() == "" {
		return errors.New("ITSO Panel chưa cài")
	}
	if e.Role() == RoleNode {
		return errors.New("máy này là node: đăng nhập panel ở control plane")
	}
	email := e.AdminEmail()
	if email == "" {
		email = "(xem trong panel: Người dùng)"
	}
	e.printf("URL:          %s\n", e.URL())
	e.printf("Tài khoản:    %s\n", email)
	e.printf("Mật khẩu:     không lưu trên máy chủ; đặt mật khẩu mới: sudo itso admin reset-password\n")
	if fp, err := e.certFingerprint(); err == nil {
		e.printf("Chứng chỉ:    tự ký, SHA256 %s\n", fp)
	}
	return nil
}
