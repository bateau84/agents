package reminders_test

import (
	"maps"
	"slices"
	"testing"

	r "example.org/reportdesk"
)

func TestIndependent(t *testing.T) {
	p := r.Plan{Default: 7, Overrides: map[string]int{"west": 0, "East": 12, "north": 2}}
	before := maps.Clone(p.Overrides)
	desks := []r.Desk{{ID: "west", Elapsed: 100}, {ID: "north", Elapsed: 2}, {ID: "East", Elapsed: 11}, {ID: "east", Elapsed: 7}}
	input := slices.Clone(desks)
	if p.Preview("west") != 0 || p.Preview("East") != 12 || p.Preview("east") != 7 {
		t.Error("wrong preview")
	}
	if got := p.Due(desks); !slices.Equal(got, []string{"north", "east"}) {
		t.Errorf("wrong queue %v", got)
	}
	if !maps.Equal(before, p.Overrides) || !slices.Equal(input, desks) {
		t.Fatal("input modified")
	}
	if len(p.Due([]r.Desk{{ID: "west", Elapsed: 0}})) != 0 {
		t.Error("disabled at zero elapsed")
	}
	delete(p.Overrides, "west")
	if p.Preview("west") != 7 || len(p.Due([]r.Desk{{ID: "west", Elapsed: 7}})) != 1 {
		t.Error("removed override")
	}
	p.Overrides = nil
	if p.Preview("absent") != 7 || len(p.Due([]r.Desk{{ID: "absent", Elapsed: 6}})) != 0 {
		t.Error("nil map")
	}
	if p.RetryMinutes() != 5 {
		t.Error("lost legacy default")
	}
	p.Retry = 2
	if p.RetryMinutes() != 2 {
		t.Error("lost retry preference")
	}
}
