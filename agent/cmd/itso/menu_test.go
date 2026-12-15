package main

import (
	"bytes"
	"context"
	"strings"
	"testing"
)

func TestMenu(t *testing.T) {
	var out bytes.Buffer
	printMenu(&out)
	for _, want := range []string{"(1) Khởi động lại panel", "(5) Đổi mật khẩu Super Admin", "(14) Xem thông tin đăng nhập", "(28) Đổi đường vào bí mật", "(0) Thoát"} {
		if !strings.Contains(out.String(), want) {
			t.Fatalf("thiếu %q:\n%s", want, out.String())
		}
	}
	old := stdin
	defer func() { stdin = old }()
	base := []string{"--root", t.TempDir(), "--sandbox"}
	for _, tc := range []struct {
		args  []string
		input string
		code  int
		want  string
	}{
		{nil, "", 2, "Dùng:"},                                 // không có terminal → hướng dẫn
		{[]string{"menu"}, "0\n", 0, "(14) Xem thông tin"},    // hiện menu, 0 = thoát
		{[]string{"menu"}, "99\n", 1, "không có mục 99"},      // số lạ
		{[]string{"menu"}, "abc\n", 2, "lựa chọn"},            // không phải số
		{[]string{"14"}, "", 1, "chưa cài"},                   // itso 14 = itso default
		{[]string{"8"}, "80\n", 1, "cổng 80 không dùng được"}, // cổng dành riêng
		{[]string{"28"}, "admin\n", 1, "không hợp lệ"},        // đường vào trùng route
		{[]string{"5"}, "mat-khau-dai-1\nkhac-han-roi-2\n", 1, "không khớp"},
		{[]string{"restart", "x"}, "", 2, "Dùng:"},
	} {
		stdin = strings.NewReader(tc.input)
		var o, e bytes.Buffer
		if code := run(context.Background(), append(append([]string{}, base...), tc.args...), &o, &e); code != tc.code ||
			!strings.Contains(o.String()+e.String(), tc.want) {
			t.Fatalf("%v: code %d, out %q err %q", tc.args, code, o.String(), e.String())
		}
	}
}
