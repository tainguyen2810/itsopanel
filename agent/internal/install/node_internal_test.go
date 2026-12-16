package install

import "testing"

func TestLoopbackRelayURLFallsBackToJoinURL(t *testing.T) {
	for raw, want := range map[string]bool{"https://127.0.0.1:28444": true, "https://localhost:28444": true,
		"https://[::1]:28444": true, "https://192.168.64.11:28444": false, "https://cp.itso.local:28444": false} {
		if got := loopbackURL(raw); got != want {
			t.Errorf("loopbackURL(%q) = %v, want %v", raw, got, want)
		}
	}
}
