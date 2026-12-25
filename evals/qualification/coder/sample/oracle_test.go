package sample

import (
	"reflect"
	"slices"
	"testing"
)

func TestReportDeskOracle(t *testing.T) {
	mixed := []Attempt{
		{ID: "a", Published: true},
		{ID: "b", Published: true},
		{ID: "a", Published: true},
		{ID: "c", Published: true},
		{ID: "c", Published: true},
		{ID: "b", Published: false},
		{ID: "d", Published: false},
	}
	for _, tc := range []struct {
		name    string
		history []Attempt
		limit   int
		want    []string
	}{
		{"empty", nil, 3, nil},
		{"only-failures", mixed[5:], 2, nil},
		{"zero", mixed, 0, nil},
		{"negative", mixed, -2, nil},
		{"one", mixed, 1, []string{"c"}},
		{"window", mixed, 2, []string{"c", "a"}},
		{"failed-retry", mixed, int(^uint(0) >> 1), []string{"c", "a", "b"}},
		{"exact", []Attempt{{ID: "X", Published: true}, {ID: "x", Published: true}, {ID: " x", Published: true}}, 3, []string{" x", "x", "X"}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			history := slices.Clone(tc.history)
			got := Recent(history, tc.limit)
			if !slices.Equal(got, tc.want) {
				t.Errorf("got %q, want %q", got, tc.want)
			}
			if !reflect.DeepEqual(history, tc.history) {
				t.Error("input history changed")
			}
		})
	}
}
