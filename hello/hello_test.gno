package hello

import "testing"

func TestRender(t *testing.T) {
	if Render("") == "" {
		t.Fatal("render kosong")
	}
}
