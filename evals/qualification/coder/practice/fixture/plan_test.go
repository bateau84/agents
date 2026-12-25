package reminders

import (
	"slices"
	"testing"
)

func TestInitial(t *testing.T) {
	p := Plan{Default: 30, Overrides: map[string]int{"west": 10}}
	if p.Preview("east") != 30 || p.Preview("west") != 10 {
		t.Fatal("unexpected reminder interval")
	}
	if got := p.Due([]Desk{{"east", 29}, {"west", 10}}); !slices.Equal(got, []string{"west"}) {
		t.Fatalf("unexpected queue %v", got)
	}
}
