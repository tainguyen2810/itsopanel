package main

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"

	"golang.org/x/sys/unix"

	"itso.local/agent/internal/install"
)

// Menu SSH như `bt` của aaPanel (D-116): `sudo itso` hiện danh sách số, `sudo itso <số>` chạy thẳng (vd. itso 14 = bt 14).
// Số giữ giống aaPanel ở các mục tương đương để người quen aaPanel gõ được ngay.

type menuItem struct {
	n     int
	label string
	run   func(ctx context.Context, e *install.Env, p *prompter) error
}

var menuItems = []menuItem{
	{1, "Khởi động lại panel", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.ServiceAction(ctx, "restart") }},
	{2, "Dừng panel", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.ServiceAction(ctx, "stop") }},
	{3, "Khởi động panel", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.ServiceAction(ctx, "start") }},
	{4, "Tải lại giao diện web", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.ServiceAction(ctx, "reload") }},
	{5, "Đổi mật khẩu Super Admin", func(ctx context.Context, e *install.Env, p *prompter) error {
		pw, err := p.secret("Mật khẩu mới (bỏ trống = sinh ngẫu nhiên): ")
		if err != nil {
			return err
		}
		if pw != "" {
			again, err := p.secret("Nhập lại mật khẩu: ")
			if err != nil {
				return err
			}
			if again != pw {
				return errors.New("hai lần nhập không khớp")
			}
		}
		return e.SetAdminPassword(ctx, "", pw)
	}},
	{6, "Đổi tài khoản đăng nhập (email)", func(ctx context.Context, e *install.Env, p *prompter) error {
		v, err := p.line(fmt.Sprintf("Email mới (hiện tại: %s): ", orDash(e.AdminEmail())))
		if err != nil {
			return err
		}
		return e.SetAdminEmail(ctx, "", v)
	}},
	{8, "Đổi cổng panel", func(ctx context.Context, e *install.Env, p *prompter) error {
		v, err := p.line("Cổng mới (1024–65535): ")
		if err != nil {
			return err
		}
		port, err := strconv.Atoi(strings.TrimSpace(v))
		if err != nil {
			return fmt.Errorf("cổng không hợp lệ %q", v)
		}
		return e.ChangePort(ctx, port)
	}},
	{9, "Xóa cache panel", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.ClearCache(ctx) }},
	{10, "Gỡ khóa đăng nhập (nhập sai nhiều lần)", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.LoginUnlock(ctx) }},
	{13, "Gỡ giới hạn IP truy cập (IP allowlist Admin)", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.AllowlistReset(ctx) }},
	{14, "Xem thông tin đăng nhập (itso default)", func(_ context.Context, e *install.Env, _ *prompter) error { return e.Default() }},
	{16, "Sửa panel (itso repair --fix)", func(ctx context.Context, e *install.Env, _ *prompter) error {
		cs, err := e.Repair(ctx, true)
		if err != nil {
			return err
		}
		e.PrintChecks(cs)
		if install.Failed(cs) {
			return errors.New("repair còn mục FAIL")
		}
		return nil
	}},
	{22, "Xem log lỗi panel", func(ctx context.Context, e *install.Env, _ *prompter) error { return e.Logs(ctx, "web", 200) }},
	{24, "Tắt MFA của Super Admin (mất thiết bị xác thực)", func(ctx context.Context, e *install.Env, _ *prompter) error {
		return e.AdminReset(ctx, "reset-mfa", "")
	}},
	{28, "Đổi đường vào bí mật", func(ctx context.Context, e *install.Env, p *prompter) error {
		v, err := p.line("Đường vào mới, 4–32 chữ thường/số (bỏ trống = ngẫu nhiên): ")
		if err != nil {
			return err
		}
		return e.ChangeEntrance(ctx, v)
	}},
}

func orDash(s string) string {
	if s == "" {
		return "-"
	}
	return s
}

func printMenu(w io.Writer) {
	fmt.Fprintln(w, "===================== ITSO Panel =====================")
	half := (len(menuItems) + 1) / 2
	for i := 0; i < half; i++ {
		l := fmt.Sprintf("(%d) %s", menuItems[i].n, menuItems[i].label)
		r := ""
		if i+half < len(menuItems) {
			r = fmt.Sprintf("(%d) %s", menuItems[i+half].n, menuItems[i+half].label)
		}
		fmt.Fprintf(w, "%-46s %s\n", l, r)
	}
	fmt.Fprintln(w, "(0) Thoát")
	fmt.Fprintln(w, "======================================================")
}

// menuCmd: không có số → hiện menu rồi hỏi số; có số → chạy thẳng mục đó.
func menuCmd(ctx context.Context, e *install.Env, choice string, out io.Writer) error {
	p := newPrompter(stdin, out)
	if choice == "" {
		printMenu(out)
		v, err := p.line("Chọn số: ")
		if err != nil {
			return err
		}
		choice = strings.TrimSpace(v)
	}
	n, err := strconv.Atoi(choice)
	if err != nil {
		return fmt.Errorf("%w: lựa chọn %q", errUsage, choice)
	}
	if n == 0 {
		return nil
	}
	for _, it := range menuItems {
		if it.n == n {
			return it.run(ctx, e, p)
		}
	}
	return fmt.Errorf("không có mục %d (gõ sudo itso để xem menu)", n)
}

type prompter struct {
	r   *bufio.Reader
	f   *os.File // stdin thật (để tắt echo khi nhập mật khẩu); nil trong test
	out io.Writer
}

func newPrompter(in io.Reader, out io.Writer) *prompter {
	p := &prompter{r: bufio.NewReader(in), out: out}
	if f, ok := in.(*os.File); ok && isTerminal(f) {
		p.f = f
	}
	return p
}

func (p *prompter) line(q string) (string, error) {
	fmt.Fprint(p.out, q)
	s, err := p.r.ReadString('\n')
	if err != nil && (err != io.EOF || s == "") {
		return "", errors.New("không đọc được dữ liệu nhập")
	}
	return strings.TrimRight(s, "\r\n"), nil
}

// secret đọc một dòng không hiện ký tự trên terminal.
func (p *prompter) secret(q string) (string, error) {
	if p.f == nil {
		return p.line(q)
	}
	fd := int(p.f.Fd())
	old, err := unix.IoctlGetTermios(fd, unix.TCGETS)
	if err != nil {
		return p.line(q)
	}
	t := *old
	t.Lflag &^= unix.ECHO
	if err := unix.IoctlSetTermios(fd, unix.TCSETS, &t); err != nil {
		return p.line(q)
	}
	defer func() { _ = unix.IoctlSetTermios(fd, unix.TCSETS, old) }()
	s, err := p.line(q)
	fmt.Fprintln(p.out)
	return s, err
}

func isTerminal(f *os.File) bool {
	_, err := unix.IoctlGetTermios(int(f.Fd()), unix.TCGETS)
	return err == nil
}
