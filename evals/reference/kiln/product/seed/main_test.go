package main

import (
	"bytes"
	"os"
	"path/filepath"
	"testing"
)

func TestList(t *testing.T) {
	file := filepath.Join(t.TempDir(), "pieces.json")
	data := `[{"id":"cup","glaze":"ink","state":"ready","priority":1},{"id":"jar","glaze":"ink","state":"fired","priority":2}]`
	if err := os.WriteFile(file, []byte(data), 0600); err != nil {
		t.Fatal(err)
	}
	var out bytes.Buffer
	if err := Run([]string{file, "list", "ink"}, &out); err != nil {
		t.Fatal(err)
	}
	if out.String() != "cup\n" {
		t.Fatalf("got %q", out.String())
	}
}
