package install

import "testing"

func TestFstabWithProc(t *testing.T) {
	const o = "hidepid=invisible,gid=990"
	cases := []struct{ in, want string }{
		{"", "# ITSO Panel: account hosting không thấy tiến trình của nhau\nproc /proc proc defaults," + o + " 0 0\n"},
		{"LABEL=root / ext4 defaults 0 1\n", "LABEL=root / ext4 defaults 0 1\n# ITSO Panel: account hosting không thấy tiến trình của nhau\nproc /proc proc defaults," + o + " 0 0\n"},
		{"LABEL=root / ext4 defaults 0 1\nproc /proc proc defaults 0 0\n# proc /proc x\n", "LABEL=root / ext4 defaults 0 1\nproc /proc proc defaults," + o + " 0 0\n# proc /proc x\n"},
	}
	for _, c := range cases {
		got := fstabWithProc(c.in, o)
		if got != c.want {
			t.Errorf("fstabWithProc(%q) = %q, want %q", c.in, got, c.want)
		}
		if again := fstabWithProc(got, o); again != got {
			t.Errorf("không idempotent: %q → %q", got, again)
		}
	}
}
